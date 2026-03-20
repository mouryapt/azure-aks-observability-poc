"""
Sample FastAPI application demonstrating Azure AKS deployment patterns.
Integrates Redis Cache, PostgreSQL, and Azure Key Vault secrets.
"""

import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

from .redis_client import RedisClient
from .db import DatabaseClient

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AKS Observability POC",
    description="Demo app for Azure AKS + GitHub Actions + Prometheus/Grafana POC",
    version="1.0.0",
)

redis_client = RedisClient(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    password=os.getenv("REDIS_PASSWORD", ""),
)

db_client = DatabaseClient(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    database=os.getenv("POSTGRES_DB", "appdb"),
    user=os.getenv("POSTGRES_USER", "appuser"),
    password=os.getenv("POSTGRES_PASSWORD", ""),
)


class HealthResponse(BaseModel):
    status: str
    redis: str
    database: str
    version: str


class CacheItem(BaseModel):
    key: str
    value: str
    ttl: Optional[int] = 300


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health endpoint for AKS liveness/readiness probes."""
    redis_status = "ok" if redis_client.ping() else "degraded"
    db_status = "ok" if db_client.ping() else "degraded"
    return HealthResponse(
        status="ok",
        redis=redis_status,
        database=db_status,
        version="1.0.0",
    )


@app.get("/ready")
async def readiness_probe():
    """Readiness probe — returns 200 only when all dependencies are up."""
    if not redis_client.ping() or not db_client.ping():
        raise HTTPException(status_code=503, detail="Dependencies not ready")
    return {"ready": True}


@app.post("/cache")
async def set_cache(item: CacheItem):
    """Set a value in Redis Cache with optional TTL."""
    success = redis_client.set(item.key, item.value, ttl=item.ttl)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to write to Redis")
    return {"cached": True, "key": item.key, "ttl": item.ttl}


@app.get("/cache/{key}")
async def get_cache(key: str):
    """Retrieve a value from Redis Cache."""
    value = redis_client.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found or expired")
    return {"key": key, "value": value}


@app.delete("/cache/{key}")
async def delete_cache(key: str):
    """Delete a key from Redis Cache."""
    redis_client.delete(key)
    return {"deleted": key}


@app.get("/metrics-summary")
async def metrics_summary():
    """Return application metrics for Prometheus scraping (simplified)."""
    return {
        "cache_hit_rate": redis_client.hit_rate(),
        "db_connection_pool_size": db_client.pool_size(),
        "app_version": "1.0.0",
    }
