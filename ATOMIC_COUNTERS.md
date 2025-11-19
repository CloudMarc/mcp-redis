# Atomic Counter Operations

This document describes the atomic counter operations added to mcp-redis.

## Overview

Atomic counters are one of Redis's most powerful features, enabling thread-safe, distributed counting without race conditions. These operations are perfect for:

- **Analytics**: Page views, API calls, tool execution counts
- **Rate Limiting**: Track requests per time window
- **Quotas**: Monitor usage against limits
- **Real-time Metrics**: Count events as they happen
- **Session Tracking**: Track active sessions

## Available Operations

### `incr` - Increment by 1

Atomically increments the integer value of a key by 1. If the key doesn't exist, it's set to 0 before the operation.

**Parameters:**
- `key` (str): The key to increment

**Returns:**
- The value after incrementing (as string)

**Example:**
```python
await incr("page_views")  # Returns: "1"
await incr("page_views")  # Returns: "2"
await incr("page_views")  # Returns: "3"
```

**Use Cases:**
- Simple counters
- Sequential IDs
- Event counting

---

### `incrby` - Increment by Amount

Atomically increments the integer value of a key by a specified amount.

**Parameters:**
- `key` (str): The key to increment
- `amount` (int): The amount to increment by (can be negative)

**Returns:**
- The value after incrementing (as string)

**Example:**
```python
await incrby("api_calls", 5)      # Returns: "5"
await incrby("api_calls", 10)     # Returns: "15"
await incrby("api_calls", -3)     # Returns: "12"  (decrement)
```

**Use Cases:**
- Batch counting (increment by N)
- Variable increments
- Points/scores systems

---

### `incrbyfloat` - Increment by Float

Atomically increments the float value of a key by a specified float amount.

**Parameters:**
- `key` (str): The key to increment
- `amount` (float): The amount to increment by (can be negative)

**Returns:**
- The value after incrementing (as string)

**Example:**
```python
await incrbyfloat("balance", 10.50)    # Returns: "10.5"
await incrbyfloat("balance", 5.25)     # Returns: "15.75"
await incrbyfloat("balance", -2.50)    # Returns: "13.25"
```

**Use Cases:**
- Financial calculations
- Precise measurements
- Weighted scores

---

### `decr` - Decrement by 1

Atomically decrements the integer value of a key by 1.

**Parameters:**
- `key` (str): The key to decrement

**Returns:**
- The value after decrementing (as string)

**Example:**
```python
await set("available_slots", "10")
await decr("available_slots")  # Returns: "9"
await decr("available_slots")  # Returns: "8"
```

**Use Cases:**
- Inventory tracking
- Available slots
- Countdown timers

---

### `decrby` - Decrement by Amount

Atomically decrements the integer value of a key by a specified amount.

**Parameters:**
- `key` (str): The key to decrement
- `amount` (int): The amount to decrement by (must be positive)

**Returns:**
- The value after decrementing (as string)

**Example:**
```python
await set("credits", "100")
await decrby("credits", 25)    # Returns: "75"
await decrby("credits", 50)    # Returns: "25"
```

**Use Cases:**
- Bulk operations
- Credit/quota consumption
- Resource allocation

---

## Real-World Examples

### Example 1: API Rate Limiting

```python
# Track requests per minute for a user
user_id = "user:123"
minute_key = f"ratelimit:{user_id}:{current_minute}"

# Increment request count
count = int(await incr(minute_key))

# Set expiration on first request
if count == 1:
    await expire(minute_key, 60)  # Expire after 60 seconds

# Check if over limit
if count > 100:
    return "Rate limit exceeded"
```

### Example 2: Tool Execution Analytics

```python
# Track which MCP tools are used most
await incr("tool:bash:executions")
await incr("tool:read:executions")
await incr("tool:write:executions")

# Get top tools
bash_count = await get("tool:bash:executions")
read_count = await get("tool:read:executions")
```

### Example 3: Real-Time Leaderboard

```python
# Update player scores (use sorted sets for actual leaderboards)
await incrby("player:alice:score", 50)
await incrby("player:bob:score", 75)
await incrby("player:charlie:score", 30)
```

### Example 4: Financial Balance Tracking

```python
# Track account balance with precision
await incrbyfloat("account:123:balance", 100.50)
await incrbyfloat("account:123:balance", -25.75)
await incrbyfloat("account:123:balance", 50.00)
# Final balance: 124.75
```

### Example 5: Inventory Management

```python
# Track available inventory
await set("inventory:widget:count", "1000")

# Process order for 50 widgets
remaining = await decrby("inventory:widget:count", 50)

if int(remaining) < 10:
    await publish("alerts", "Low inventory warning!")
```

