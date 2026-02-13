# Lab 05: Scaling & Rolling Updates

**Duration**: 20-25 minutes
**Objective**: Scale deployments, perform rolling updates, and roll back.

## Prerequisites

- Completed Lab 04
- Images built: `task-api:1.0`, `task-frontend:1.0`

## Setup: Deploy the Base Stack

```powershell
# Create namespace and deploy all components
kubectl apply -f labs/lab-05-scaling/namespace.yaml
kubectl apply -f labs/lab-05-scaling/redis.yaml
kubectl apply -f labs/lab-05-scaling/backend.yaml
kubectl apply -f labs/lab-05-scaling/frontend.yaml

# Wait for everything to be ready
kubectl get pods -n scaling-lab -w
```

Verify the app is running at **http://localhost:30081**

## Exercise 1: Manual Scaling

```powershell
# Check current replicas
kubectl get deployment backend -n scaling-lab

# Scale to 5 replicas
kubectl scale deployment backend -n scaling-lab --replicas=5

# Watch pods appear
kubectl get pods -n scaling-lab -l app=backend -w
```

Observe load balancing — hit the info endpoint multiple times:
```powershell
curl http://localhost:30501/api/info
curl http://localhost:30501/api/info
curl http://localhost:30501/api/info
curl http://localhost:30501/api/info
```

Notice the **hostname** changes — different pods are serving each request!

## Exercise 2: Scale Down

```powershell
# Scale down to 1
kubectl scale deployment backend -n scaling-lab --replicas=1

# Watch pods terminate
kubectl get pods -n scaling-lab -l app=backend -w
```

> K8s gracefully terminates pods — existing requests are completed first.

Scale back to 3 for the next exercises:
```powershell
kubectl scale deployment backend -n scaling-lab --replicas=3
```

## Exercise 3: Rolling Update

Let's simulate an app update by changing the app version via environment variable:

```powershell
# Check current rollout history
kubectl rollout history deployment backend -n scaling-lab

# Update the image tag (simulate a new version)
# First, build a "v2" image with a small change
docker build -t task-api:2.0 demo-app/backend

# Perform the rolling update
kubectl set image deployment/backend api=task-api:2.0 -n scaling-lab

# Watch the rollout happen
kubectl rollout status deployment/backend -n scaling-lab
```

Watch the pods being replaced:
```powershell
kubectl get pods -n scaling-lab -l app=backend -w
```

You'll see new pods starting while old pods terminate — **zero downtime**!

## Exercise 4: Verify the Update

```powershell
# Check the deployment
kubectl describe deployment backend -n scaling-lab | findstr Image

# Check the rollout history
kubectl rollout history deployment backend -n scaling-lab
```

## Exercise 5: Rollback

```powershell
# Oops! v2 has a bug. Roll back!
kubectl rollout undo deployment/backend -n scaling-lab

# Watch the rollback
kubectl rollout status deployment/backend -n scaling-lab

# Verify we're back to v1
kubectl describe deployment backend -n scaling-lab | findstr Image
```

Rollback to a specific revision:
```powershell
# See all revisions
kubectl rollout history deployment backend -n scaling-lab

# Rollback to revision 1
kubectl rollout undo deployment/backend -n scaling-lab --to-revision=1
```

## Exercise 6: Update via YAML (Declarative)

Edit the deployment to change the app version through ConfigMap:
```powershell
kubectl edit configmap app-config -n scaling-lab
```

Change `APP_VERSION` to `3.0.0`, then restart:
```powershell
kubectl rollout restart deployment backend -n scaling-lab
kubectl rollout status deployment backend -n scaling-lab
```

Verify:
```powershell
curl http://localhost:30501/api/info
```

## Exercise 7 (Bonus): Horizontal Pod Autoscaler

> **Note**: HPA requires the metrics-server. On Docker Desktop, it may already be installed.

```powershell
# Check if metrics-server is running
kubectl get pods -n kube-system | findstr metrics

# Apply HPA
kubectl apply -f labs/lab-05-scaling/hpa.yaml

# Check HPA status
kubectl get hpa -n scaling-lab
```

The HPA will scale based on CPU utilization. Since we can't easily generate load in this lab, observe the configuration:
```powershell
kubectl describe hpa backend-hpa -n scaling-lab
```

## Clean Up

```powershell
kubectl delete namespace scaling-lab
```

## Checkpoint

You should now be able to:
- [x] Scale deployments manually
- [x] Observe load balancing across pods
- [x] Perform rolling updates
- [x] Roll back to previous versions
- [x] Understand HPA concepts

---
**Next**: [Lab 06 — Storage](../lab-06-storage/README.md)
