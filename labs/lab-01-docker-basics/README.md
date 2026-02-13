# Lab 01: Docker Basics

**Duration**: 20-25 minutes
**Objective**: Learn to build, run, and manage Docker containers.

## Prerequisites

- Docker Desktop running (whale icon in system tray is active)
- Open a terminal (PowerShell or Windows Terminal)

## Exercise 1: Run Your First Container

```powershell
# Pull and run an Nginx web server
docker run -d -p 8080:80 --name my-nginx nginx:latest
```

Open your browser and go to: **http://localhost:8080**

You should see the Nginx welcome page!

```powershell
# Check running containers
docker ps

# Check logs
docker logs my-nginx

# Stop and remove
docker stop my-nginx
docker rm my-nginx
```

## Exercise 2: Explore a Container

```powershell
# Run an Ubuntu container interactively
docker run -it ubuntu:22.04 /bin/bash
```

Inside the container:
```bash
# You're now inside the container!
cat /etc/os-release     # Check the OS
whoami                   # Check the user
hostname                 # Check the hostname
ls /                     # Look around
exit                     # Leave the container
```

```powershell
# The container stopped when you exited
docker ps -a    # Shows all containers (including stopped)

# Clean up
docker rm $(docker ps -aq)   # Remove all stopped containers
```

## Exercise 3: Build the Backend Image

Navigate to the demo-app directory:

```powershell
cd demo-app\backend
```

Look at the Dockerfile:
```powershell
type Dockerfile
```

Build the image:
```powershell
docker build -t task-api:1.0 .
```

Watch the build progress. Notice the layers being created!

```powershell
# List your images
docker images

# Run the backend (without Redis, it will use in-memory storage)
docker run -d -p 5000:5000 --name test-api task-api:1.0

# Test it
curl http://localhost:5000/api/info
# Or open in browser: http://localhost:5000/api/info

# Check the logs
docker logs test-api

# Clean up
docker stop test-api && docker rm test-api
```

## Exercise 4: Run the Full Stack with Docker Compose

Navigate to the demo-app root:

```powershell
cd demo-app
```

Start all services:
```powershell
docker compose up --build
```

Wait for all three services to start, then open: **http://localhost:8080**

You should see the Task Manager app! Try:
1. Add a few tasks
2. Mark some as complete
3. Delete a task

Look at the terminal — you can see logs from all three services.

Press `Ctrl+C` to stop, then clean up:
```powershell
docker compose down
```

## Exercise 5: Inspect and Understand

```powershell
# Start the stack in the background
docker compose up -d --build

# List running containers
docker ps

# Check resource usage
docker stats --no-stream

# Inspect the network
docker network ls
docker network inspect demo-app_default

# Exec into the backend container
docker exec -it task-api /bin/bash
# Inside: env | sort    (see environment variables)
# Inside: exit

# Stop everything
docker compose down -v    # -v also removes volumes
```

## Checkpoint

You should now be able to:
- [x] Run containers with `docker run`
- [x] Build images with `docker build`
- [x] Manage multi-container apps with `docker compose`
- [x] Inspect containers, logs, and networks

## Key Commands Learned

| Command | Description |
|---------|-------------|
| `docker run -d -p HOST:CONTAINER image` | Run a container |
| `docker ps` | List running containers |
| `docker logs <name>` | View container logs |
| `docker build -t name:tag .` | Build an image |
| `docker exec -it <name> /bin/bash` | Shell into container |
| `docker compose up --build` | Start all services |
| `docker compose down` | Stop all services |

---
**Next**: [Lab 02 — First Pod](../lab-02-first-pod/README.md)
