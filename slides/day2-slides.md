---
marp: true
theme: default
paginate: true
backgroundColor: #0f172a
color: #e2e8f0
style: |
  section {
    font-family: 'Segoe UI', Roboto, sans-serif;
  }
  h1 { color: #38bdf8; }
  h2 { color: #38bdf8; }
  h3 { color: #7dd3fc; }
  code { background: #1e293b; color: #fbbf24; }
  a { color: #38bdf8; }
  table { font-size: 0.85em; }
  th { background: #1e293b; }
  strong { color: #fbbf24; }
  blockquote { border-left: 4px solid #2563eb; padding-left: 16px; color: #94a3b8; }
---

<!-- _class: lead -->

# Kubernetes Workshop
## Day 2: Real-World K8s

Taking your apps from "works on my cluster" to production-ready

---

# Day 2 Overview

| Session | Topic | Duration |
|---------|-------|----------|
| 5 | Scaling & Updates | 1.5 hours |
| 6 | Storage & Networking | 1.5 hours |
| 7 | Production Readiness | 1.5 hours |
| 8 | Full Stack Deployment | 1.5 hours |

### Day 1 Recap:
Docker → Pods → Deployments → Services → ConfigMaps/Secrets

**Today**: Making it scalable, persistent, resilient, and production-ready!

---

<!-- _class: lead -->

# Session 5
## Scaling & Updates
*1.5 hours*

---

# Why Scale?

Your Task Manager app is a hit! Traffic is growing...

```
Monday:     100 users    → 1 pod is fine
Wednesday:  1,000 users  → getting slow...
Friday:     10,000 users → it's down! 😱
```

### Two types of scaling:

| Type | Description |
|------|-------------|
| **Vertical** | Bigger machine (more CPU/RAM) — has limits |
| **Horizontal** | More instances (more pods) — K8s way! |

---

# Manual Scaling

```powershell
# Scale to 5 replicas
kubectl scale deployment backend --replicas=5

# Verify
kubectl get pods -l app=backend
```

```
NAME                       READY   STATUS    RESTARTS   AGE
backend-6d4f5b7c8-abc12   1/1     Running   0          1h
backend-6d4f5b7c8-def34   1/1     Running   0          10s
backend-6d4f5b7c8-ghi56   1/1     Running   0          10s
backend-6d4f5b7c8-jkl78   1/1     Running   0          10s
backend-6d4f5b7c8-mno90   1/1     Running   0          10s
```

The Service automatically load-balances across all 5 pods!

---

# Horizontal Pod Autoscaler (HPA)

Let Kubernetes scale **automatically** based on CPU/memory:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70    # Scale when CPU > 70%
```

---

# HPA in Action

```
CPU Load:  20%  40%  75%  90%  60%  30%  20%
Replicas:   2    2    3    5    4    2    2
            ───────────────────────────────►
                        time

 ┌──────────────────────────────────────────┐
 │  HPA continuously monitors metrics and   │
 │  adjusts replicas every 15 seconds       │
 │                                          │
 │  Scale UP:   quick  (seconds)            │
 │  Scale DOWN: gradual (5 min cooldown)    │
 └──────────────────────────────────────────┘
```

```powershell
# Check HPA status
kubectl get hpa
kubectl describe hpa backend-hpa
```

---

# Rolling Updates

Change your app version with **zero downtime**:

```powershell
# Update the image
kubectl set image deployment/backend api=task-api:2.0
```

```
Step 1:  [v1] [v1] [v1]         ← 3 old pods running
Step 2:  [v1] [v1] [v1] [v2]   ← new pod starting
Step 3:  [v1] [v1] [v2] [v2]   ← rolling...
Step 4:  [v1] [v2] [v2] [v2]   ← almost done...
Step 5:  [v2] [v2] [v2]         ← all updated!
```

At every step, some pods are always available → **zero downtime**!

---

# Controlling Rolling Updates

```yaml
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1          # Max extra pods during update
      maxUnavailable: 0    # Never have fewer than desired
```

| Strategy | Description |
|----------|-------------|
| `RollingUpdate` | Default. Gradual replacement |
| `Recreate` | Kill all old, start all new (has downtime) |

```powershell
# Watch the rollout
kubectl rollout status deployment/backend

# View rollout history
kubectl rollout history deployment/backend
```

---

# Rollbacks

Something wrong with v2? Roll back instantly!

```powershell
# Undo the last rollout
kubectl rollout undo deployment/backend

# Roll back to a specific revision
kubectl rollout history deployment/backend
kubectl rollout undo deployment/backend --to-revision=2
```

```
Before rollback:  [v2] [v2] [v2]   ← buggy version
After rollback:   [v1] [v1] [v1]   ← back to stable!
```

> K8s keeps the last 10 ReplicaSets so you can always roll back.

---

# 🔬 Lab 05: Scaling & Updates

### Hands-on exercise (20-25 min):
1. Scale the backend manually
2. Watch load balancing across pods
3. Perform a rolling update (change app version)
4. Roll back to the previous version
5. (Bonus) Set up HPA

> Open `labs/lab-05-scaling/README.md`

---

<!-- _class: lead -->

# Session 6
## Storage & Networking
*1.5 hours*

---

# The Storage Problem

Containers are **ephemeral** — when a pod restarts, all data is lost!

```
Pod starts → writes data to /data → pod crashes → restarts → /data is EMPTY
```

### For our Task Manager:
Redis stores tasks in memory. If the Redis pod restarts, all tasks vanish!

We need **Persistent Storage**.

---

# Kubernetes Storage Concepts

```
┌──────────────────────────────────────────────────┐
│                                                  │
│  PersistentVolume (PV)                          │
│  "I have 10GB of disk available"                │
│  Created by: admin / storage provisioner         │
│                                                  │
│         ▲ binds to                               │
│         │                                        │
│  PersistentVolumeClaim (PVC)                    │
│  "I need 5GB of disk please"                    │
│  Created by: developer                           │
│                                                  │
│         ▲ mounted in                             │
│         │                                        │
│  Pod                                             │
│  "I'll use it at /data"                         │
│                                                  │
└──────────────────────────────────────────────────┘
```

---

# PersistentVolumeClaim (PVC)

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: redis-data
spec:
  accessModes:
    - ReadWriteOnce          # One pod can write
  resources:
    requests:
      storage: 1Gi           # How much space
```

### Use in a Pod:

```yaml
spec:
  containers:
    - name: redis
      image: redis:7-alpine
      volumeMounts:
        - name: data
          mountPath: /data    # Where Redis stores data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: redis-data # Reference the PVC
```

---

# Access Modes

| Mode | Short | Description |
|------|-------|-------------|
| ReadWriteOnce | RWO | Single node read-write |
| ReadOnlyMany | ROX | Multiple nodes read-only |
| ReadWriteMany | RWX | Multiple nodes read-write |

> Docker Desktop provides a **hostPath** provisioner — works great for learning.
> In production, you'd use cloud storage (AWS EBS, Azure Disk, GCP PD).

```powershell
# Check PVCs
kubectl get pvc

# Check PVs
kubectl get pv

# Check storage classes
kubectl get storageclass
```

---

# Ingress — The Front Door

**Problem**: NodePort gives you ugly ports like `localhost:30080`.
**Ingress** provides clean URLs with routing rules.

```
         Internet / Browser
              │
              ▼
    ┌─────────────────────┐
    │   Ingress Controller│     ← Nginx, Traefik, etc.
    │                     │
    │  /        → frontend│
    │  /api     → backend │
    │  /admin   → admin   │
    └─────────────────────┘
              │
         ┌────┼────┐
         ▼    ▼    ▼
       frontend backend admin
       Service  Service Service
```

---

# Ingress Resource

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: task-manager-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
    - host: taskmanager.local
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: frontend-service
                port:
                  number: 80
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: backend-service
                port:
                  number: 5000
```

---

# Setting Up Ingress on Docker Desktop

```powershell
# Install Nginx Ingress Controller
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.9.4/deploy/static/provider/cloud/deploy.yaml

# Wait for it to be ready
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=120s

# Add to hosts file (run PowerShell as Admin):
# Add-Content C:\Windows\System32\drivers\etc\hosts "127.0.0.1 taskmanager.local"
```

Then access: `http://taskmanager.local`

---

# 🔬 Lab 06: Storage & Networking

### Hands-on exercise (20-25 min):
1. Create a PVC for Redis data
2. Mount it in the Redis deployment
3. Test persistence (delete pod, data survives!)
4. (Bonus) Install Ingress and configure routing

> Open `labs/lab-06-storage/README.md`

---

<!-- _class: lead -->

# Session 7
## Production Readiness
*1.5 hours*

---

# Making Apps Production-Ready

Your app works... but is it **production-ready**?

| Concern | Question |
|---------|----------|
| **Health** | How does K8s know if your app is healthy? |
| **Resources** | How much CPU/memory should each pod get? |
| **Resilience** | What happens during startup? Overload? |
| **Scheduling** | How to run background jobs? |

---

# Health Checks — Probes

Kubernetes can check your app's health with **three types of probes**:

| Probe | Question | Action on Failure |
|-------|----------|-------------------|
| **Liveness** | Is the app alive? | Restart the container |
| **Readiness** | Can it handle traffic? | Remove from Service |
| **Startup** | Has it finished starting? | Wait (don't check others) |

```
Container starts
    │
    ▼
[Startup Probe] ──── passes ────► [Liveness Probe] continuous
                                  [Readiness Probe] continuous
```

---

# Configuring Probes

```yaml
spec:
  containers:
    - name: api
      image: task-api:1.0
      ports:
        - containerPort: 5000

      # Is the app alive?
      livenessProbe:
        httpGet:
          path: /api/health
          port: 5000
        initialDelaySeconds: 10
        periodSeconds: 15
        failureThreshold: 3

      # Can it accept traffic?
      readinessProbe:
        httpGet:
          path: /api/health
          port: 5000
        initialDelaySeconds: 5
        periodSeconds: 10
```

---

# Probe Types

```yaml
# HTTP GET — most common for web apps
livenessProbe:
  httpGet:
    path: /api/health
    port: 5000

# TCP Socket — check if port is open
livenessProbe:
  tcpSocket:
    port: 5000

# Command — run a command inside container
livenessProbe:
  exec:
    command:
      - redis-cli
      - ping
```

---

# Resource Requests & Limits

**Requests** = minimum guaranteed resources
**Limits** = maximum allowed resources

```yaml
spec:
  containers:
    - name: api
      image: task-api:1.0
      resources:
        requests:
          cpu: 100m          # 0.1 CPU cores (guaranteed)
          memory: 128Mi      # 128 MB RAM (guaranteed)
        limits:
          cpu: 500m          # 0.5 CPU cores (max)
          memory: 256Mi      # 256 MB RAM (max)
```

> **1000m** = 1 CPU core
> **Mi** = Mebibytes, **Gi** = Gibibytes

---

# Why Resources Matter

### Without limits:
```
Pod A: uses ALL the CPU → other pods starve!
```

### Without requests:
```
Scheduler doesn't know how much capacity is needed
→ overloaded nodes → OOMKilled pods
```

### Best practice:
```
requests = what your app normally uses
limits   = max you want to allow (1.5-2x requests)
```

```powershell
# Check resource usage
kubectl top pods        # Requires metrics-server
kubectl top nodes
```

---

# Jobs & CronJobs

### Job — Run once to completion:
```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: db-migration
spec:
  template:
    spec:
      containers:
        - name: migrate
          image: task-api:1.0
          command: ["python", "migrate.py"]
      restartPolicy: Never
  backoffLimit: 3           # Retry 3 times on failure
```

---

# CronJobs — Scheduled Tasks

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: cleanup-old-tasks
spec:
  schedule: "0 2 * * *"     # Every day at 2am
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: cleanup
              image: task-api:1.0
              command: ["python", "-c", "print('Cleaning up...')"]
          restartPolicy: OnFailure
```

```
# Cron schedule format:
# ┌─── minute (0-59)
# │ ┌─── hour (0-23)
# │ │ ┌─── day of month (1-31)
# │ │ │ ┌─── month (1-12)
# │ │ │ │ ┌─── day of week (0-6, Sun=0)
# * * * * *
```

---

# 🔬 Lab 07: Health Checks & Resources

### Hands-on exercise (20-25 min):
1. Add liveness and readiness probes to the backend
2. Test what happens when a probe fails
3. Set resource requests and limits
4. Create a Job
5. (Bonus) Create a CronJob

> Open `labs/lab-07-health-checks/README.md`

---

<!-- _class: lead -->

# Session 8
## Full Stack Deployment
*1.5 hours*

---

# The Full Picture

Let's deploy our **complete Task Manager** with everything we've learned:

```
┌─ Namespace: task-manager ──────────────────────────┐
│                                                    │
│  ConfigMap ──► Deployment: backend (2 replicas)    │
│  Secret   ──►   ├─ Liveness/Readiness probes      │
│                  ├─ Resource limits                 │
│                  └─► Service: backend-service       │
│                                                    │
│              Deployment: frontend (2 replicas)     │
│                  ├─ Resource limits                 │
│                  └─► Service: frontend-service      │
│                       (NodePort: 30080)            │
│                                                    │
│  PVC ──────► Deployment: redis (1 replica)         │
│                  ├─ Liveness probe                  │
│                  └─► Service: redis-service         │
│                                                    │
└────────────────────────────────────────────────────┘
```

---

# Deployment Checklist

| Component | Resource Types |
|-----------|---------------|
| **Namespace** | Namespace |
| **Redis** | Deployment, Service, PVC |
| **Backend** | Deployment, Service, ConfigMap, Secret |
| **Frontend** | Deployment, Service (NodePort) |
| **All pods** | Health probes, Resource limits |

### Order matters:
1. Namespace first
2. ConfigMap & Secret (backend needs them)
3. PVC (Redis needs it)
4. Redis (backend depends on it)
5. Backend (frontend depends on it)
6. Frontend (the entry point)

---

# Single-File Deployment

You can put multiple resources in **one YAML file** separated by `---`:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: task-manager
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
  namespace: task-manager
data:
  ENVIRONMENT: "production"
---
apiVersion: apps/v1
kind: Deployment
# ... and so on
```

```powershell
kubectl apply -f full-stack.yaml
```

---

# Introduction to Helm

**Helm** = The package manager for Kubernetes

### Problems Helm solves:
- Managing many YAML files is tedious
- Values change between environments (dev/staging/prod)
- No versioning of deployments
- Hard to share K8s configurations

### Helm concepts:
| Concept | Analogy |
|---------|---------|
| **Chart** | A package (like npm package) |
| **Values** | Configuration for the chart |
| **Release** | An installed instance of a chart |

---

# Helm Chart Structure

```
task-manager-chart/
├── Chart.yaml           # Chart metadata
├── values.yaml          # Default configuration
└── templates/           # YAML templates
    ├── namespace.yaml
    ├── configmap.yaml
    ├── secret.yaml
    ├── redis-deployment.yaml
    ├── backend-deployment.yaml
    └── frontend-deployment.yaml
```

### Values file (values.yaml):
```yaml
backend:
  replicas: 2
  image: task-api:1.0

frontend:
  replicas: 2

redis:
  storage: 1Gi
```

---

# Helm Template Syntax

```yaml
# templates/backend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
spec:
  replicas: {{ .Values.backend.replicas }}
  template:
    spec:
      containers:
        - name: api
          image: {{ .Values.backend.image }}
```

```powershell
# Install the chart
helm install task-manager ./task-manager-chart

# Upgrade with new values
helm upgrade task-manager ./task-manager-chart --set backend.replicas=5

# Uninstall
helm uninstall task-manager
```

---

# Best Practices Summary

### Design
- One container per pod
- Use Deployments (not bare Pods)
- Stateless apps when possible

### Configuration
- Use ConfigMaps and Secrets (never hardcode)
- Use Namespaces to organize

### Reliability
- Always set health probes
- Always set resource requests and limits
- Use at least 2 replicas for critical services

### Operations
- Use labels consistently
- Use `kubectl apply` (not `create`) — declarative is better

---

# What's Next? Beyond the Workshop

| Topic | Description |
|-------|-------------|
| **StatefulSets** | For databases (ordered, stable identity) |
| **DaemonSets** | Run one pod per node (monitoring, logging) |
| **Network Policies** | Firewall rules between pods |
| **RBAC** | Role-based access control |
| **Operators** | Custom controllers for complex apps |
| **Service Mesh** | Istio, Linkerd — advanced networking |
| **GitOps** | ArgoCD, Flux — git-driven deployments |
| **Managed K8s** | EKS, AKS, GKE — cloud platforms |

---

# 🔬 Lab 08: Full Stack Deployment

### Final hands-on exercise (30-40 min):
1. Build and tag Docker images
2. Deploy the complete stack from a single YAML
3. Verify all components are running
4. Test the full application
5. Perform a rolling update
6. Clean up

> Open `labs/lab-08-full-stack-deploy/README.md`

---

<!-- _class: lead -->

# Workshop Complete!

---

# What You've Accomplished

Over 2 days, you've learned to:

- **Containerize** applications with Docker
- **Orchestrate** with Kubernetes Pods, Deployments, and Services
- **Configure** apps with ConfigMaps and Secrets
- **Scale** horizontally (manually + HPA)
- **Persist** data with Volumes
- **Monitor** health with probes
- **Update** with zero-downtime rolling updates
- **Deploy** a full multi-tier application

### You're ready to explore Kubernetes in the real world!

---

# Resources to Keep Learning

- **Kubernetes Docs**: https://kubernetes.io/docs/
- **Interactive Tutorial**: https://kubernetes.io/docs/tutorials/
- **Kubernetes the Hard Way**: Kelsey Hightower's GitHub guide
- **CKAD Certification**: Certified Kubernetes Application Developer
- **Kind / Minikube**: Alternative local K8s clusters
- **Katacoda / KillerCoda**: Browser-based K8s labs

### Practice:
> The best way to learn Kubernetes is to **break things and fix them**.

---

<!-- _class: lead -->

# Thank You!

Questions? Feedback?

Happy clustering!
