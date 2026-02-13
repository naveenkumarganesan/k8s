# Lab 08: Full Stack Deployment

**Duration**: 30-40 minutes
**Objective**: Deploy the complete Task Manager application with all production-ready features using a single YAML file.

This is the capstone lab! You'll combine everything from the workshop:
- Namespace, ConfigMap, Secret
- Redis with persistent storage
- Backend with health probes, resource limits, and config
- Frontend with NodePort access
- Scaling and rolling updates

## Prerequisites

- Completed Labs 01-07
- Docker images built:
  ```powershell
  docker build -t task-api:1.0 demo-app/backend
  docker build -t task-frontend:1.0 demo-app/frontend
  ```

## Exercise 1: Review the Full Stack YAML

Open and read through the complete deployment file:
```powershell
type labs\lab-08-full-stack-deploy\full-stack.yaml
```

Notice how it includes ALL the concepts from the workshop:
- **Namespace** — `task-manager`
- **ConfigMap** — application configuration
- **Secret** — Redis password
- **PVC** — persistent storage for Redis
- **Deployments** — Redis, Backend (2 replicas), Frontend (2 replicas)
- **Services** — ClusterIP for Redis/Backend, NodePort for Frontend
- **Health Probes** — on all deployments
- **Resource Limits** — on all containers

## Exercise 2: Deploy Everything

Deploy the entire stack with a single command:
```powershell
kubectl apply -f labs/lab-08-full-stack-deploy/full-stack.yaml
```

Watch everything come up:
```powershell
kubectl get all -n task-manager -w
```

Wait until all pods show `Running` and `1/1 READY`.

## Exercise 3: Verify the Deployment

```powershell
# Check all resources in the namespace
kubectl get all -n task-manager

# Check ConfigMap
kubectl get configmap -n task-manager

# Check Secret
kubectl get secret -n task-manager

# Check PVC
kubectl get pvc -n task-manager

# Detailed view of a backend pod
kubectl describe pod -l app=backend -n task-manager | more
```

## Exercise 4: Use the Application

Open your browser to **http://localhost:30090**

1. Add several tasks ("Learn Kubernetes", "Deploy to production", etc.)
2. Mark some as complete
3. Notice the **Pod** field in the header — it shows which backend pod served the request
4. Refresh a few times — the pod name may change (load balancing!)

## Exercise 5: Test Self-Healing

```powershell
# List backend pods
kubectl get pods -n task-manager -l app=backend

# Delete one pod
kubectl delete pod -l app=backend -n task-manager --field-selector=status.phase=Running --grace-period=0 --force 2>/dev/null
# Or delete a specific pod:
# kubectl delete pod <pod-name> -n task-manager

# Watch it come back!
kubectl get pods -n task-manager -l app=backend -w
```

Refresh the browser — the app still works! The Service routes to the remaining pod, and a new one is created.

## Exercise 6: Test Persistent Storage

```powershell
# Add some tasks in the browser first, then...

# Delete the Redis pod
kubectl delete pod -l app=redis -n task-manager

# Wait for it to come back
kubectl get pods -n task-manager -l app=redis -w

# Refresh the browser — tasks are still there!
```

Data survived because Redis is backed by a PersistentVolume.

## Exercise 7: Scale Up

```powershell
# Scale backend to 5 replicas
kubectl scale deployment backend -n task-manager --replicas=5

# Watch them come up
kubectl get pods -n task-manager -l app=backend -w

# Verify the deployment
kubectl get deployment backend -n task-manager
```

Refresh the browser repeatedly — notice different pod hostnames serving requests.

## Exercise 8: Perform a Rolling Update

Build a "v2" of the backend:
```powershell
docker build -t task-api:2.0 demo-app/backend
```

Perform the rolling update:
```powershell
# Update the image
kubectl set image deployment/backend api=task-api:2.0 -n task-manager

# Watch the rollout
kubectl rollout status deployment/backend -n task-manager

# Watch pods being replaced
kubectl get pods -n task-manager -l app=backend -w
```

The app remains available throughout the update!

## Exercise 9: Rollback

```powershell
# Check rollout history
kubectl rollout history deployment/backend -n task-manager

# Rollback to previous version
kubectl rollout undo deployment/backend -n task-manager

# Verify
kubectl rollout status deployment/backend -n task-manager
kubectl describe deployment backend -n task-manager | findstr Image
```

## Exercise 10: Inspect and Debug

Use these commands to understand the full state of your deployment:

```powershell
# Overview of everything
kubectl get all -n task-manager

# Check resource usage (if metrics-server is available)
kubectl top pods -n task-manager 2>/dev/null

# View logs from a specific pod
kubectl logs -l app=backend -n task-manager --tail=20

# View events (great for debugging)
kubectl get events -n task-manager --sort-by='.lastTimestamp'

# Check endpoint mappings
kubectl get endpoints -n task-manager
```

## Exercise 11 (Bonus): Create Monitoring Dashboard

Run this to see a live dashboard of your deployment:
```powershell
# In a new terminal window, run:
kubectl get pods -n task-manager -w

# In another terminal:
kubectl get events -n task-manager -w
```

Try deleting pods and scaling up/down while watching these dashboards!

## Clean Up

When you're done with the entire workshop:
```powershell
# Delete the task-manager namespace
kubectl delete namespace task-manager

# Verify it's clean
kubectl get namespaces

# Optional: Clean up Docker images
docker rmi task-api:1.0 task-api:2.0 task-frontend:1.0
```

## Congratulations!

You've successfully:
- [x] Deployed a complete multi-tier application on Kubernetes
- [x] Used ConfigMaps, Secrets, and Persistent Volumes
- [x] Configured health probes and resource limits
- [x] Tested self-healing and persistent storage
- [x] Scaled horizontally
- [x] Performed rolling updates and rollbacks
- [x] Debugged and inspected a live Kubernetes deployment

**You now have practical, hands-on Kubernetes experience!**
