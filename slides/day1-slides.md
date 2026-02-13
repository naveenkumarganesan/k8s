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
  img[alt~="center"] { display: block; margin: 0 auto; }
---

<!-- _class: lead -->

# Kubernetes Workshop
## Day 1: Foundations

From containers to clusters — your first steps into the cloud-native world

---

# Welcome!

### What we'll cover today

| Session | Topic | Duration |
|---------|-------|----------|
| 1 | Docker & Containers | 1.5 hours |
| 2 | Kubernetes Introduction | 1.5 hours |
| 3 | Deployments & Services | 1.5 hours |
| 4 | Configuration (ConfigMaps & Secrets) | 1.5 hours |

> **Hands-on labs** after each session!

---

# What You'll Build Today

A **Task Manager** web app deployed on Kubernetes:

- **Frontend** — HTML/JS served by Nginx
- **Backend** — Python Flask REST API
- **Database** — Redis for storage

By end of Day 1, you'll have this running on your local K8s cluster.

---

<!-- _class: lead -->

# Session 1
## Docker & Containers
*1.5 hours*

---

# The Problem: "It works on my machine"

### Traditional deployment challenges:
- Different OS versions on dev vs production
- Missing dependencies
- Conflicting library versions
- Configuration drift

### Sound familiar?
> "But it works on MY laptop!" — Every developer ever

---

# What is a Container?

A **lightweight, standalone, executable package** that includes:

- Your application code
- Runtime (Python, Node.js, etc.)
- System libraries
- Configuration

### Think of it as a **shipping container** for software
- Standard shape → runs anywhere
- Self-contained → no surprises
- Isolated → no conflicts

---

# Containers vs Virtual Machines

```
┌─────────────────────────────────────────────────────┐
│          Containers              Virtual Machines    │
│                                                     │
│  ┌─────┐ ┌─────┐ ┌─────┐    ┌─────┐  ┌─────┐     │
│  │App A│ │App B│ │App C│    │App A│  │App B│      │
│  ├─────┤ ├─────┤ ├─────┤    ├─────┤  ├─────┤      │
│  │Libs │ │Libs │ │Libs │    │Libs │  │Libs │      │
│  └──┬──┘ └──┬──┘ └──┬──┘    ├─────┤  ├─────┤      │
│     └───────┼───────┘       │Guest│  │Guest│      │
│      Container Runtime       │ OS  │  │ OS  │      │
│  ┌──────────────────────┐    └──┬──┘  └──┬──┘      │
│  │     Host OS Kernel   │       Hypervisor          │
│  └──────────────────────┘    ┌──────────────┐      │
│                              │  Host OS     │      │
│  Seconds to start            │              │      │
│  MBs of disk                 └──────────────┘      │
│  Near-native performance     Minutes to start      │
│                              GBs of disk           │
└─────────────────────────────────────────────────────┘
```

---

# What is Docker?

**Docker** is the most popular container platform.

### Key concepts:

| Concept | Analogy | Description |
|---------|---------|-------------|
| **Image** | Recipe | Read-only template with app + dependencies |
| **Container** | Dish | Running instance of an image |
| **Dockerfile** | Instructions | Text file that defines how to build an image |
| **Registry** | Cookbook store | Place to store/share images (Docker Hub) |

---

# Your First Docker Commands

```powershell
# Pull an image from Docker Hub
docker pull nginx

# Run a container
docker run -d -p 8080:80 --name my-web nginx

# See running containers
docker ps

# See logs
docker logs my-web

# Stop and remove
docker stop my-web
docker rm my-web
```

---

# Anatomy of a Dockerfile

```dockerfile
# Start from a base image
FROM python:3.12-slim

# Set working directory inside the container
WORKDIR /app

# Copy dependency file and install
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application code
COPY app.py .

# Tell Docker which port the app uses
EXPOSE 5000

# Command to run when container starts
CMD ["python", "app.py"]
```

Each line creates a **layer** → layers are cached for speed!

---

# Building and Running Images

```powershell
# Build an image from Dockerfile
docker build -t my-app:1.0 .

# Run it
docker run -d -p 5000:5000 my-app:1.0

# List local images
docker images

# Tag for a registry
docker tag my-app:1.0 myuser/my-app:1.0
```

