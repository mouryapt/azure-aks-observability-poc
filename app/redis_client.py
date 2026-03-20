"""
Redis Cache client helper — wraps Azure Cache for Redis connection.
Provides get/set/delete with TTL management and connection health checks.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class RedisClient:
    """
    Redis client wrapper for Azure Cache for Redis.
    Abstracts connection management, TTL handling, and hit/miss tracking.
    """

    def __init__(self, host: str, port: int, password: str, ssl: bool = True):
        self.host = host
        self.port = port
        self.password = password
        self.ssl = ssl
        self._client = None
        self._hits = 0
        self._misses = 0
        self._pool_size = 5

    def _get_client(self):
        """Lazy-initialise the Redis connection."""
        if self._client is None:
            try:
                import redis
                self._client = redis.Redis(
                    host=self.host,
                    port=self.port,
                    password=self.password,
                    ssl=self.ssl,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
            except ImportError:
                logger.warning("redis package not installed — using mock client")
                self._client = MockRedisClient()
        return self._client

    def ping(self) -> bool:
        """Health check — returns True if Redis is reachable."""
        try:
            return self._get_client().ping()
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            return False

    def get(self, key: str) -> Optional[str]:
        """Retrieve value by key. Returns None if key doesn't exist or expired."""
        try:
            value = self._get_client().get(key)
            if value is not None:
                self._hits += 1
            else:
                self._misses += 1
            return value
        except Exception as e:
            logger.error(f"Redis GET failed for key={key}: {e}")
            self._misses += 1
            return None

    def set(self, key: str, value: str, ttl: int = 300) -> bool:
        """Set key-value pair with TTL in seconds. Returns True on success."""
        try:
            self._get_client().setex(key, ttl, value)
            return True
        except Exception as e:
            logger.error(f"Redis SET failed for key={key}: {e}")
            return False

    def delete(self, key: str) -> int:
        """Delete a key. Returns number of keys deleted."""
        try:
            return self._get_client().delete(key)
        except Exception as e:
            logger.error(f"Redis DELETE failed for key={key}: {e}")
            return 0

    def hit_rate(self) -> float:
        """Return cache hit rate as a float between 0.0 and 1.0."""
        total = self._hits + self._misses
        if total == 0:
            return 0.0
        return round(self._hits / total, 4)

    def reset_stats(self):
        """Reset hit/miss counters."""
        self._hits = 0
        self._misses = 0

    def pool_size(self) -> int:
        """Return configured connection pool size."""
        return self._pool_size


class MockRedisClient:
    """
    In-memory mock Redis client for testing without a real Redis instance.
    Implements the subset of Redis commands used in this application.
    """

    def __init__(self):
        self._store: dict = {}
        self._ttls: dict = {}

    def ping(self) -> bool:
        return True

    def get(self, key: str) -> Optional[str]:
        return self._store.get(key)

    def setex(self, key: str, ttl: int, value: str):
        self._store[key] = value
        self._ttls[key] = ttl

    def delete(self, *keys) -> int:
        count = 0
        for key in keys:
            if key in self._store:
                del self._store[key]
                count += 1
        return count

    def exists(self, key: str) -> int:
        return 1 if key in self._store else 0

    def ttl(self, key: str) -> int:
        return self._ttls.get(key, -2)

    def keys(self, pattern: str = "*") -> list:
        return list(self._store.keys())

    def flushdb(self):
        self._store.clear()
        self._ttls.clear()