### Example 6: Session Tracking

```python
# Track active sessions
await incr("sessions:active")  # User logs in
await decr("sessions:active")  # User logs out

# Get current active sessions
active = await get("sessions:active")
```

---

## Atomicity Guarantees

All counter operations are **atomic**, meaning:

1. **Thread-Safe**: Multiple clients can increment the same counter simultaneously without race conditions
2. **Single Operation**: Increment + get happens in one atomic step
3. **No Lost Updates**: Even under high concurrency, no increments are lost
4. **Consistent**: All clients see a consistent sequence of values

**Example of Race Condition Prevention:**
```python
# WITHOUT atomic operations (UNSAFE):
# Client A: value = get("counter")  # Gets 5
# Client B: value = get("counter")  # Gets 5
# Client A: set("counter", value + 1)  # Sets 6
# Client B: set("counter", value + 1)  # Sets 6 (LOST UPDATE!)

# WITH atomic operations (SAFE):
# Client A: incr("counter")  # Returns 6
# Client B: incr("counter")  # Returns 7 (CORRECT!)
```

---

## Error Handling

All counter operations return error messages if:

1. **Type Mismatch**: Key contains non-numeric value
   ```python
   await set("key", "not_a_number")
   await incr("key")  # Error: value is not an integer
   ```

2. **Connection Issues**: Redis server unavailable
   ```python
   # Error: Connection failed
   ```

3. **Timeout**: Operation takes too long
   ```python
   # Error: Operation timed out
   ```

---

## Performance Characteristics

- **Time Complexity**: O(1) - Constant time
- **Network Roundtrips**: 1 per operation
- **Memory**: Minimal - integers use ~8 bytes, floats use ~8 bytes
- **Throughput**: Tens of thousands of operations per second on a single Redis instance

---

## Best Practices

1. **Use Expiration for Temporary Counters**
   ```python
   await incr("temp_counter")
   await expire("temp_counter", 3600)  # Expire in 1 hour
   ```

2. **Use Namespaces in Keys**
   ```python
   # Good: organized, queryable
   await incr("stats:tool:bash:count")
   await incr("stats:tool:read:count")
   
   # Bad: hard to query
   await incr("bash_count")
   await incr("read_count")
   ```

3. **Combine with Other Redis Operations**
   ```python
   # Track both count and timestamps
   await incr("api_calls")
   await zadd("api_call_times", {time.time(): "call"})
   ```

4. **Check Return Values**
   ```python
   result = await incr("counter")
   if "Error" in result:
       logger.error(f"Counter operation failed: {result}")
   else:
       count = int(result)
   ```

---

## Comparison with Other Methods

| Method | Atomicity | Performance | Use Case |
|--------|-----------|-------------|----------|
| `incr`/`decr` | ✅ Atomic | ⚡ Fastest | Integer counters |
| `incrby`/`decrby` | ✅ Atomic | ⚡ Fast | Variable amounts |
| `incrbyfloat` | ✅ Atomic | ⚡ Fast | Decimal values |
| `get` + `set` | ❌ Not Atomic | ⚠️ Race Conditions | Never use for counters |
| Application-side counting | ❌ Not Atomic | 🐌 Slow | Avoid for distributed systems |

---

## Testing

Comprehensive tests are available in `tests/tools/test_string.py` covering:

- ✅ Successful operations
- ✅ Multiple increments/decrements
- ✅ Negative values
- ✅ Large numbers
- ✅ Float precision
- ✅ Error conditions
- ✅ Connection errors
- ✅ Timeout errors
- ✅ Special characters in keys

Run tests with:
```bash
uv run pytest tests/tools/test_string.py::TestAtomicCounters -v
```

---

## Implementation Details

The atomic counter operations are implemented in `src/tools/string.py` and use the official Redis Python client's methods:

- `redis.incr(key)` → `INCR` command
- `redis.incrby(key, amount)` → `INCRBY` command
- `redis.incrbyfloat(key, amount)` → `INCRBYFLOAT` command
- `redis.decr(key)` → `DECR` command
- `redis.decrby(key, amount)` → `DECRBY` command

All operations are exposed as MCP tools using the `@mcp.tool()` decorator.

---

## Further Reading

- [Redis INCR Documentation](https://redis.io/commands/incr/)
- [Redis INCRBY Documentation](https://redis.io/commands/incrby/)
- [Redis INCRBYFLOAT Documentation](https://redis.io/commands/incrbyfloat/)
- [Redis DECR Documentation](https://redis.io/commands/decr/)
- [Redis DECRBY Documentation](https://redis.io/commands/decrby/)
- [Redis Atomic Operations Pattern](https://redis.io/docs/manual/patterns/)