### The `-t` flag gives your image a **name:tag**

---

# Docker Compose — Multi-Container Apps

```yaml
# docker-compose.yml
services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - REDIS_HOST=redis

  frontend:
    build: ./frontend
    ports:
      - "8080:80"

  redis:
    image: redis:7-alpine
```

```powershell
docker compose up --build    # Build and start everything
docker compose down          # Stop and remove everything
```

---

# Docker Networking

Containers can talk to each other by **service name**:

```
┌─────────────────────────────────────────┐
│         Docker Network (bridge)         │
│                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────┐ │
│  │ frontend │──│ backend  │──│redis │ │
│  │ :80      │  │ :5000    │  │:6379 │ │
│  └──────────┘  └──────────┘  └──────┘ │
│                                         │
│  frontend calls: http://backend:5000    │
│  backend calls:  redis://redis:6379     │
└─────────────────────────────────────────┘
```

Docker Compose automatically creates a network for your services.

---

# 🔬 Lab 01: Docker Basics

### Hands-on exercise (20-25 min):
1. Run an Nginx container
2. Build the demo app backend image
3. Run the full stack with Docker Compose
4. Test the Task Manager app

> Open `labs/lab-01-docker-basics/README.md` and follow the steps!

---

<!-- _class: lead -->

# Session 2
## Kubernetes Introduction
*1.5 hours*

---

# Why Not Just Use Docker?

Docker is great for **one machine**. But in the real world...

| Challenge | Question |
|-----------|----------|
| **Scaling** | How to run 10 copies across 5 servers? |
| **Availability** | What if a container crashes at 3am? |
| **Updates** | How to update without downtime? |
| **Networking** | How do containers find each other across servers? |
| **Storage** | How to handle persistent data? |

> We need an **orchestrator** — that's Kubernetes!

---

# What is Kubernetes (K8s)?

**Kubernetes** = Container Orchestration Platform

- Open-source, created by Google (2014)
- Manages containerized applications across multiple machines
- Self-healing, auto-scaling, rolling updates
- The **industry standard** for running containers in production

### Name origin:
Greek for "helmsman" or "pilot" ⛵
K8s = K + 8 letters + s

---

# Kubernetes Architecture

```
┌─────────────────────────────────────────────────────┐
│                   CONTROL PLANE                     │
│  ┌───────────┐ ┌───────────┐ ┌──────────────────┐  │
│  │API Server │ │ Scheduler │ │Controller Manager│  │
│  └───────────┘ └───────────┘ └──────────────────┘  │
│  ┌───────────┐                                      │
│  │   etcd    │  ← stores all cluster state          │
│  └───────────┘                                      │
├─────────────────────────────────────────────────────┤
│                   WORKER NODES                      │
│  ┌─────────────────────┐ ┌─────────────────────┐   │
│  │ Node 1              │ │ Node 2              │   │
│  │ ┌─────┐ ┌─────┐    │ │ ┌─────┐ ┌─────┐    │   │
│  │ │Pod A│ │Pod B│    │ │ │Pod C│ │Pod D│    │   │
│  │ └─────┘ └─────┘    │ │ └─────┘ └─────┘    │   │
│  │ [kubelet] [kproxy]  │ │ [kubelet] [kproxy]  │   │
│  └─────────────────────┘ └─────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

# Key Components Explained

### Control Plane (the "brain")
- **API Server** — Front door to K8s. Everything talks through it
- **etcd** — Database that stores the entire cluster state
- **Scheduler** — Decides which node runs which pod
- **Controller Manager** — Ensures desired state = actual state

### Worker Node (the "muscles")
- **kubelet** — Agent that manages pods on the node
- **kube-proxy** — Handles networking rules
- **Container Runtime** — Actually runs containers (Docker/containerd)

---

# Docker Desktop = Single Node Cluster

In our setup, everything runs on **one node**: `docker-desktop`

```powershell
> kubectl get nodes
NAME             STATUS   ROLES           AGE   VERSION
docker-desktop   Ready    control-plane   1d    v1.28.2
```

> In production, you'd have many nodes. For learning, one is perfect!

---

# kubectl — Your K8s Remote Control

`kubectl` is the CLI tool to interact with Kubernetes.

### Pattern: `kubectl <verb> <resource> [name] [flags]`

```powershell
# Get information
kubectl get pods
kubectl get services
kubectl get all

