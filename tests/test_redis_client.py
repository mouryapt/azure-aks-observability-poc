"""
Tests for Redis Cache client helper.
Uses MockRedisClient for testing without a live Azure Cache for Redis instance.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from app.redis_client import RedisClient, MockRedisClient


class TestMockRedisClient:
    """Unit tests for MockRedisClient used in test environments."""

    def setup_method(self):
        self.mock = MockRedisClient()

    def test_ping_returns_true(self):
        assert self.mock.ping() is True

    def test_set_and_get_value(self):
        self.mock.setex("key1", 300, "value1")
        assert self.mock.get("key1") == "value1"

    def test_get_nonexistent_key_returns_none(self):
        assert self.mock.get("nonexistent") is None

    def test_delete_existing_key(self):
        self.mock.setex("key2", 300, "value2")
        count = self.mock.delete("key2")
        assert count == 1
        assert self.mock.get("key2") is None

    def test_delete_nonexistent_key_returns_zero(self):
        count = self.mock.delete("ghost_key")
        assert count == 0

    def test_exists_for_present_key(self):
        self.mock.setex("present", 300, "here")
        assert self.mock.exists("present") == 1

    def test_exists_for_absent_key(self):
        assert self.mock.exists("absent") == 0

    def test_ttl_stored_correctly(self):
        self.mock.setex("ttl_key", 600, "data")
        assert self.mock.ttl("ttl_key") == 600

    def test_keys_returns_all_keys(self):
        self.mock.flushdb()
        self.mock.setex("a", 10, "1")
        self.mock.setex("b", 10, "2")
        self.mock.setex("c", 10, "3")
        keys = self.mock.keys()
        assert set(keys) == {"a", "b", "c"}

    def test_flushdb_clears_all_data(self):
        self.mock.setex("x", 10, "data")
        self.mock.flushdb()
        assert self.mock.get("x") is None
        assert self.mock.keys() == []


class TestRedisClientHitRate:
    """Tests for RedisClient hit rate tracking."""

    def setup_method(self):
        self.client = RedisClient(
            host="localhost", port=6380, password="", ssl=False
        )
        # Inject mock client
        self.mock = MockRedisClient()
        self.client._client = self.mock

    def test_hit_rate_starts_at_zero(self):
        assert self.client.hit_rate() == 0.0

    def test_hit_rate_after_hit(self):
        self.mock.setex("hit_key", 300, "value")
        self.client.get("hit_key")
        self.client.get("hit_key")
        # 2 hits, 0 misses
        assert self.client.hit_rate() == 1.0

    def test_hit_rate_after_miss(self):
        self.client.get("nonexistent_key_xyz")
        assert self.client.hit_rate() == 0.0

    def test_hit_rate_mixed(self):
        self.mock.setex("exists", 300, "val")
        self.client.get("exists")      # hit
        self.client.get("missing")     # miss
        assert self.client.hit_rate() == 0.5

    def test_reset_stats_clears_counters(self):
        self.mock.setex("k", 300, "v")
        self.client.get("k")
        self.client.reset_stats()
        assert self.client.hit_rate() == 0.0

    def test_set_returns_true_on_success(self):
        result = self.client.set("new_key", "new_value", ttl=120)
        assert result is True

    def test_set_stores_value(self):
        self.client.set("set_key", "set_val", ttl=60)
        assert self.client.get("set_key") == "set_val"

    def test_delete_via_client(self):
        self.mock.setex("del_key", 300, "to_delete")
        self.client.delete("del_key")
        assert self.client.get("del_key") is None

    def test_ping_via_mock(self):
        assert self.client.ping() is True

    def test_pool_size(self):
        assert self.client.pool_size() == 5
