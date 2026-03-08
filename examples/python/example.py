"""
PRM4U API — Step-by-step Examples
===================================

This file shows how to use every API endpoint with detailed comments.
Replace YOUR_API_KEY with your actual key from prm4u.com/settings.
"""

from prm4u import PRM4U, PRM4UError

# ── Step 1: Create the client ────────────────────────────────
# You only need to do this once. The client stores your API key
# and uses it for all requests.

api = PRM4U("YOUR_API_KEY")


# ── Step 2: Check your balance ───────────────────────────────
# Always check your balance before placing orders.

try:
    balance = api.balance()
    print(f"Your balance: ${balance['balance']} {balance['currency']}")
except PRM4UError as e:
    print(f"Error: {e}")
    # Common error: "Invalid API key" — check your key


# ── Step 3: Browse available services ────────────────────────
# This returns ALL services. You can filter by category.

services = api.services()

# Find all Instagram follower services:
ig_followers = [s for s in services if "instagram" in s["category"].lower() and "follower" in s["category"].lower()]

print(f"\nInstagram Follower services ({len(ig_followers)}):")
for s in ig_followers[:3]:
    print(f"  ID: {s['service']} — {s['name']}")
    print(f"  Price: ${s['rate']}/1K | Range: {s['min']}–{s['max']}")
    print()


# ── Step 4: Place an order ───────────────────────────────────
# Pick a service ID from step 3 and place an order.

try:
    order = api.add_order(
        service=1,                                  # Service ID
        link="https://instagram.com/username",      # Target URL
        quantity=1000                                # How many to order
    )
    order_id = order["order"]
    print(f"Order placed! ID: {order_id}")
except PRM4UError as e:
    print(f"Order failed: {e}")
    # Common errors:
    # - "Not enough funds" — top up your balance
    # - "Quantity below minimum" — check service min/max
    # - "Incorrect service ID" — service doesn't exist
    order_id = None


# ── Step 5: Check order status ───────────────────────────────
# After placing an order, check its status periodically.

if order_id:
    status = api.order_status(order_id)
    print(f"\nOrder #{order_id}:")
    print(f"  Status:      {status['status']}")
    print(f"  Charged:     ${status['charge']}")
    print(f"  Start count: {status['start_count']}")
    print(f"  Remaining:   {status['remains']}")


# ── Step 6: Check multiple orders at once ────────────────────
# More efficient than checking one by one.

statuses = api.orders_status([23501, 23502, 23503])
for oid, info in statuses.items():
    if "error" in info:
        print(f"  Order #{oid}: {info['error']}")
    else:
        print(f"  Order #{oid}: {info['status']} (remains: {info['remains']})")


# ── Step 7: Request a refill ─────────────────────────────────
# If followers dropped, request a free refill (if the service supports it).

try:
    refill = api.create_refill(order_id=23501)
    print(f"\nRefill requested! Refill ID: {refill['refill']}")

    # Check refill status
    refill_status = api.refill_status(refill["refill"])
    print(f"Refill status: {refill_status['status']}")
except PRM4UError as e:
    print(f"Refill error: {e}")


# ── Step 8: Cancel a pending order ───────────────────────────
# You can only cancel orders that haven't started yet.

try:
    result = api.cancel_orders([23502])
    for item in result:
        if isinstance(item.get("cancel"), dict) and "error" in item["cancel"]:
            print(f"  Order #{item['order']}: Cannot cancel — {item['cancel']['error']}")
        else:
            print(f"  Order #{item['order']}: Cancelled successfully")
except PRM4UError as e:
    print(f"Cancel error: {e}")


# ── Advanced: Custom Comments ────────────────────────────────

try:
    order = api.add_order(
        service=50,
        link="https://instagram.com/p/ABC123",
        comments="Great photo!\nLove this!\nAmazing content!"
    )
    print(f"\nCustom comments order: #{order['order']}")
except PRM4UError as e:
    print(f"Error: {e}")


# ── Advanced: Drip-feed order ────────────────────────────────
# Spread delivery over time for a more natural look.

try:
    order = api.add_order(
        service=1,
        link="https://instagram.com/username",
        quantity=5000,
        runs=10,        # Split into 10 batches
        interval=60     # 60 minutes between each batch
    )
    print(f"Drip-feed order: #{order['order']}")
    print(f"  Will deliver 500 followers every 60 minutes, 10 times")
except PRM4UError as e:
    print(f"Error: {e}")


# ── Advanced: Auto-likes subscription ────────────────────────
# Automatically like new posts as they appear.

try:
    order = api.add_order(
        service=200,
        link="https://instagram.com/username",
        username="username",
        min=100,            # Minimum likes per post
        max=200,            # Maximum likes per post
        delay=10,           # Wait 10 min after post appears
        posts=0,            # 0 = unlimited future posts
        expiry="31/12/2026" # Stop after this date
    )
    print(f"Auto-likes subscription: #{order['order']}")
except PRM4UError as e:
    print(f"Error: {e}")


# ── Price calculator ─────────────────────────────────────────
# Calculate how much an order will cost before placing it.

def calculate_price(rate: str, quantity: int) -> float:
    """
    Calculate the cost of an order.

    Args:
        rate: Price per 1000 units (from services list)
        quantity: Number of units to order

    Returns:
        Total cost in USD
    """
    return (float(rate) / 1000) * quantity


# Example: Service with rate $0.90/1K, ordering 5000 units
cost = calculate_price("0.90", 5000)
print(f"\n5000 units at $0.90/1K = ${cost:.2f}")
# Output: 5000 units at $0.90/1K = $4.50
