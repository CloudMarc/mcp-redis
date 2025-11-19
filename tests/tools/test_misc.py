"""Tests for miscellaneous Redis operations."""

import pytest
from redis.exceptions import RedisError, ConnectionError, TimeoutError
from unittest.mock import AsyncMock, MagicMock, patch

from src.tools.misc import delete, type, expire, rename, scan_keys, scan_all_keys


class TestDeleteOperation:
    """Tests for delete operation."""

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_delete_success(self, mock_get_connection):
        """Test successful key deletion."""
        mock_redis = MagicMock()
        mock_redis.delete.return_value = 1
        mock_get_connection.return_value = mock_redis

        result = await delete("test_key")

        assert result == "Successfully deleted test_key"
        mock_redis.delete.assert_called_once_with("test_key")

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_delete_key_not_found(self, mock_get_connection):
        """Test delete when key doesn't exist."""
        mock_redis = MagicMock()
        mock_redis.delete.return_value = 0
        mock_get_connection.return_value = mock_redis

        result = await delete("nonexistent_key")

        assert result == "Key nonexistent_key not found"
        mock_redis.delete.assert_called_once_with("nonexistent_key")

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_delete_redis_error(self, mock_get_connection):
        """Test delete handles Redis errors."""
        mock_redis = MagicMock()
        mock_redis.delete.side_effect = RedisError("Connection failed")
        mock_get_connection.return_value = mock_redis

        result = await delete("test_key")

        assert "Error deleting key test_key:" in result
        assert "Connection failed" in result


class TestTypeOperation:
    """Tests for type operation."""

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_type_string_key(self, mock_get_connection):
        """Test getting type for string key."""
        mock_redis = MagicMock()
        mock_redis.type.return_value = "string"
        mock_redis.ttl.return_value = -1
        mock_get_connection.return_value = mock_redis

        result = await type("test_key")

        assert result == {"key": "test_key", "type": "string", "ttl": -1}
        mock_redis.type.assert_called_once_with("test_key")
        mock_redis.ttl.assert_called_once_with("test_key")

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_type_hash_key(self, mock_get_connection):
        """Test getting type for hash key."""
        mock_redis = MagicMock()
        mock_redis.type.return_value = "hash"
        mock_redis.ttl.return_value = 3600
        mock_get_connection.return_value = mock_redis

        result = await type("user:123")

        assert result == {"key": "user:123", "type": "hash", "ttl": 3600}

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_type_nonexistent_key(self, mock_get_connection):
        """Test getting type for nonexistent key."""
        mock_redis = MagicMock()
        mock_redis.type.return_value = "none"
        mock_redis.ttl.return_value = -2
        mock_get_connection.return_value = mock_redis

        result = await type("nonexistent")

        assert result == {"key": "nonexistent", "type": "none", "ttl": -2}

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_type_redis_error(self, mock_get_connection):
        """Test type handles Redis errors."""
        mock_redis = MagicMock()
        mock_redis.type.side_effect = RedisError("Connection failed")
        mock_get_connection.return_value = mock_redis

        result = await type("test_key")

        assert "error" in result
        assert "Connection failed" in result["error"]

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_type_list_key(self, mock_get_connection):
        """Test getting type for list key."""
        mock_redis = MagicMock()
        mock_redis.type.return_value = "list"
        mock_redis.ttl.return_value = 600
        mock_get_connection.return_value = mock_redis

        result = await type("queue:tasks")

        assert result == {"key": "queue:tasks", "type": "list", "ttl": 600}


