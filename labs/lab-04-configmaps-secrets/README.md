# Lab 04: ConfigMaps & Secrets

**Duration**: 20-25 minutes
**Objective**: Externalize configuration using ConfigMaps and Secrets, and organize resources with Namespaces.

## Prerequisites

- Completed Lab 03
- Images built: `task-api:1.0`, `task-frontend:1.0`

## Exercise 1: Create a Namespace

```powershell
kubectl apply -f labs/lab-04-configmaps-secrets/namespace.yaml
```

```powershell
# List namespaces
kubectl get namespaces

# You should see "workshop" in the list
```

From now on, we'll deploy everything to the `workshop` namespace using `-n workshop`.

## Exercise 2: Create a ConfigMap

Look at the ConfigMap:
```powershell
type labs\lab-04-configmaps-secrets\configmap.yaml
```

Apply it:
```powershell
kubectl apply -f labs/lab-04-configmaps-secrets/configmap.yaml
```

Inspect it:
```powershell
# List ConfigMaps in the workshop namespace
kubectl get configmaps -n workshop

# View the contents
kubectl describe configmap app-config -n workshop

# View as YAML
kubectl get configmap app-config -n workshop -o yaml
```

## Exercise 3: Create a Secret

```powershell
# Method 1: From YAML file
kubectl apply -f labs/lab-04-configmaps-secrets/secret.yaml

# Method 2: Imperatively (alternative — try this too!)
kubectl create secret generic my-test-secret \
  --from-literal=username=admin \
  --from-literal=password=supersecret \
  -n workshop
```

Inspect secrets:
```powershell
# List secrets
kubectl get secrets -n workshop

# Describe (notice values are hidden!)
kubectl describe secret app-secrets -n workshop

# View the base64 values
kubectl get secret app-secrets -n workshop -o yaml

# Decode a value (PowerShell)
[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("cGFzc3dvcmQxMjM="))
```

## Exercise 4: Deploy Redis with Namespace

```powershell
kubectl apply -f labs/lab-04-configmaps-secrets/redis-deployment.yaml
kubectl apply -f labs/lab-04-configmaps-secrets/redis-service.yaml
```

## Exercise 5: Deploy Backend with ConfigMap and Secret

```powershell
kubectl apply -f labs/lab-04-configmaps-secrets/backend-deployment.yaml
kubectl apply -f labs/lab-04-configmaps-secrets/backend-service.yaml
```

Verify environment variables are injected:
```powershell
# Get a backend pod name
kubectl get pods -n workshop -l app=backend

# Exec into it and check env vars
kubectl exec -it <pod-name> -n workshop -- env | sort
```

You should see:
- `ENVIRONMENT=production` (from ConfigMap)
- `APP_VERSION=2.0.0` (from ConfigMap)
- `REDIS_PASSWORD=password123` (from Secret)

Test the API:
```powershell
kubectl port-forward service/backend-service 5000:5000 -n workshop
```

In another terminal:
```powershell
curl http://localhost:5000/api/info
```

The response should show `version: 2.0.0` and `environment: production`.

## Exercise 6: Update a ConfigMap

```powershell
# Edit the ConfigMap directly
kubectl edit configmap app-config -n workshop
```

Change `APP_VERSION` to `2.1.0`, save, and exit.

> **Note**: Existing pods don't auto-reload env vars. You need to restart:

```powershell
kubectl rollout restart deployment backend -n workshop
```

Now check the new version:
```powershell
kubectl port-forward service/backend-service 5000:5000 -n workshop
# In another terminal:
curl http://localhost:5000/api/info
```

## Exercise 7: Deploy Frontend

```powershell
kubectl apply -f labs/lab-04-configmaps-secrets/frontend-deployment.yaml
kubectl apply -f labs/lab-04-configmaps-secrets/frontend-service.yaml
```

Open **http://localhost:30080** and verify the app works with the configured settings.

## Clean Up

```powershell
# Delete the entire namespace (removes everything inside it)
kubectl delete namespace workshop
```

## Checkpoint

You should now be able to:
- [x] Create and use Namespaces
- [x] Store configuration in ConfigMaps
- [x] Store sensitive data in Secrets
- [x] Inject config as environment variables
- [x] Update configuration and restart pods

---
**Next**: [Lab 05 — Scaling & Updates](../lab-05-scaling/README.md)
