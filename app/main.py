"""
Flask REST API — example application
Demonstrates: PostgreSQL connection, Redis caching, health check endpoint
"""

import os
import time
import logging
from flask import Flask, jsonify, request
import psycopg2
import redis

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
def get_db_connection():
    """Return a new PostgreSQL connection."""
    return psycopg2.connect(os.environ["DATABASE_URL"])


def get_redis_client():
    """Return a Redis client instance."""
    return redis.from_url(
        os.environ["REDIS_URL"],
        decode_responses=True,
        socket_connect_timeout=5,
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/health")
def health():
    """Health check endpoint — used by Docker and load balancers."""
    status = {"status": "ok", "checks": {}}
    http_status = 200

    # Check PostgreSQL
    try:
        conn = get_db_connection()
        conn.close()
        status["checks"]["postgres"] = "ok"
    except Exception as e:
        status["checks"]["postgres"] = f"error: {e}"
        status["status"] = "degraded"
        http_status = 503

    # Check Redis
    try:
        r = get_redis_client()
        r.ping()
        status["checks"]["redis"] = "ok"
    except Exception as e:
        status["checks"]["redis"] = f"error: {e}"
        status["status"] = "degraded"
        http_status = 503

    return jsonify(status), http_status


@app.route("/")
def index():
    return jsonify({
        "app": "docker-compose-webapp",
        "version": "1.0.0",
        "docs": "/health"
    })


@app.route("/api/data")
def get_data():
    """
    Example endpoint with Redis caching.
    First request hits PostgreSQL; subsequent requests served from Redis cache.
    """
    cache_key = "example_data"

    try:
        r = get_redis_client()
        cached = r.get(cache_key)
        if cached:
            return jsonify({"source": "cache", "data": cached})
    except Exception as e:
        logger.warning("Redis unavailable: %s", e)

    # Fallback to DB
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT current_timestamp::text")
        result = cur.fetchone()[0]
        cur.close()
        conn.close()

        # Cache for 60 seconds
        try:
            r.setex(cache_key, 60, result)
        except Exception:
            pass

        return jsonify({"source": "database", "data": result})

    except Exception as e:
        logger.error("Database error: %s", e)
        return jsonify({"error": "Database unavailable"}), 503


# ---------------------------------------------------------------------------
# Entry point (dev only — use gunicorn in production)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=os.environ.get("FLASK_ENV") == "development")
