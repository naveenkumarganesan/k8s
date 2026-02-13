# Docker Cheatsheet

Quick reference for the most useful Docker commands.

## Images

```powershell
docker images                        # List local images
docker pull <image>:<tag>            # Download an image
docker build -t <name>:<tag> .       # Build from Dockerfile
docker tag <image> <new-name>:<tag>  # Tag an image
docker rmi <image>                   # Remove an image
docker image prune                   # Remove unused images
```

## Containers

```powershell
docker run -d -p 8080:80 --name <name> <image>  # Run detached
docker run -it <image> /bin/sh       # Run interactive
docker ps                            # List running containers
docker ps -a                         # List all (including stopped)
docker stop <name>                   # Stop a container
docker start <name>                  # Start a stopped container
docker rm <name>                     # Remove a container
docker rm -f <name>                  # Force remove (even if running)
```

## Logs & Debugging

```powershell
docker logs <name>                   # View logs
docker logs -f <name>               # Follow logs
docker exec -it <name> /bin/sh      # Shell into container
docker exec <name> env              # Run command in container
docker inspect <name>               # Full container details
docker stats                         # Live resource usage
```

## Docker Compose

```powershell
docker compose up                    # Start all services
docker compose up -d                 # Start in background
docker compose up --build            # Rebuild and start
docker compose down                  # Stop and remove
docker compose down -v               # Also remove volumes
docker compose logs                  # View all logs
docker compose logs -f <service>     # Follow specific service
docker compose ps                    # List services
docker compose exec <service> sh     # Shell into service
```

## Networking

```powershell
docker network ls                    # List networks
docker network inspect <name>        # Network details
docker network create <name>         # Create a network
```

## Volumes

```powershell
docker volume ls                     # List volumes
docker volume create <name>          # Create a volume
docker volume rm <name>              # Remove a volume
docker volume prune                  # Remove unused volumes
```

## Cleanup

```powershell
docker system prune                  # Remove all unused data
docker system prune -a               # Remove everything unused
docker system df                     # Show disk usage
```

## Common Flags

| Flag | Description |
|------|-------------|
| `-d` | Detached mode (background) |
| `-p HOST:CONTAINER` | Port mapping |
| `--name` | Name the container |
| `-e KEY=VALUE` | Set environment variable |
| `-v HOST:CONTAINER` | Mount volume |
| `--rm` | Auto-remove when stopped |
| `-it` | Interactive + TTY (for shell) |
| `--network` | Connect to network |
