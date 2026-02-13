FROM nginx:1.27-alpine

LABEL maintainer="k8s-workshop"
LABEL description="Task Manager Frontend for Kubernetes Workshop"

# Remove default nginx config
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom nginx config and static files
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD wget -q --spider http://localhost/nginx-health || exit 1
