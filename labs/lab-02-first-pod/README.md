# Lab 02: Your First Pod

**Duration**: 20-25 minutes
**Objective**: Create, inspect, and manage Kubernetes Pods.

## Prerequisites

- Docker Desktop with Kubernetes enabled (green indicator)
- Verify: `kubectl get nodes` shows `docker-desktop` in `Ready` status

## Exercise 1: Create a Simple Pod

Create the pod from the YAML file in this directory:

```powershell
kubectl apply -f labs/lab-02-first-pod/pod-nginx.yaml
```

Check the pod:
```powershell
# List pods
kubectl get pods

# Watch pods in real-time (Ctrl+C to stop)
kubectl get pods -w

# Get detailed info
kubectl describe pod my-first-pod
```

Look at the describe output — find:
- **IP address** of the pod
- **Node** it's running on
- **Events** at the bottom (image pull, container started)

## Exercise 2: Interact with the Pod

```powershell
# View pod logs
kubectl logs my-first-pod

# Shell into the pod
kubectl exec -it my-first-pod -- /bin/sh

# Inside the pod:
hostname
cat /etc/nginx/nginx.conf
curl localhost:80
exit

# Port-forward to access from your browser
kubectl port-forward my-first-pod 8080:80
```

Open **http://localhost:8080** in your browser. Press `Ctrl+C` to stop port-forwarding.

## Exercise 3: Pod with Our Backend App

First, build and load the backend image (if not already done):
```powershell
docker build -t task-api:1.0 demo-app/backend
```

Now create the backend pod:
```powershell
kubectl apply -f labs/lab-02-first-pod/pod-backend.yaml
```

```powershell
# Check it's running
kubectl get pods

# View logs
kubectl logs task-api-pod

# Port-forward to test
kubectl port-forward task-api-pod 5000:5000
```

In another terminal (or browser): **http://localhost:5000/api/info**

You should see a JSON response with the hostname (which is the pod name)!

## Exercise 4: Pod Labels

```powershell
# Show labels
kubectl get pods --show-labels

# Filter by label
kubectl get pods -l app=backend

# Add a label to an existing pod
kubectl label pod my-first-pod environment=lab

# Show updated labels
kubectl get pods --show-labels
```

## Exercise 5: Understanding Pod Lifecycle

```powershell
# Delete a pod and watch what happens
kubectl delete pod my-first-pod

# Check — it's gone permanently!
kubectl get pods
```

> **Key insight**: Bare pods don't come back when deleted. That's why we need Deployments (next lab)!

## Exercise 6: Clean Up

```powershell
kubectl delete pod task-api-pod
kubectl delete pod my-first-pod 2>/dev/null

# Verify clean state
kubectl get pods
```

## Checkpoint

You should now be able to:
- [x] Create pods from YAML manifests
- [x] Inspect pods with `describe` and `logs`
- [x] Shell into running pods with `exec`
- [x] Access pods via `port-forward`
- [x] Use labels to organize pods

## Key Commands Learned

| Command | Description |
|---------|-------------|
| `kubectl apply -f file.yaml` | Create resource from YAML |
| `kubectl get pods` | List pods |
| `kubectl describe pod <name>` | Detailed pod info |
| `kubectl logs <pod>` | View pod logs |
| `kubectl exec -it <pod> -- /bin/sh` | Shell into pod |
| `kubectl port-forward <pod> LOCAL:POD` | Forward port |
| `kubectl delete pod <name>` | Delete a pod |

---
**Next**: [Lab 03 — Deployments & Services](../lab-03-deployments-services/README.md)
