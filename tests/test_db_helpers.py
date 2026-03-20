"""
Tests for PostgreSQL Flexible Server database client helpers.
Uses MockConnection for testing without a live database.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from app.db import DatabaseClient, build_dsn, parse_postgres_url, MockConnection, MockCursor


class TestDatabaseClientInit:
    """Tests for DatabaseClient initialisation."""

    def test_client_stores_host(self):
        client = DatabaseClient("myhost", 5432, "mydb", "user", "pass")
        assert client.host == "myhost"

    def test_client_stores_port(self):
        client = DatabaseClient("myhost", 5432, "mydb", "user", "pass")
        assert client.port == 5432

    def test_client_stores_database(self):
        client = DatabaseClient("myhost", 5432, "mydb", "user", "pass")
        assert client.database == "mydb"

    def test_client_default_ssl_mode(self):
        client = DatabaseClient("myhost", 5432, "mydb", "user", "pass")
        assert client.ssl_mode == "require"

    def test_client_custom_ssl_mode(self):
        client = DatabaseClient("myhost", 5432, "mydb", "user", "pass", ssl_mode="verify-full")
        assert client.ssl_mode == "verify-full"

    def test_pool_size_default(self):
        client = DatabaseClient("h", 5432, "db", "u", "p")
        assert client.pool_size() == 2

    def test_pool_max_default(self):
        client = DatabaseClient("h", 5432, "db", "u", "p")
        assert client.pool_max() == 10

    def test_connection_string_excludes_password(self):
        client = DatabaseClient("myhost", 5432, "mydb", "myuser", "supersecret")
        dsn = client.connection_string()
        assert "supersecret" not in dsn
        assert "myhost" in dsn
        assert "myuser" in dsn


class TestMockConnection:
    """Tests for MockConnection and MockCursor."""

    def test_mock_connection_commit(self):
        conn = MockConnection()
        conn.commit()  # Should not raise

    def test_mock_connection_rollback(self):
        conn = MockConnection()
        conn.rollback()  # Should not raise

    def test_mock_cursor_select_one(self):
        cursor = MockCursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        assert result == (1,)

    def test_mock_cursor_context_manager(self):
        conn = MockConnection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
        assert row == (1,)


class TestBuildDSN:
    """Tests for DSN string builder."""

    def test_dsn_contains_host(self):
        dsn = build_dsn("dbhost", 5432, "mydb", "user", "pass")
        assert "host=dbhost" in dsn

    def test_dsn_contains_port(self):
        dsn = build_dsn("dbhost", 5432, "mydb", "user", "pass")
        assert "port=5432" in dsn

    def test_dsn_contains_dbname(self):
        dsn = build_dsn("dbhost", 5432, "mydb", "user", "pass")
        assert "dbname=mydb" in dsn

    def test_dsn_ssl_mode_default(self):
        dsn = build_dsn("h", 5432, "db", "u", "p")
        assert "sslmode=require" in dsn


class TestParsePostgresURL:
    """Tests for PostgreSQL URL parser."""

    def test_parse_full_url(self):
        url = "postgresql://myuser:mypassword@myhost:5432/mydb"
        result = parse_postgres_url(url)
        assert result["host"] == "myhost"
        assert result["port"] == "5432"
        assert result["database"] == "mydb"
        assert result["user"] == "myuser"

    def test_parse_url_extracts_password(self):
        url = "postgresql://user:secret123@host:5432/db"
        result = parse_postgres_url(url)
        assert result["password"] == "secret123"

    def test_parse_url_default_port(self):
        url = "postgresql://user:pass@host/db"
        result = parse_postgres_url(url)
        assert result["port"] == "5432"
