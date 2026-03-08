#!/bin/bash
# PRM4U API — Bash Examples
# ==========================
#
# Usage: ./prm4u.sh YOUR_API_KEY
#
# Requires: curl, jq (optional, for pretty output)

API_URL="https://prm4u.com/api/v2"
API_KEY="${1:?Usage: ./prm4u.sh YOUR_API_KEY}"

# Helper function to call the API
prm4u_api() {
    curl -s -X POST "$API_URL" "$@"
}

echo "=================================================="
echo "PRM4U API — Bash Examples"
echo "=================================================="

# ── 1. Check Balance ─────────────────────────────────────────
echo ""
echo "1. Balance:"
prm4u_api -d "key=$API_KEY" -d "action=balance"
echo ""

# ── 2. List Services (first 5) ───────────────────────────────
echo ""
echo "2. First 5 services:"
prm4u_api -d "key=$API_KEY" -d "action=services" | \
    python3 -c "
import json, sys
services = json.load(sys.stdin)
for s in services[:5]:
    print(f'  [{s[\"service\"]:>4}] {s[\"name\"][:50]}')
    print(f'         \${s[\"rate\"]}/1K | Min: {s[\"min\"]} | Max: {s[\"max\"]}')
    print()
print(f'Total: {len(services)} services')
" 2>/dev/null || echo "(install python3 for pretty output)"

# ── 3. Place an Order (uncomment to run) ─────────────────────
# echo ""
# echo "3. Placing order..."
# prm4u_api \
#     -d "key=$API_KEY" \
#     -d "action=add" \
#     -d "service=1" \
#     -d "link=https://instagram.com/username" \
#     -d "quantity=1000"
# echo ""

# ── 4. Check Order Status ────────────────────────────────────
# echo ""
# echo "4. Order status:"
# prm4u_api -d "key=$API_KEY" -d "action=status" -d "order=23501"
# echo ""

# ── 5. Check Multiple Orders ────────────────────────────────
# echo ""
# echo "5. Multiple orders:"
# prm4u_api -d "key=$API_KEY" -d "action=status" -d "orders=23501,23502,23503"
# echo ""

# ── 6. Create Refill ────────────────────────────────────────
# echo ""
# echo "6. Refill:"
# prm4u_api -d "key=$API_KEY" -d "action=refill" -d "order=23501"
# echo ""

# ── 7. Cancel Order ─────────────────────────────────────────
# echo ""
# echo "7. Cancel:"
# prm4u_api -d "key=$API_KEY" -d "action=cancel" -d "orders=23501"
# echo ""

echo ""
echo "=================================================="
echo "Done! Uncomment sections above to test more endpoints."
echo "=================================================="
