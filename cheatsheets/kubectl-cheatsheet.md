# kubectl Cheatsheet

Quick reference for the most useful `kubectl` commands.

## Cluster Info

```powershell
kubectl version                    # Client and server version
kubectl cluster-info               # Cluster endpoint info
kubectl get nodes                  # List nodes
kubectl get nodes -o wide          # Nodes with extra details
```

## Viewing Resources

```powershell
kubectl get pods                   # List pods in default namespace
kubectl get pods -n <namespace>    # List pods in specific namespace
kubectl get pods --all-namespaces  # List pods in all namespaces
kubectl get pods -o wide           # Pods with IP and node info
kubectl get pods -w                # Watch for changes (live)
kubectl get pods --show-labels     # Show labels
kubectl get pods -l app=backend    # Filter by label

kubectl get deployments            # List deployments
kubectl get services               # List services
kubectl get all                    # List all resource types
kubectl get all -n <namespace>     # All resources in namespace
```

## Inspecting Resources

```powershell
kubectl describe pod <name>                  # Detailed pod info
kubectl describe deployment <name>           # Detailed deployment info
kubectl describe service <name>              # Detailed service info
kubectl describe node docker-desktop         # Node details

kubectl get pod <name> -o yaml               # Full YAML definition
kubectl get pod <name> -o json               # Full JSON definition
```

## Creating & Updating

```powershell
kubectl apply -f file.yaml          # Create or update from YAML
kubectl apply -f directory/         # Apply all files in a directory

kubectl create namespace <name>     # Create a namespace
kubectl create configmap <name> --from-literal=key=value
kubectl create secret generic <name> --from-literal=key=value
```

## Deleting

```powershell
kubectl delete pod <name>           # Delete a specific pod
kubectl delete -f file.yaml         # Delete resources defined in file
kubectl delete deployment <name>    # Delete a deployment
kubectl delete namespace <name>     # Delete namespace + everything in it
kubectl delete all --all -n <ns>    # Delete all resources in namespace
```

## Logs & Debugging

```powershell
kubectl logs <pod>                  # View pod logs
kubectl logs <pod> -f               # Follow/stream logs
kubectl logs <pod> --tail=50        # Last 50 lines
kubectl logs <pod> -c <container>   # Specific container (multi-container)
kubectl logs -l app=backend         # Logs from all pods with label

kubectl exec -it <pod> -- /bin/sh   # Shell into a pod
kubectl exec -it <pod> -- env       # Run a command in pod

kubectl get events -n <namespace>   # View events
kubectl get events --sort-by='.lastTimestamp'  # Sorted events
```

## Deployments

```powershell
kubectl scale deployment <name> --replicas=5     # Scale
kubectl rollout status deployment <name>          # Watch rollout
kubectl rollout history deployment <name>         # Rollout history
kubectl rollout undo deployment <name>            # Rollback
kubectl rollout undo deployment <name> --to-revision=2  # Specific revision
kubectl rollout restart deployment <name>         # Restart all pods
kubectl set image deployment/<name> <container>=<image>  # Update image
```

## Port Forwarding

```powershell
kubectl port-forward pod/<name> 8080:80          # Pod port forward
kubectl port-forward service/<name> 8080:80      # Service port forward
kubectl port-forward deployment/<name> 8080:80   # Deployment port forward
```

## ConfigMaps & Secrets

```powershell
kubectl get configmaps                    # List ConfigMaps
kubectl describe configmap <name>         # View ConfigMap
kubectl get secret <name> -o yaml         # View Secret (base64)

# Decode a secret value (PowerShell)
[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("<base64>"))
```

## Namespaces

```powershell
kubectl get namespaces               # List all namespaces
kubectl create namespace <name>      # Create namespace
kubectl config set-context --current --namespace=<name>  # Set default
```

## Quick Shortcuts

| Short | Full |
|-------|------|
| `po`  | `pods` |
| `svc` | `services` |
| `deploy` | `deployments` |
| `ns`  | `namespaces` |
| `cm`  | `configmaps` |
| `pv`  | `persistentvolumes` |
| `pvc` | `persistentvolumeclaims` |
| `rs`  | `replicasets` |
| `no`  | `nodes` |

Example: `kubectl get po` = `kubectl get pods`
