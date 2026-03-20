"""
PostgreSQL Flexible Server database client helper.
Provides connection management, health checks, and schema utilities
for Azure PostgreSQL Flexible Server.
"""

import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class DatabaseClient:
    """
    PostgreSQL client wrapper for Azure PostgreSQL Flexible Server.
    Handles connection pooling simulation, health checks, and query execution.
    """

    def __init__(
        self,
        host: str,
        port: int,
        database: str,
        user: str,
        password: str,
        ssl_mode: str = "require",
        pool_min: int = 2,
        pool_max: int = 10,
    ):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.ssl_mode = ssl_mode
        self._pool_min = pool_min
        self._pool_max = pool_max
        self._connection = None
        self._pool_current = pool_min

    def _get_connection(self):
        """Return a database connection, creating one if needed."""
        if self._connection is None:
            try:
                import psycopg2
                self._connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    dbname=self.database,
                    user=self.user,
                    password=self.password,
                    sslmode=self.ssl_mode,
                    connect_timeout=10,
                )
            except ImportError:
                logger.warning("psycopg2 not available — using mock connection")
                self._connection = MockConnection()
            except Exception as e:
                logger.error(f"DB connection failed: {e}")
                raise
        return self._connection

    def ping(self) -> bool:
        """Health check — returns True if database is reachable."""
        try:
            conn = self._get_connection()
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"DB ping failed: {e}")
            return False

    def execute(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Execute a query and return results as list of dicts."""
        try:
            conn = self._get_connection()
            with conn.cursor() as cur:
                cur.execute(query, params)
                if cur.description:
                    columns = [desc[0] for desc in cur.description]
                    return [dict(zip(columns, row)) for row in cur.fetchall()]
                conn.commit()
                return []
        except Exception as e:
            logger.error(f"DB execute failed: {e}")
            raise

    def pool_size(self) -> int:
        """Return current connection pool size."""
        return self._pool_current

    def pool_max(self) -> int:
        """Return maximum connection pool size."""
        return self._pool_max

    def connection_string(self) -> str:
        """Return sanitised connection string (no password) for logging."""
        return (
            f"postgresql://{self.user}@{self.host}:{self.port}"
            f"/{self.database}?sslmode={self.ssl_mode}"
        )


def build_dsn(host: str, port: int, database: str, user: str, password: str, ssl_mode: str = "require") -> str:
    """Build a PostgreSQL DSN string for Azure PostgreSQL Flexible Server."""
    return (
        f"host={host} port={port} dbname={database} "
        f"user={user} password={password} sslmode={ssl_mode}"
    )


def parse_postgres_url(url: str) -> Dict[str, str]:
    """
    Parse a postgres:// URL into connection parameters dict.
    e.g. postgresql://user:pass@host:5432/dbname
    """
    from urllib.parse import urlparse
    parsed = urlparse(url)
    return {
        "host": parsed.hostname or "localhost",
        "port": str(parsed.port or 5432),
        "database": parsed.path.lstrip("/"),
        "user": parsed.username or "",
        "password": parsed.password or "",
    }


class MockConnection:
    """Mock database connection for testing without a real PostgreSQL instance."""

    def cursor(self):
        return MockCursor()

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass


class MockCursor:
    """Mock database cursor."""

    def __init__(self):
        self.description = None
        self._results = []

    def execute(self, query: str, params=None):
        if query.strip().upper() == "SELECT 1":
            self.description = [("?column?",)]
            self._results = [(1,)]

    def fetchall(self):
        return self._results

    def fetchone(self):
        return self._results[0] if self._results else None

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
