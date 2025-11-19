#!/bin/bash
# Verification script for atomic counters + Makefile setup

echo "🔍 Verifying mcp-redis Development Setup"
echo "=========================================="
echo ""

# Check if we're on the right branch
CURRENT_BRANCH=$(git branch --show-current)
echo "📍 Current branch: $CURRENT_BRANCH"
if [ "$CURRENT_BRANCH" != "feature/atomic-counters" ]; then
    echo "⚠️  Warning: Not on feature/atomic-counters branch"
else
    echo "✅ On correct branch"
fi
echo ""

# Check if Makefile exists
if [ -f "Makefile" ]; then
    echo "✅ Makefile exists"
else
    echo "❌ Makefile NOT found"
fi

# Check if Makefile is in .gitignore
if grep -q "^Makefile$" .gitignore; then
    echo "✅ Makefile is in .gitignore (won't be merged)"
else
    echo "⚠️  Makefile not in .gitignore"
fi
echo ""

# Check atomic counter implementation
echo "📝 Checking atomic counter functions..."
if grep -q "async def incr" src/tools/string.py; then
    echo "✅ incr() implemented"
else
    echo "❌ incr() NOT found"
fi

if grep -q "async def incrby" src/tools/string.py; then
    echo "✅ incrby() implemented"
else
    echo "❌ incrby() NOT found"
fi

if grep -q "async def incrbyfloat" src/tools/string.py; then
    echo "✅ incrbyfloat() implemented"
else
    echo "❌ incrbyfloat() NOT found"
fi

if grep -q "async def decr" src/tools/string.py; then
    echo "✅ decr() implemented"
else
    echo "❌ decr() NOT found"
fi

if grep -q "async def decrby" src/tools/string.py; then
    echo "✅ decrby() implemented"
else
    echo "❌ decrby() NOT found"
fi
echo ""

# Check tests
echo "🧪 Checking tests..."
if grep -q "class TestAtomicCounters" tests/tools/test_string.py; then
    echo "✅ TestAtomicCounters class exists"
    TEST_COUNT=$(grep -c "async def test_" tests/tools/test_string.py)
    echo "✅ Found $TEST_COUNT test functions"
else
    echo "❌ TestAtomicCounters NOT found"
fi
echo ""

# Check documentation
echo "📚 Checking documentation..."
DOCS=(
    "ATOMIC_COUNTERS.md"
    "FEATURE_SUMMARY.md"
    "QUICK_REFERENCE_COUNTERS.md"
    "MAKEFILE_README.md"
    "MAKEFILE_USAGE.md"
)

for doc in "${DOCS[@]}"; do
    if [ -f "$doc" ]; then
        echo "✅ $doc exists"
    else
        echo "⚠️  $doc not found"
    fi
done
echo ""

# Check examples
if [ -f "examples/atomic_counters_demo.py" ]; then
    echo "✅ Demo script exists"
else
    echo "⚠️  Demo script not found"
fi
echo ""

# Test make commands
echo "🔧 Testing Makefile commands..."
if command -v make &> /dev/null; then
    echo "✅ make is available"
    
    # Test help command
    if make help &> /dev/null; then
        echo "✅ 'make help' works"
    else
        echo "❌ 'make help' failed"
    fi
else
    echo "❌ make command not found"
fi
echo ""

# Summary
echo "=========================================="
echo "✅ Setup verification complete!"
echo ""
echo "🚀 Quick Start:"
echo "  make help          # Show all commands"
echo "  make test-counters # Test atomic counters"
echo "  make demo          # Run demo"
echo ""
echo "📖 Read DEVELOPMENT_SETUP_COMPLETE.md for full details"
