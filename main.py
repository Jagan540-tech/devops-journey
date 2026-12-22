"""DevOps Journey - sample Flask application used in every lab phase."""
import os
import time

import redis
from flask import Flask, Response, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
START_TIME = time.time()
REQUESTS = Counter("devops_app_requests_total", "Total HTTP requests", ["endpoint"])


def get_redis():
    """Create a Redis client. Host is resolved by container name on app-net."""
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        socket_connect_timeout=2,
        decode_responses=True,
    )


def create_app():
    app = Flask(__name__)

    @app.route("/")
    def index():
        REQUESTS.labels("/").inc()
        return "Welcome to the DevOps Journey: From Code to Cloud!"

    @app.route("/health")
    def health():
        REQUESTS.labels("/health").inc()
        return jsonify({"status": "UP"})

    @app.route("/version")
    def version():
        REQUESTS.labels("/version").inc()
        return jsonify({"version": APP_VERSION, "uptime_seconds": int(time.time() - START_TIME)})

    @app.route("/visits")
    def visits():
        """Counter stored in Redis - proves container DNS + volume persistence."""
        REQUESTS.labels("/visits").inc()
        try:
            count = get_redis().incr("visits")
        except redis.exceptions.RedisError as exc:
            return jsonify({"status": "DOWN", "error": str(exc)}), 503
        return jsonify({"visits": count})

    @app.route("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
