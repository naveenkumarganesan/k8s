# Kubernetes Workshop for College Students

> A hands-on, 2-day workshop (6 hours/day) that takes you from zero to deploying
> real applications on Kubernetes — all running locally on your Windows machine.

## Workshop Overview

| | Day 1: Foundations | Day 2: Real-World K8s |
|---|---|---|
| **Session 1** (1.5 hrs) | Docker & Containers | Scaling & Updates |
| **Session 2** (1.5 hrs) | Kubernetes Introduction | Storage & Networking |
| **Session 3** (1.5 hrs) | Deployments & Services | Production Readiness |
| **Session 4** (1.5 hrs) | Configuration | Full Stack Deployment |

## What You'll Build

A **Task Manager** web application with:
- Python Flask REST API (backend)
- HTML/CSS/JS UI served by Nginx (frontend)
- Redis for data storage

You'll containerize it, deploy it to Kubernetes, scale it, update it, and make it production-ready.

## Prerequisites

- A Windows 10/11 machine with at least **8 GB RAM** and **20 GB free disk space**
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed with Kubernetes enabled
- A text editor (VS Code recommended)
- Basic command-line familiarity
- No prior Docker or Kubernetes experience required!

## Quick Setup

See [setup/README.md](setup/README.md) for detailed Windows setup instructions.

```powershell
# 1. Verify Docker is running
docker version

# 2. Verify Kubernetes is running
kubectl version

# 3. Clone this repo and build the demo app
cd demo-app
docker compose build
```

## Repository Structure

```
k8s-workshop/
├── slides/                    # Presentation slides (Marp markdown)
│   ├── day1-slides.md
│   └── day2-slides.md
├── demo-app/                  # Complete demo application
│   ├── backend/               # Python Flask API
│   ├── frontend/              # Nginx + HTML/JS frontend
│   └── docker-compose.yml
├── labs/                      # Hands-on lab exercises
│   ├── lab-01-docker-basics/
│   ├── lab-02-first-pod/
│   ├── lab-03-deployments-services/
│   ├── lab-04-configmaps-secrets/
│   ├── lab-05-scaling/
│   ├── lab-06-storage/
│   ├── lab-07-health-checks/
│   └── lab-08-full-stack-deploy/
├── setup/                     # Windows setup instructions
├── cheatsheets/               # Quick reference cards
└── README.md                  # This file
```

## How to Use the Slides

Slides are written in [Marp](https://marp.app/) format. You can:

1. **View in VS Code**: Install the "Marp for VS Code" extension
2. **Export to PDF/PPTX**: Use the Marp CLI (`npm install -g @marp-team/marp-cli`)
   ```powershell
   marp slides/day1-slides.md --pdf
   marp slides/day2-slides.md --pptx
   ```
3. **Present directly**: Use Marp CLI's server mode
   ```powershell
   marp -s slides/
   ```

## License

This workshop material is free to use for educational purposes.