class TestExpireOperation:
    """Tests for expire operation."""

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_expire_success(self, mock_get_connection):
        """Test successful expiration setting."""
        mock_redis = MagicMock()
        mock_redis.expire.return_value = True
        mock_get_connection.return_value = mock_redis

        result = await expire("test_key", 3600)

        assert result == "Expiration set to 3600 seconds for 'test_key'."
        mock_redis.expire.assert_called_once_with("test_key", 3600)

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_expire_key_not_found(self, mock_get_connection):
        """Test expire when key doesn't exist."""
        mock_redis = MagicMock()
        mock_redis.expire.return_value = False
        mock_get_connection.return_value = mock_redis

        result = await expire("nonexistent", 60)

        assert result == "Key 'nonexistent' does not exist."

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_expire_redis_error(self, mock_get_connection):
        """Test expire handles Redis errors."""
        mock_redis = MagicMock()
        mock_redis.expire.side_effect = RedisError("Connection failed")
        mock_get_connection.return_value = mock_redis

        result = await expire("test_key", 60)

        assert "Error setting expiration for key 'test_key':" in result
        assert "Connection failed" in result

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_expire_short_ttl(self, mock_get_connection):
        """Test expire with short TTL."""
        mock_redis = MagicMock()
        mock_redis.expire.return_value = True
        mock_get_connection.return_value = mock_redis

        result = await expire("cache:temp", 10)

        assert result == "Expiration set to 10 seconds for 'cache:temp'."

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_expire_long_ttl(self, mock_get_connection):
        """Test expire with long TTL."""
        mock_redis = MagicMock()
        mock_redis.expire.return_value = True
        mock_get_connection.return_value = mock_redis

        result = await expire("persistent:data", 86400)

        assert result == "Expiration set to 86400 seconds for 'persistent:data'."


class TestRenameOperation:
    """Tests for rename operation."""

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_rename_success(self, mock_get_connection):
        """Test successful key rename."""
        mock_redis = MagicMock()
        mock_redis.exists.return_value = True
        mock_redis.rename.return_value = None
        mock_get_connection.return_value = mock_redis

        result = await rename("old_key", "new_key")

        assert result == {
            "status": "success",
            "message": "Renamed key 'old_key' to 'new_key'",
        }
        mock_redis.exists.assert_called_once_with("old_key")
        mock_redis.rename.assert_called_once_with("old_key", "new_key")

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_rename_old_key_not_exists(self, mock_get_connection):
        """Test rename when old key doesn't exist."""
        mock_redis = MagicMock()
        mock_redis.exists.return_value = False
        mock_get_connection.return_value = mock_redis

        result = await rename("nonexistent", "new_key")

        assert result == {"error": "Key 'nonexistent' does not exist."}
        mock_redis.exists.assert_called_once_with("nonexistent")
        mock_redis.rename.assert_not_called()

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_rename_redis_error(self, mock_get_connection):
        """Test rename handles Redis errors."""
        mock_redis = MagicMock()
        mock_redis.exists.return_value = True
        mock_redis.rename.side_effect = RedisError("Connection failed")
        mock_get_connection.return_value = mock_redis

        result = await rename("old_key", "new_key")

        assert "error" in result
        assert "Connection failed" in result["error"]

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_rename_with_special_characters(self, mock_get_connection):
        """Test rename with special characters in key names."""
        mock_redis = MagicMock()
        mock_redis.exists.return_value = True
        mock_redis.rename.return_value = None
        mock_get_connection.return_value = mock_redis

        result = await rename("user:123:profile", "user:456:profile")

        assert result["status"] == "success"
        assert "user:123:profile" in result["message"]
        assert "user:456:profile" in result["message"]


