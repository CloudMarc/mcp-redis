# Atomic Counters - Quick Reference

## 🚀 Commands

| Command | Purpose | Example | Returns |
|---------|---------|---------|---------|
| `incr(key)` | Increment by 1 | `incr("views")` | `"1"` |
| `incrby(key, amount)` | Increment by N | `incrby("score", 10)` | `"10"` |
| `incrbyfloat(key, amount)` | Increment by float | `incrbyfloat("balance", 12.50)` | `"12.5"` |
| `decr(key)` | Decrement by 1 | `decr("lives")` | `"2"` |
| `decrby(key, amount)` | Decrement by N | `decrby("stock", 5)` | `"95"` |

## 💡 Common Patterns

### Rate Limiting
```python
count = int(await incr(f"rate:{user}:{minute}"))
if count == 1:
    await expire(f"rate:{user}:{minute}", 60)
if count > 100:
    return "Rate limited"
```

### Analytics
```python
await incr("api:calls:total")
await incr(f"api:endpoint:{endpoint}")
await incr(f"user:{user_id}:actions")
```

### Inventory
```python
remaining = int(await decrby("inventory:widget", quantity))
if remaining < 10:
    await publish("alerts", "Low stock!")
```

### Session Tracking
```python
await incr("sessions:active")   # Login
await decr("sessions:active")   # Logout
```

### Financial
```python
await incrbyfloat("account:balance", 100.50)
await incrbyfloat("account:balance", -25.00)
```

## ⚡ Key Features

- ✅ **Atomic** - No race conditions
- ✅ **Thread-safe** - Safe for distributed systems
- ✅ **Auto-create** - Keys created if missing (start at 0)
- ✅ **Fast** - O(1) time complexity
- ✅ **Reliable** - Returns new value or error

## 📚 Documentation

- **Full docs**: `ATOMIC_COUNTERS.md`
- **Examples**: `examples/atomic_counters_demo.py`
- **Tests**: `tests/tools/test_string.py`
- **Summary**: `FEATURE_SUMMARY.md`

## 🧪 Testing

```bash
# Run tests
uv run pytest tests/tools/test_string.py::TestAtomicCounters -v

# Run demo
python examples/atomic_counters_demo.py
```

## ⚠️ Important Notes

1. **Keys are created automatically** if they don't exist (start at 0)
2. **Returns strings** - convert with `int()` or `float()` if needed
3. **Errors are strings** - check for "Error" prefix
4. **Negative amounts** work in `incrby` and `incrbyfloat`
5. **Non-numeric values** will cause errors

## 🎯 When to Use

| Use Case | Tool |
|----------|------|
| Simple counting | `incr` / `decr` |
| Batch operations | `incrby` / `decrby` |
| Money/decimals | `incrbyfloat` |
| Page views | `incr` |
| API quotas | `incrby` |
| Stock levels | `decrby` |
| Account balance | `incrbyfloat` |
| Active users | `incr` / `decr` |

## 🔄 Migration from Old Code

### Before (UNSAFE - Race Condition!)
```python
value = await get("counter")
value = int(value) if value else 0
await set("counter", str(value + 1))
```

### After (SAFE - Atomic!)
```python
await incr("counter")
```

---

**Branch**: `feature/atomic-counters` | **Files**: 5 | **Lines**: +1178 | **Tests**: 20 ✅
