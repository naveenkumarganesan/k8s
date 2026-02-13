# Windows Setup Guide

Complete setup instructions to get Docker Desktop + Kubernetes running on your Windows machine.

## Step 1: System Requirements

- **OS**: Windows 10 (version 2004+) or Windows 11
- **RAM**: 8 GB minimum (16 GB recommended)
- **Disk**: 20 GB free space
- **CPU**: 64-bit with virtualization support (VT-x/AMD-V)

## Step 2: Enable Virtualization

1. Restart your computer and enter BIOS/UEFI (usually press `F2`, `F12`, or `DEL` during boot)
2. Find **Intel VT-x** or **AMD-V** setting and enable it
3. Save and restart

To verify, open Task Manager → Performance → CPU → check "Virtualization: Enabled"

## Step 3: Enable WSL 2

Open **PowerShell as Administrator** and run:

```powershell
# Enable WSL
wsl --install

# Set WSL 2 as default
wsl --set-default-version 2

# Restart your computer after this
```

## Step 4: Install Docker Desktop

1. Download from: https://www.docker.com/products/docker-desktop/
2. Run the installer — select **"Use WSL 2 instead of Hyper-V"**
3. Complete installation and restart if prompted
4. Launch Docker Desktop and accept the terms

### Verify Docker

Open **PowerShell** (regular, not admin):

```powershell
docker version
```

You should see both Client and Server versions.

```powershell
docker run hello-world
```

You should see "Hello from Docker!"

## Step 5: Enable Kubernetes in Docker Desktop

1. Open **Docker Desktop**
2. Click the **gear icon** (Settings)
3. Go to **Kubernetes** in the left sidebar
4. Check **"Enable Kubernetes"**
5. Click **"Apply & Restart"**
6. Wait for the Kubernetes status indicator (bottom-left) to turn **green**

> This may take 5-10 minutes on first setup as it downloads Kubernetes components.

## Step 6: Verify Kubernetes

```powershell
# Check kubectl is available
kubectl version

# Check cluster is running
kubectl cluster-info

# Check nodes
kubectl get nodes
```

You should see one node named `docker-desktop` in `Ready` status.

## Step 7: Configure Resources (Recommended)

In Docker Desktop Settings → Resources:

- **CPUs**: At least 2 (4 recommended)
- **Memory**: At least 4 GB (6-8 GB recommended)
- **Disk**: At least 20 GB

## Step 8: Install Helpful Tools

### VS Code (Text Editor)

Download from: https://code.visualstudio.com/

Recommended extensions:
- **Docker** (ms-azuretools.vscode-docker)
- **Kubernetes** (ms-kubernetes-tools.vscode-kubernetes-tools)
- **YAML** (redhat.vscode-yaml)
- **Marp** (marp-team.marp-vscode) — for viewing slides

### Windows Terminal (Optional but Recommended)

Available from Microsoft Store — provides a better terminal experience.

## Step 9: Verify Everything Works

Run the complete verification:

```powershell
Write-Host "=== Docker ===" -ForegroundColor Green
docker version --format "Docker {{.Client.Version}}"

Write-Host "`n=== Kubernetes ===" -ForegroundColor Green
kubectl version --short 2>$null

Write-Host "`n=== Cluster Info ===" -ForegroundColor Green
kubectl cluster-info

Write-Host "`n=== Nodes ===" -ForegroundColor Green
kubectl get nodes

Write-Host "`n=== Ready for workshop! ===" -ForegroundColor Green
```

## Troubleshooting

### "kubectl: command not found"
- Ensure Docker Desktop is running
- Restart your terminal after installing Docker Desktop

### Kubernetes won't start
- Go to Docker Desktop → Settings → Kubernetes → **Reset Kubernetes Cluster**
- Ensure WSL 2 is properly installed: `wsl --status`
- Ensure you have enough RAM (close other apps)

### Docker commands are slow
- Increase resources in Docker Desktop → Settings → Resources
- Ensure WSL 2 is being used (not Hyper-V backend)

### "Unable to connect to the server"
- Check Docker Desktop is running (look for the whale icon in system tray)
- Check the Kubernetes indicator is green
- Run: `kubectl config use-context docker-desktop`

## Pre-Workshop Checklist

- [ ] Docker Desktop installed and running
- [ ] Kubernetes enabled and green
- [ ] `docker version` works
- [ ] `kubectl get nodes` shows `docker-desktop` Ready
- [ ] VS Code installed with recommended extensions
- [ ] This repository cloned to your machine