class TestScanKeysOperation:
    """Tests for scan_keys operation."""

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_first_iteration(self, mock_get_connection):
        """Test first iteration of scan_keys."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (1234, [b"key1", b"key2", b"key3"])
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("user:*", count=100, cursor=0)

        assert result["cursor"] == 1234
        assert result["keys"] == ["key1", "key2", "key3"]
        assert result["total_scanned"] == 3
        assert result["scan_complete"] is False
        mock_redis.scan.assert_called_once_with(cursor=0, match="user:*", count=100)

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_final_iteration(self, mock_get_connection):
        """Test final iteration of scan_keys."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [b"key4", b"key5"])
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("user:*", cursor=1234)

        assert result["cursor"] == 0
        assert result["keys"] == ["key4", "key5"]
        assert result["total_scanned"] == 2
        assert result["scan_complete"] is True

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_no_results(self, mock_get_connection):
        """Test scan_keys when no keys match."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [])
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("nonexistent:*")

        assert result["cursor"] == 0
        assert result["keys"] == []
        assert result["total_scanned"] == 0
        assert result["scan_complete"] is True

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_redis_error(self, mock_get_connection):
        """Test scan_keys handles Redis errors."""
        mock_redis = MagicMock()
        mock_redis.scan.side_effect = RedisError("Connection failed")
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("user:*")

        assert "Error scanning keys with pattern 'user:*':" in result
        assert "Connection failed" in result

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_string_keys(self, mock_get_connection):
        """Test scan_keys with string keys (not bytes)."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, ["key1", "key2"])
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("*")

        assert result["keys"] == ["key1", "key2"]

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_custom_count(self, mock_get_connection):
        """Test scan_keys with custom count parameter."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [b"key1"])
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("*", count=50)

        mock_redis.scan.assert_called_once_with(cursor=0, match="*", count=50)

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_keys_mixed_bytes_and_strings(self, mock_get_connection):
        """Test scan_keys with mixed bytes and string keys."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [b"key1", "key2", b"key3"])
        mock_get_connection.return_value = mock_redis

        result = await scan_keys("*")

        assert result["keys"] == ["key1", "key2", "key3"]


class TestScanAllKeysOperation:
    """Tests for scan_all_keys operation."""

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_single_iteration(self, mock_get_connection):
        """Test scan_all_keys with single iteration."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [b"key1", b"key2", b"key3"])
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("user:*")

        assert result == ["key1", "key2", "key3"]
        mock_redis.scan.assert_called_once()

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_multiple_iterations(self, mock_get_connection):
        """Test scan_all_keys with multiple iterations."""
        mock_redis = MagicMock()
        # Simulate multiple scan iterations
        mock_redis.scan.side_effect = [
            (1234, [b"key1", b"key2"]),
            (5678, [b"key3", b"key4"]),
            (0, [b"key5"]),
        ]
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("user:*")

        assert result == ["key1", "key2", "key3", "key4", "key5"]
        assert mock_redis.scan.call_count == 3

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_no_results(self, mock_get_connection):
        """Test scan_all_keys when no keys match."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [])
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("nonexistent:*")

        assert result == []

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_redis_error(self, mock_get_connection):
        """Test scan_all_keys handles Redis errors."""
        mock_redis = MagicMock()
        mock_redis.scan.side_effect = RedisError("Connection failed")
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("user:*")

        assert "Error scanning all keys with pattern 'user:*':" in result
        assert "Connection failed" in result

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_string_keys(self, mock_get_connection):
        """Test scan_all_keys with string keys (not bytes)."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, ["key1", "key2"])
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("*")

        assert result == ["key1", "key2"]

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_custom_batch_size(self, mock_get_connection):
        """Test scan_all_keys with custom batch size."""
        mock_redis = MagicMock()
        mock_redis.scan.return_value = (0, [b"key1"])
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("*", batch_size=50)

        mock_redis.scan.assert_called_once_with(cursor=0, match="*", count=50)

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_mixed_bytes_and_strings(self, mock_get_connection):
        """Test scan_all_keys with mixed bytes and string keys."""
        mock_redis = MagicMock()
        mock_redis.scan.side_effect = [
            (1234, [b"key1", "key2"]),
            (0, ["key3", b"key4"]),
        ]
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("*")

        assert result == ["key1", "key2", "key3", "key4"]

    @pytest.mark.asyncio
    @patch("src.tools.misc.RedisConnectionManager.get_connection")
    async def test_scan_all_keys_large_dataset(self, mock_get_connection):
        """Test scan_all_keys with large dataset (many iterations)."""
        mock_redis = MagicMock()
        # Simulate 10 iterations
        iterations = []
        for i in range(9):
            iterations.append((i + 1, [f"key{i}".encode()]))
        iterations.append((0, [b"key9"]))  # Final iteration
        mock_redis.scan.side_effect = iterations
        mock_get_connection.return_value = mock_redis

        result = await scan_all_keys("*")

        assert len(result) == 10
        assert result == [f"key{i}" for i in range(10)]
        assert mock_redis.scan.call_count == 10
