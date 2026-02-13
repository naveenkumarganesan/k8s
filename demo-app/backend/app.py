"""
Task Manager API — A simple Flask REST API for the K8s Workshop.

Endpoints:
    GET  /api/tasks         - List all tasks
    POST /api/tasks         - Create a new task
    PUT  /api/tasks/<id>    - Update a task (toggle complete)
    DELETE /api/tasks/<id>  - Delete a task
    GET  /api/health        - Health check
    GET  /api/info          - App info (hostname, version, environment)
"""

import os
import json
import uuid
import socket
from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS
import redis

app = Flask(__name__)
CORS(app)

# Configuration from environment variables (will be set via ConfigMaps/Secrets)
APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.environ.get("REDIS_PASSWORD", None)

# Redis connection
r = None


def get_redis():
    """Lazy Redis connection with reconnect logic."""
    global r
    if r is None:
        try:
            r = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                password=REDIS_PASSWORD,
                decode_responses=True,
                socket_connect_timeout=5,
            )
            r.ping()
            app.logger.info(f"Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
        except redis.ConnectionError:
            app.logger.warning("Redis not available, using in-memory storage")
            r = None
    return r


# In-memory fallback when Redis is not available
in_memory_tasks = {}


def get_all_tasks():
    """Retrieve all tasks from Redis or in-memory store."""
    redis_client = get_redis()
    if redis_client:
        try:
            task_keys = redis_client.keys("task:*")
            tasks = []
            for key in task_keys:
                task_data = redis_client.get(key)
                if task_data:
                    tasks.append(json.loads(task_data))
            return sorted(tasks, key=lambda t: t.get("created_at", ""))
        except redis.ConnectionError:
            pass
    return sorted(in_memory_tasks.values(), key=lambda t: t.get("created_at", ""))


def save_task(task):
    """Save a task to Redis or in-memory store."""
    redis_client = get_redis()
    if redis_client:
        try:
            redis_client.set(f"task:{task['id']}", json.dumps(task))
            return
        except redis.ConnectionError:
            pass
    in_memory_tasks[task["id"]] = task


def delete_task_by_id(task_id):
    """Delete a task from Redis or in-memory store."""
    redis_client = get_redis()
    if redis_client:
        try:
            redis_client.delete(f"task:{task_id}")
            return True
        except redis.ConnectionError:
            pass
    if task_id in in_memory_tasks:
        del in_memory_tasks[task_id]
        return True
    return False


def get_task_by_id(task_id):
    """Get a single task by ID."""
    redis_client = get_redis()
    if redis_client:
        try:
            task_data = redis_client.get(f"task:{task_id}")
            if task_data:
                return json.loads(task_data)
            return None
        except redis.ConnectionError:
            pass
    return in_memory_tasks.get(task_id)


# ------- API Routes -------


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    """List all tasks."""
    tasks = get_all_tasks()
    return jsonify({"tasks": tasks, "count": len(tasks)})


@app.route("/api/tasks", methods=["POST"])
def create_task():
    """Create a new task."""
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "title is required"}), 400

    task = {
        "id": str(uuid.uuid4())[:8],
        "title": data["title"],
        "completed": False,
        "created_at": datetime.utcnow().isoformat(),
        "hostname": socket.gethostname(),
    }
    save_task(task)
    return jsonify(task), 201


@app.route("/api/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
    """Toggle task completion status."""
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({"error": "task not found"}), 404

    task["completed"] = not task["completed"]
    save_task(task)
    return jsonify(task)


@app.route("/api/tasks/<task_id>", methods=["DELETE"])
def remove_task(task_id):
    """Delete a task."""
    if delete_task_by_id(task_id):
        return jsonify({"message": "task deleted"})
    return jsonify({"error": "task not found"}), 404


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint — used by Kubernetes liveness/readiness probes."""
    redis_client = get_redis()
    redis_status = "connected"
    if redis_client:
        try:
            redis_client.ping()
        except redis.ConnectionError:
            redis_status = "disconnected"
    else:
        redis_status = "not configured"

    return jsonify({
        "status": "healthy",
        "redis": redis_status,
        "timestamp": datetime.utcnow().isoformat(),
    })


@app.route("/api/info", methods=["GET"])
def info():
    """App info — useful to demonstrate which pod is serving the request."""
    return jsonify({
        "app": "task-manager-api",
        "version": APP_VERSION,
        "environment": ENVIRONMENT,
        "hostname": socket.gethostname(),
        "redis_host": REDIS_HOST,
    })


@app.route("/", methods=["GET"])
def root():
    """Root endpoint."""
    return jsonify({
        "message": "Task Manager API",
        "version": APP_VERSION,
        "docs": "/api/info",
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = ENVIRONMENT == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