# Describe (detailed info)
kubectl describe pod my-pod

# Create from file
kubectl apply -f my-file.yaml

# Delete
kubectl delete pod my-pod
```

---

# The Pod — Smallest Unit in K8s

A **Pod** is one or more containers that:
- Share the same network (localhost)
- Share the same storage
- Are scheduled together on the same node

```
┌─ Pod ──────────────────────┐
│                            │
│  ┌───────────┐             │
│  │ Container │  ← usually  │
│  │ (your app)│    just one │
│  └───────────┘             │
│                            │
│  Shared IP: 10.1.0.15     │
│  Shared Volume: /data      │
└────────────────────────────┘
```

> **Rule of thumb**: One container per pod (with rare exceptions)

---

# Your First Pod (YAML)

```yaml
# pod.yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-first-pod
  labels:
    app: demo
spec:
  containers:
    - name: nginx
      image: nginx:latest
      ports:
        - containerPort: 80
```

```powershell
kubectl apply -f pod.yaml       # Create the pod
kubectl get pods                # See it running
kubectl logs my-first-pod       # View logs
kubectl exec -it my-first-pod -- /bin/sh  # Shell into it
kubectl delete pod my-first-pod # Clean up
```

---

# Understanding YAML Manifests

Every Kubernetes resource has this structure:

```yaml
apiVersion: v1              # API version
kind: Pod                   # Resource type
metadata:                   # Identity
  name: my-pod              #   Name (required)
  labels:                   #   Key-value tags
    app: demo
    tier: frontend
spec:                       # Desired state
  containers:               #   What to run
    - name: my-container
      image: nginx:latest
      ports:
        - containerPort: 80
```

> **Labels** are crucial — they're how K8s connects things together.

---

# Kubernetes Object Lifecycle

```
     You write YAML
          │
          ▼
    kubectl apply ──────► API Server
                              │
                              ▼
                          etcd (stored)
                              │
                              ▼
                     Controller Manager
                       "Is actual state
                        = desired state?"
                              │
                         NO ──┤── YES → done!
                              │
                              ▼
                          Scheduler
                       "Which node?"
                              │
                              ▼
                          kubelet
                       "Run container"
```

> K8s continuously **reconciles** desired state with actual state.

---

# 🔬 Lab 02: First Pod

### Hands-on exercise (20-25 min):
1. Create your first pod with YAML
2. Inspect it with `kubectl describe`
3. View logs and exec into it
4. Create the backend pod for our app
5. Clean up

> Open `labs/lab-02-first-pod/README.md`

---

<!-- _class: lead -->

# Session 3
## Deployments & Services
*1.5 hours*

---

# Why Not Just Use Pods?

Pods alone are **fragile**:
- If a pod crashes, it stays dead
- No way to run multiple copies
- No way to do rolling updates

We need higher-level abstractions!

```
                      manages
  Deployment ─────────────────► ReplicaSet
                                    │ manages
                                    ▼
                              ┌─────────────┐
                              │ Pod Pod Pod  │
                              └─────────────┘
```

---

# Deployments

A **Deployment** manages a set of identical pods.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
spec:
  replicas: 3               # Run 3 identical pods
  selector:
    matchLabels:
      app: backend           # Manage pods with this label
  template:                  # Pod template
    metadata:
      labels:
        app: backend
    spec:
      containers:
        - name: api
          image: task-api:1.0
          ports:
            - containerPort: 5000
```

---

# What Deployments Give You

| Feature | How it works |
|---------|-------------|
| **Self-healing** | Pod crashes → auto-replaced |
| **Scaling** | Change `replicas: 5` → instant scale |
| **Rolling updates** | Change image → zero-downtime update |
| **Rollback** | Something wrong? → one command rollback |

```powershell
# Scale up
kubectl scale deployment backend --replicas=5

# Update image
kubectl set image deployment/backend api=task-api:2.0

# Rollback
kubectl rollout undo deployment/backend

# Check status
kubectl rollout status deployment/backend
```

