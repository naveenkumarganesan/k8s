# Lab 06: Persistent Storage

**Duration**: 20-25 minutes
**Objective**: Add persistent storage to survive pod restarts.

## Prerequisites

- Completed Lab 05
- Images built: `task-api:1.0`, `task-frontend:1.0`

## The Problem

Let's see what happens without persistent storage:

```powershell
# Deploy Redis without persistent storage
kubectl create namespace storage-lab
kubectl apply -f labs/lab-06-storage/redis-no-pv.yaml

# Wait for it to be ready
kubectl get pods -n storage-lab -w
```

```powershell
# Exec into Redis and add some data
kubectl exec -it deployment/redis -n storage-lab -- redis-cli

# Inside Redis CLI:
SET task:1 "Buy groceries"
SET task:2 "Study Kubernetes"
GET task:1
KEYS task:*
exit
```

Now simulate a crash:
```powershell
# Delete the Redis pod
kubectl delete pod -l app=redis -n storage-lab

# Wait for the new pod
kubectl get pods -n storage-lab -w

# Check — data is GONE!
kubectl exec -it deployment/redis -n storage-lab -- redis-cli KEYS "task:*"
```

Empty result! The data was lost when the pod restarted.

## Exercise 1: Create a PersistentVolumeClaim

```powershell
kubectl apply -f labs/lab-06-storage/pvc.yaml
```

Check the PVC:
```powershell
# View PVC
kubectl get pvc -n storage-lab

# View the auto-created PV
kubectl get pv

# Detailed info
kubectl describe pvc redis-data -n storage-lab
```

The status should be `Bound` — Docker Desktop's storage provisioner automatically created a PersistentVolume.

## Exercise 2: Deploy Redis with Persistent Volume

```powershell
# Delete the old Redis
kubectl delete -f labs/lab-06-storage/redis-no-pv.yaml

# Deploy Redis with PV
kubectl apply -f labs/lab-06-storage/redis-with-pv.yaml

# Wait for it
kubectl get pods -n storage-lab -l app=redis -w
```

## Exercise 3: Test Persistence

Add data to Redis:
```powershell
kubectl exec -it deployment/redis -n storage-lab -- redis-cli

# Inside Redis:
SET task:1 "Buy groceries"
SET task:2 "Study Kubernetes"
SET task:3 "Pass the exam"
KEYS task:*
SAVE
exit
```

Now delete the pod (simulate a crash):
```powershell
kubectl delete pod -l app=redis -n storage-lab

# Wait for the replacement pod
kubectl get pods -n storage-lab -l app=redis -w

# Check — data SURVIVED!
kubectl exec -it deployment/redis -n storage-lab -- redis-cli KEYS "task:*"
```

The data is still there! The new pod mounted the same PersistentVolume.

## Exercise 4: Deploy Full Stack with Persistence

```powershell
kubectl apply -f labs/lab-06-storage/backend.yaml
kubectl apply -f labs/lab-06-storage/frontend.yaml
```

Open **http://localhost:30082** and add several tasks.

Now delete the Redis pod:
```powershell
kubectl delete pod -l app=redis -n storage-lab
```

Wait a moment, then refresh the browser. Your tasks should still be there!

## Exercise 5: Inspect Storage

```powershell
# View all PVCs
kubectl get pvc -n storage-lab

# View all PVs (cluster-wide resource)
kubectl get pv

# View storage classes available
kubectl get storageclass

# Describe the storage class
kubectl describe storageclass hostpath
```

## Exercise 6: Understand Access Modes

```powershell
kubectl get pvc -n storage-lab -o wide
```

| Access Mode | Abbreviation | Meaning |
|-------------|-------------|---------|
| ReadWriteOnce | RWO | Single node read-write |
| ReadOnlyMany | ROX | Multiple nodes read-only |
| ReadWriteMany | RWX | Multiple nodes read-write |

> Docker Desktop uses `hostPath` which only supports `ReadWriteOnce`.

## Clean Up

```powershell
kubectl delete namespace storage-lab
```

> Deleting the namespace also deletes PVCs, but PV data may persist depending on the reclaim policy.

## Checkpoint

You should now be able to:
- [x] Understand why persistent storage is needed
- [x] Create PersistentVolumeClaims
- [x] Mount volumes in pods
- [x] Verify data survives pod restarts
- [x] Inspect storage classes and PVs

---
**Next**: [Lab 07 — Health Checks & Resources](../lab-07-health-checks/README.md)
