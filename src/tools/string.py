import json
from typing import Union, Optional

from redis.exceptions import RedisError
from redis import Redis

from src.common.connection import RedisConnectionManager
from src.common.server import mcp


@mcp.tool()
async def set(
    key: str,
    value: Union[str, bytes, int, float, dict],
    expiration: Optional[int] = None,
) -> str:
    """Set a Redis string value with an optional expiration time.

    Args:
        key (str): The key to set.
        value (str, bytes, int, float, dict): The value to store.
        expiration (int, optional): Expiration time in seconds.

    Returns:
        str: Confirmation message or an error message.
    """
    if isinstance(value, bytes):
        encoded_value = value
    elif isinstance(value, dict):
        encoded_value = json.dumps(value)
    else:
        encoded_value = str(value)

    if isinstance(encoded_value, str):
        encoded_value = encoded_value.encode("utf-8")

    try:
        r: Redis = RedisConnectionManager.get_connection()
        if expiration:
            r.setex(key, expiration, encoded_value)
        else:
            r.set(key, encoded_value)

        return f"Successfully set {key}" + (
            f" with expiration {expiration} seconds" if expiration else ""
        )
    except RedisError as e:
        return f"Error setting key {key}: {str(e)}"


@mcp.tool()
async def get(key: str) -> Union[str, bytes]:
    """Get a Redis string value.

    Args:
        key (str): The key to retrieve.

    Returns:
        str, bytes: The stored value or an error message.
    """
    try:
        r: Redis = RedisConnectionManager.get_connection()
        value = r.get(key)

        if value is None:
            return f"Key {key} does not exist"

        if isinstance(value, bytes):
            try:
                text = value.decode("utf-8")
                return text
            except UnicodeDecodeError:
                return value

        return value
    except RedisError as e:
        return f"Error retrieving key {key}: {str(e)}"


@mcp.tool()
async def incr(key: str) -> str:
    """Atomically increment the integer value of a key by 1.

    If the key does not exist, it is set to 0 before performing the operation.
    Returns an error if the key contains a value of the wrong type or contains
    a string that cannot be represented as an integer.

    Args:
        key (str): The key to increment.

    Returns:
        str: The value of the key after the increment, or an error message.
    """
    try:
        r: Redis = RedisConnectionManager.get_connection()
        result = r.incr(key)
        return str(result)
    except RedisError as e:
        return f"Error incrementing key {key}: {str(e)}"


@mcp.tool()
async def incrby(key: str, amount: int) -> str:
    """Atomically increment the integer value of a key by the specified amount.

    If the key does not exist, it is set to 0 before performing the operation.
    Returns an error if the key contains a value of the wrong type or contains
    a string that cannot be represented as an integer.

    Args:
        key (str): The key to increment.
        amount (int): The amount to increment by (can be negative for decrement).

    Returns:
        str: The value of the key after the increment, or an error message.
    """
    try:
        r: Redis = RedisConnectionManager.get_connection()
        result = r.incrby(key, amount)
        return str(result)
    except RedisError as e:
        return f"Error incrementing key {key} by {amount}: {str(e)}"


@mcp.tool()
async def incrbyfloat(key: str, amount: float) -> str:
    """Atomically increment the float value of a key by the specified amount.

    If the key does not exist, it is set to 0 before performing the operation.
    Returns an error if the key contains a value of the wrong type or contains
    a string that cannot be represented as a float.

    Args:
        key (str): The key to increment.
        amount (float): The amount to increment by (can be negative for decrement).

    Returns:
        str: The value of the key after the increment, or an error message.
    """
    try:
        r: Redis = RedisConnectionManager.get_connection()
        result = r.incrbyfloat(key, amount)
        return str(result)
    except RedisError as e:
        return f"Error incrementing key {key} by {amount}: {str(e)}"


@mcp.tool()
async def decr(key: str) -> str:
    """Atomically decrement the integer value of a key by 1.

    If the key does not exist, it is set to 0 before performing the operation.
    Returns an error if the key contains a value of the wrong type or contains
    a string that cannot be represented as an integer.

    Args:
        key (str): The key to decrement.

    Returns:
        str: The value of the key after the decrement, or an error message.
    """
    try:
        r: Redis = RedisConnectionManager.get_connection()
        result = r.decr(key)
        return str(result)
    except RedisError as e:
        return f"Error decrementing key {key}: {str(e)}"


@mcp.tool()
async def decrby(key: str, amount: int) -> str:
    """Atomically decrement the integer value of a key by the specified amount.

    If the key does not exist, it is set to 0 before performing the operation.
    Returns an error if the key contains a value of the wrong type or contains
    a string that cannot be represented as an integer.

    Args:
        key (str): The key to decrement.
        amount (int): The amount to decrement by (must be positive).

    Returns:
        str: The value of the key after the decrement, or an error message.
    """
    try:
        r: Redis = RedisConnectionManager.get_connection()
        result = r.decrby(key, amount)
        return str(result)
    except RedisError as e:
        return f"Error decrementing key {key} by {amount}: {str(e)}"
