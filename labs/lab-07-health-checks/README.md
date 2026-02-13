# Lab 07: Health Checks & Resource Limits

**Duration**: 20-25 minutes
**Objective**: Add liveness/readiness probes and resource constraints to make the app production-ready.

## Prerequisites

- Completed Lab 06
- Images built: `task-api:1.0`

## Setup

```powershell
kubectl create namespace health-lab
kubectl apply -f labs/lab-07-health-checks/redis.yaml
```

## Exercise 1: Deploy Without Health Checks

Deploy the backend without probes first:
```powershell
kubectl apply -f labs/lab-07-health-checks/backend-no-probes.yaml
```

```powershell
# Check the pod
kubectl get pods -n health-lab -l app=backend

# The pod shows 1/1 READY immediately
# But what if the app takes time to start?
# Or what if the app is running but broken?
# K8s doesn't know — it just checks if the container process exists.
```

Clean up:
```powershell
kubectl delete deployment backend -n health-lab
```

## Exercise 2: Add Health Probes

Now deploy with liveness and readiness probes:
```powershell
kubectl apply -f labs/lab-07-health-checks/backend-with-probes.yaml
```

```powershell
# Watch the pod start
kubectl get pods -n health-lab -l app=backend -w

# Notice: pod shows 0/1 READY initially (readiness probe hasn't passed yet)
# After a few seconds: 1/1 READY (readiness probe passed!)
```

Inspect the probes:
```powershell
kubectl describe pod -l app=backend -n health-lab
```

Look for the `Liveness` and `Readiness` sections. You'll see:
- Probe type (httpGet)
- URL path (/api/health)
- Timing (delay, period, timeout, thresholds)

## Exercise 3: Test Liveness Probe Failure

Let's see what happens when the liveness probe fails.

Deploy a pod that will intentionally become unhealthy:
```powershell
kubectl apply -f labs/lab-07-health-checks/backend-unhealthy.yaml
```

Watch the pod:
```powershell
kubectl get pods -n health-lab -l version=unhealthy -w
```

After about 30 seconds, you'll see:
1. Pod starts normally
2. The `/api/health` endpoint starts returning errors
3. Liveness probe fails
4. K8s restarts the container
5. RESTARTS count increases

```powershell
# Check events to see probe failures
kubectl describe pod -l version=unhealthy -n health-lab | findstr -i "unhealthy\|liveness\|killing"
```

Clean up the unhealthy pod:
```powershell
kubectl delete deployment backend-unhealthy -n health-lab
```

## Exercise 4: Resource Requests and Limits

Deploy with resource constraints:
```powershell
kubectl apply -f labs/lab-07-health-checks/backend-with-resources.yaml
```

Inspect the resources:
```powershell
kubectl describe pod -l app=backend-resources -n health-lab
```

Look for the `Requests` and `Limits` section:
```
Requests:
  cpu:     100m      ← guaranteed 0.1 CPU
  memory:  128Mi     ← guaranteed 128 MB
Limits:
  cpu:     500m      ← max 0.5 CPU
  memory:  256Mi     ← max 256 MB (killed if exceeded)
```

## Exercise 5: What Happens When Limits Are Exceeded

Deploy a pod with very low memory limit:
```powershell
kubectl apply -f labs/lab-07-health-checks/backend-low-memory.yaml
```

```powershell
# Watch the pod — it may get OOMKilled!
kubectl get pods -n health-lab -l app=low-memory -w

# Check why it was killed
kubectl describe pod -l app=low-memory -n health-lab
```

If the app uses more than 64Mi, Kubernetes kills it with `OOMKilled` status.

Clean up:
```powershell
kubectl delete deployment backend-low-memory -n health-lab 2>/dev/null
```

## Exercise 6: Create a Job

```powershell
kubectl apply -f labs/lab-07-health-checks/job.yaml
```

```powershell
# Watch the job run
kubectl get jobs -n health-lab
kubectl get pods -n health-lab -l job-name=db-seed

# Check the output
kubectl logs -l job-name=db-seed -n health-lab

# The job should complete (status: Completed)
kubectl get pods -n health-lab -l job-name=db-seed
```

## Exercise 7 (Bonus): CronJob

```powershell
kubectl apply -f labs/lab-07-health-checks/cronjob.yaml
```

```powershell
# Watch for scheduled runs (runs every minute for demo)
kubectl get cronjobs -n health-lab

# Wait 1-2 minutes, then check jobs created
kubectl get jobs -n health-lab

# Check the logs of the most recent run
kubectl logs -l app=health-reporter --tail=10 -n health-lab
```

## Clean Up

```powershell
kubectl delete namespace health-lab
```

## Checkpoint

You should now be able to:
- [x] Configure liveness and readiness probes
- [x] Understand probe failure behavior
- [x] Set resource requests and limits
- [x] Understand OOMKilled behavior
- [x] Create Jobs and CronJobs

---
**Next**: [Lab 08 — Full Stack Deployment](../lab-08-full-stack-deploy/README.md)
