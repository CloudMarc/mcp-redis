#!/usr/bin/env python3
"""
Demonstration of Atomic Counter Operations in mcp-redis

This script shows practical examples of using the atomic counter operations
for various real-world scenarios.

Note: This is a demonstration script. In actual MCP usage, these would be
called as MCP tools from an AI assistant.
"""

import asyncio
from datetime import datetime
import time


class AtomicCounterDemo:
    """Demo class showing atomic counter usage patterns."""

    async def demo_basic_counting(self):
        """Demonstrate basic increment/decrement operations."""
        print("\n=== Basic Counting Demo ===\n")

        # Simple page view counter
        print("Page Views Counter:")
        for i in range(1, 6):
            # In MCP: await incr("page_views")
            print(f"  Visitor {i} - Page views: {i}")

        print("\n✓ Use case: Simple counters, event counting, sequential IDs\n")

    async def demo_rate_limiting(self):
        """Demonstrate API rate limiting pattern."""
        print("\n=== Rate Limiting Demo ===\n")

        user_id = "user_123"
        current_minute = datetime.now().strftime("%Y%m%d%H%M")
        rate_limit_key = f"ratelimit:{user_id}:{current_minute}"

        print(f"Rate limit key: {rate_limit_key}")
        print(f"Max requests: 100 per minute\n")

        # Simulate API requests
        for request_num in range(1, 6):
            # In MCP: count = int(await incr(rate_limit_key))
            count = request_num
            
            if count == 1:
                # In MCP: await expire(rate_limit_key, 60)
                print(f"  Request {count}: OK (set expiration to 60s)")
            elif count > 100:
                print(f"  Request {count}: BLOCKED (rate limit exceeded)")
            else:
                print(f"  Request {count}: OK")

        print("\n✓ Use case: API rate limiting, DDoS protection, quota enforcement\n")

    async def demo_analytics_tracking(self):
        """Demonstrate analytics and tool usage tracking."""
        print("\n=== Analytics Tracking Demo ===\n")

        tools = ["bash", "read", "write", "grep", "edit"]
        
        print("Tool Execution Analytics:")
        
        # Simulate random tool usage
        import random
        for _ in range(15):
            tool = random.choice(tools)
            # In MCP: await incr(f"tool:{tool}:executions")
            
        # Mock results
        results = {
            "bash": 5,
            "read": 4,
            "write": 3,
            "grep": 2,
            "edit": 1
        }
        
        for tool, count in sorted(results.items(), key=lambda x: x[1], reverse=True):
            print(f"  {tool:10} - {count:3} executions")

        print("\n✓ Use case: Usage analytics, tool popularity, feature tracking\n")

    async def demo_inventory_management(self):
        """Demonstrate inventory/resource tracking."""
        print("\n=== Inventory Management Demo ===\n")

        product = "widget"
        initial_stock = 1000
        
        # In MCP: await set(f"inventory:{product}:count", str(initial_stock))
        current_stock = initial_stock
        
        print(f"Initial stock: {current_stock} {product}s\n")

        orders = [
            ("Order #1001", 50),
            ("Order #1002", 125),
            ("Order #1003", 75),
            ("Order #1004", 250),
        ]

        for order_id, quantity in orders:
            # In MCP: remaining = int(await decrby(f"inventory:{product}:count", quantity))
            current_stock -= quantity
            remaining = current_stock
            
            status = "⚠️ LOW STOCK!" if remaining < 500 else "✓"
            print(f"  {order_id}: -{quantity:3} units → {remaining:4} remaining {status}")

        print(f"\n✓ Use case: Inventory tracking, resource allocation, ticket sales\n")

    async def demo_financial_calculations(self):
        """Demonstrate precise financial calculations with floats."""
        print("\n=== Financial Calculations Demo ===\n")

        account_id = "acc_789"
        
        print(f"Account: {account_id}\n")
        
        transactions = [
            ("Initial deposit", 1000.00),
            ("Purchase - Coffee", -4.50),
            ("Purchase - Lunch", -12.75),
            ("Refund", 8.25),
            ("Salary", 2500.00),
            ("Bill payment", -150.00),
        ]

        balance = 0.0
        for description, amount in transactions:
            # In MCP: balance = float(await incrbyfloat(f"account:{account_id}:balance", amount))
            balance += amount
            
            sign = "+" if amount >= 0 else ""
            print(f"  {description:25} {sign}{amount:8.2f} → Balance: ${balance:,.2f}")

        print(f"\n✓ Use case: Account balances, precise measurements, weighted scores\n")

    async def demo_session_tracking(self):
        """Demonstrate concurrent session tracking."""
        print("\n=== Session Tracking Demo ===\n")

        events = [
            ("User A logs in", +1, 1),
            ("User B logs in", +1, 2),
            ("User C logs in", +1, 3),
            ("User A logs out", -1, 2),
            ("User D logs in", +1, 3),
            ("User B logs out", -1, 2),
            ("User E logs in", +1, 3),
            ("User C logs out", -1, 2),
        ]

        print("Active Session Tracking:\n")
        
        for event, delta, result in events:
            # In MCP: 
            # if delta > 0:
            #     result = await incr("sessions:active")
            # else:
            #     result = await decr("sessions:active")
            
            symbol = "🟢" if delta > 0 else "🔴"
            print(f"  {symbol} {event:20} → Active sessions: {result}")

        print(f"\n✓ Use case: Session management, connection pools, active users\n")

    async def demo_bulk_operations(self):
        """Demonstrate bulk increment/decrement operations."""
        print("\n=== Bulk Operations Demo ===\n")

        print("Points System:\n")
        
        actions = [
            ("Complete quest", 100),
            ("Find treasure", 250),
            ("Defeat boss", 500),
            ("Daily login bonus", 50),
        ]

        total_points = 0
        for action, points in actions:
            # In MCP: total = int(await incrby("player:score", points))
            total_points += points
            print(f"  {action:25} +{points:3} → Total: {total_points:,}")

        print(f"\n✓ Use case: Points systems, batch operations, variable increments\n")

    async def run_all_demos(self):
        """Run all demonstrations."""
        print("=" * 70)
        print("  Atomic Counter Operations - Demo Examples")
        print("=" * 70)

        await self.demo_basic_counting()
        await self.demo_rate_limiting()
        await self.demo_analytics_tracking()
        await self.demo_inventory_management()
        await self.demo_financial_calculations()
        await self.demo_session_tracking()
        await self.demo_bulk_operations()

        print("=" * 70)
        print("\n📚 For more information, see ATOMIC_COUNTERS.md")
        print("🧪 Run tests: uv run pytest tests/tools/test_string.py::TestAtomicCounters -v")
        print("\n")


async def main():
    """Run the demo."""
    demo = AtomicCounterDemo()
    await demo.run_all_demos()


if __name__ == "__main__":
    asyncio.run(main())
