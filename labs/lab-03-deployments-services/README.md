# Lab 03: Deployments & Services

**Duration**: 20-25 minutes
**Objective**: Use Deployments for self-healing and scaling, and Services for stable networking.

## Prerequisites

- Completed Lab 02
- Backend image built: `docker build -t task-api:1.0 demo-app/backend`

## Exercise 1: Create a Deployment

```powershell
kubectl apply -f labs/lab-03-deployments-services/backend-deployment.yaml
```

Watch the pods being created:
```powershell
kubectl get pods -w
```

Once all pods are running, inspect the deployment:
```powershell
# List deployments
kubectl get deployments

# Detailed info
kubectl describe deployment backend

# See the ReplicaSet it created
kubectl get replicasets

# See the pods (notice the random suffixes!)
kubectl get pods -l app=backend
```

## Exercise 2: Self-Healing

```powershell
# Note the pod names
kubectl get pods -l app=backend

# Delete one of the pods (simulate a crash)
kubectl delete pod <paste-one-pod-name-here>

# Immediately check — a new pod is being created!
kubectl get pods -l app=backend
```

The Deployment automatically replaced the deleted pod. **Self-healing in action!**

## Exercise 3: Create a Service

```powershell
kubectl apply -f labs/lab-03-deployments-services/backend-service.yaml
```

```powershell
# Check the service
kubectl get services

# Detailed info
kubectl describe service backend-service

# Notice the Endpoints — these are the pod IPs!
```

Test access through the NodePort:
```powershell
# The service is accessible on localhost:30500
curl http://localhost:30500/api/info
```

Open **http://localhost:30500/api/info** in your browser.

Refresh multiple times — notice the **hostname changes**! The Service is load-balancing across pods.

## Exercise 4: Scale the Deployment

```powershell
# Scale to 5 replicas
kubectl scale deployment backend --replicas=5

# Watch new pods come up
kubectl get pods -l app=backend -w

# Confirm 5 pods running
kubectl get deployment backend
```

Now hit the API repeatedly and watch different pods respond:
```powershell
# Run this a few times — notice different hostnames
curl http://localhost:30500/api/info
curl http://localhost:30500/api/info
curl http://localhost:30500/api/info
```

Scale back down:
```powershell
kubectl scale deployment backend --replicas=2
kubectl get pods -l app=backend -w
```

## Exercise 5: Deploy Redis

```powershell
kubectl apply -f labs/lab-03-deployments-services/redis-deployment.yaml
kubectl apply -f labs/lab-03-deployments-services/redis-service.yaml
```

```powershell
# Verify Redis is running
kubectl get pods -l app=redis
kubectl get service redis-service
```

## Exercise 6: Deploy Frontend

First, build the frontend image:
```powershell
docker build -t task-frontend:1.0 demo-app/frontend
```

Deploy:
```powershell
kubectl apply -f labs/lab-03-deployments-services/frontend-deployment.yaml
kubectl apply -f labs/lab-03-deployments-services/frontend-service.yaml
```

Now open **http://localhost:30080** in your browser!

You should see the full Task Manager app. Try adding tasks!

## Exercise 7: See Everything

```powershell
# Show all resources
kubectl get all

# Show pods with labels
kubectl get pods --show-labels

# Show services with details
kubectl get services -o wide
```

## Clean Up

```powershell
kubectl delete -f labs/lab-03-deployments-services/
```

## Checkpoint

You should now be able to:
- [x] Create Deployments with multiple replicas
- [x] See self-healing when pods are deleted
- [x] Create Services (NodePort and ClusterIP)
- [x] Scale deployments up and down
- [x] Access the full Task Manager via the browser

---
**Next**: [Lab 04 — ConfigMaps & Secrets](../lab-04-configmaps-secrets/README.md)