---

# Services — Stable Networking

Pods get **random IPs** that change when they restart. How do other pods find them?

**Service** = stable endpoint that routes to matching pods

```
                    ┌──────────────┐
  Other pods ──────►│   Service    │
  (or users)       │ backend-svc  │
                    │ 10.96.0.15   │ ← Stable IP
                    └──────┬───────┘
                           │ load balances
                    ┌──────┼──────┐
                    ▼      ▼      ▼
                  Pod A  Pod B  Pod C
                 :5000   :5000  :5000
```

---

# Service Types

| Type | Use Case | Accessible From |
|------|----------|-----------------|
| **ClusterIP** | Internal communication | Inside cluster only |
| **NodePort** | Development/testing | `localhost:<port>` |
| **LoadBalancer** | Production external access | External IP |

```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
spec:
  type: NodePort
  selector:
    app: backend           # Routes to pods with this label
  ports:
    - port: 5000           # Service port
      targetPort: 5000     # Container port
      nodePort: 30500      # External port (30000-32767)
```

---

# How Services Find Pods — Labels & Selectors

```yaml
# Deployment creates pods with label: app=backend
spec:
  template:
    metadata:
      labels:
        app: backend    ◄─── LABEL

# Service selects pods with label: app=backend
spec:
  selector:
    app: backend        ◄─── SELECTOR (must match!)
```

```
Labels on Pods:        Service Selector:
  app: backend    ─────►  app: backend   ✓ Match!
  app: frontend          app: backend   ✗ No match
```

> Labels + Selectors = How K8s connects everything together

---

# DNS in Kubernetes

Services get **DNS names** automatically:

```
<service-name>.<namespace>.svc.cluster.local
```

In the same namespace, just use the service name:

```python
# Backend connecting to Redis
redis.Redis(host="redis-service", port=6379)

# Frontend Nginx proxying to backend
proxy_pass http://backend-service:5000;
```

> This is how our Task Manager components will talk to each other!

---

# Putting It Together

```
┌─ Kubernetes Cluster ──────────────────────────────┐
│                                                   │
│  ┌─ Deployment: frontend ──┐  ┌─ Service ───────┐│
│  │ Pod: nginx              │◄─│ frontend-service ││
│  │ Pod: nginx              │  │ NodePort: 30080  ││
│  └─────────────────────────┘  └─────────────────┘│
│           │ proxy_pass                            │
│           ▼                                       │
│  ┌─ Deployment: backend ───┐  ┌─ Service ───────┐│
│  │ Pod: flask              │◄─│ backend-service  ││
│  │ Pod: flask              │  │ ClusterIP: 5000  ││
│  └─────────────────────────┘  └─────────────────┘│
│           │ redis://                              │
│           ▼                                       │
│  ┌─ Deployment: redis ─────┐  ┌─ Service ───────┐│
│  │ Pod: redis              │◄─│ redis-service    ││
│  └─────────────────────────┘  │ ClusterIP: 6379  ││
│                               └─────────────────┘│
└───────────────────────────────────────────────────┘
```

---

# 🔬 Lab 03: Deployments & Services

### Hands-on exercise (20-25 min):
1. Create a Deployment for the backend
2. Create a ClusterIP Service for the backend
3. Scale the deployment up and down
4. Create frontend and Redis deployments
5. Access the app through a NodePort Service

> Open `labs/lab-03-deployments-services/README.md`

---

<!-- _class: lead -->

# Session 4
## Configuration
*1.5 hours*

---

# The 12-Factor App — Config

> **Store config in the environment** — The Twelve-Factor App

Your app should read configuration from environment variables, not hardcoded values.

```python
# ✗ Bad — hardcoded
REDIS_HOST = "192.168.1.100"

# ✓ Good — from environment
REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
```

Kubernetes gives us two objects for this:
- **ConfigMap** — non-sensitive configuration
- **Secret** — sensitive data (passwords, keys, tokens)

---

# Namespaces — Virtual Clusters

**Namespaces** organize resources into isolated groups.

```powershell
# List namespaces
kubectl get namespaces

# Default namespaces:
# - default          ← where your stuff goes
# - kube-system      ← K8s internal components
# - kube-public      ← publicly readable

# Create a namespace
kubectl create namespace workshop

# Deploy to a specific namespace
kubectl apply -f app.yaml -n workshop

# List pods in a namespace
kubectl get pods -n workshop
```

---

# ConfigMaps

Store **non-sensitive** config as key-value pairs:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  ENVIRONMENT: "production"
  APP_VERSION: "2.0.0"
  LOG_LEVEL: "info"
```

### Use in a Pod:

```yaml
spec:
  containers:
    - name: api
      image: task-api:1.0
      envFrom:
        - configMapRef:
            name: app-config     # All keys become env vars
```

---

# ConfigMaps — Individual Keys

You can also pick specific keys:

```yaml
spec:
  containers:
    - name: api
      image: task-api:1.0
      env:
        - name: MY_ENV           # Env var name in container
          valueFrom:
            configMapKeyRef:
              name: app-config   # ConfigMap name
              key: ENVIRONMENT   # Key in ConfigMap
```

### Or mount as files:

```yaml
      volumeMounts:
        - name: config-volume
          mountPath: /etc/config
  volumes:
    - name: config-volume
      configMap:
        name: app-config         # Each key = file name
```

---

# Secrets

Store **sensitive** data (base64 encoded):

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
data:
  REDIS_PASSWORD: cGFzc3dvcmQxMjM=    # base64 of "password123"
  API_KEY: c2VjcmV0LWtleQ==           # base64 of "secret-key"
```

```powershell
# Encode a value
echo -n "password123" | base64
# Output: cGFzc3dvcmQxMjM=

# Or create imperatively
kubectl create secret generic app-secrets \
  --from-literal=REDIS_PASSWORD=password123 \
  --from-literal=API_KEY=secret-key
```

---

# Using Secrets in Pods

```yaml
spec:
  containers:
    - name: api
      image: task-api:1.0
      env:
        - name: REDIS_PASSWORD
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: REDIS_PASSWORD
      envFrom:
        - secretRef:
            name: app-secrets    # All keys as env vars
```

> **Important**: Base64 is NOT encryption! Use RBAC to restrict Secret access.

---

# ConfigMap vs Secret — When to Use Which

| ConfigMap | Secret |
|-----------|--------|
| App settings | Passwords |
| Feature flags | API keys |
| URLs / hostnames | TLS certificates |
| Log levels | Database credentials |
| **Stored as plain text** | **Stored as base64** |
| No special access control | Can restrict with RBAC |

---

# Environment Variables Summary

```yaml
spec:
  containers:
    - name: api
      image: task-api:1.0
      env:
        # Direct value
        - name: PORT
          value: "5000"

        # From ConfigMap
        - name: ENVIRONMENT
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: ENVIRONMENT

        # From Secret
        - name: REDIS_PASSWORD
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: REDIS_PASSWORD
```

---

# 🔬 Lab 04: ConfigMaps & Secrets

### Hands-on exercise (20-25 min):
1. Create a Namespace for the workshop
2. Create a ConfigMap with app settings
3. Create a Secret with Redis password
4. Update the backend deployment to use them
5. Verify environment variables inside the pod

> Open `labs/lab-04-configmaps-secrets/README.md`

---

<!-- _class: lead -->

# Day 1 Recap

---

# What You Learned Today

### Session 1: Docker
- Containers vs VMs, images, Dockerfiles, Docker Compose

### Session 2: Kubernetes Intro
- Architecture, kubectl, Pods, YAML manifests

### Session 3: Deployments & Services
- Self-healing, scaling, ClusterIP, NodePort, labels & selectors

### Session 4: Configuration
- Namespaces, ConfigMaps, Secrets, environment variables

---

# Homework / Prep for Day 2

1. **Review** the labs you completed today
2. **Explore** `kubectl` commands using `--help`
3. **Challenge**: Add a new endpoint to the backend API and redeploy
4. **Read**: Kubernetes docs on [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

### Tomorrow:
- Scaling & auto-scaling
- Persistent storage
- Health checks & production readiness
- Full stack deployment!

---

<!-- _class: lead -->

# See You Tomorrow!

**Day 2: Real-World Kubernetes**

Questions? Ask now or during the labs!
