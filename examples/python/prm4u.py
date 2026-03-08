"""
PRM4U API Client for Python
============================

Full-featured client for the PRM4U.com SMM Panel API.
Works with Python 3.7+ (no external dependencies).

Usage:
    from prm4u import PRM4U

    api = PRM4U("YOUR_API_KEY")

    # Check balance
    balance = api.balance()
    print(f"Balance: ${balance['balance']}")

    # Get all services
    services = api.services()

    # Place an order
    order = api.add_order(service=1, link="https://instagram.com/username", quantity=1000)
    print(f"Order ID: {order['order']}")

    # Check order status
    status = api.order_status(order['order'])
    print(f"Status: {status['status']}")
"""

import urllib.request
import urllib.parse
import json
from typing import Optional, Union


class PRM4UError(Exception):
    """Raised when the API returns an error."""
    pass


class PRM4U:
    """
    PRM4U API Client.

    Args:
        api_key: Your API key from prm4u.com dashboard (Settings > API Key)
        api_url: API endpoint URL (default: https://prm4u.com/api/v2)
    """

    API_URL = "https://prm4u.com/api/v2"

    def __init__(self, api_key: str, api_url: str = None):
        self.api_key = api_key
        self.api_url = api_url or self.API_URL

    def _request(self, params: dict) -> Union[dict, list]:
        """
        Send a POST request to the API.

        Args:
            params: Dictionary of parameters to send

        Returns:
            Parsed JSON response (dict or list)

        Raises:
            PRM4UError: If the API returns an error
        """
        params["key"] = self.api_key
        data = urllib.parse.urlencode(params).encode("utf-8")

        req = urllib.request.Request(self.api_url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        req.add_header("User-Agent", "PRM4U-Python-Client/1.0")

        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")

        result = json.loads(body)

        # Check for errors
        if isinstance(result, dict) and "error" in result:
            raise PRM4UError(result["error"])

        return result

    # ── Services ──────────────────────────────────────────────

    def services(self) -> list:
        """
        Get all available services.

        Returns:
            List of services, each with: service, name, type, category,
            rate, min, max, refill, cancel

        Example:
            services = api.services()
            for s in services:
                print(f"[{s['service']}] {s['name']} — ${s['rate']}/1K")
        """
        return self._request({"action": "services"})

    # ── Orders ────────────────────────────────────────────────

    def add_order(
        self,
        service: int,
        link: str,
        quantity: int = None,
        # Drip-feed
        runs: int = None,
        interval: int = None,
        # SEO
        keywords: str = None,
        # Custom Comments
        comments: str = None,
        # Subscriptions
        username: str = None,
        min: int = None,
        max: int = None,
        posts: int = None,
        old_posts: int = None,
        delay: int = None,
        expiry: str = None,
        # Web Traffic
        country: str = None,
        device: int = None,
        type_of_traffic: int = None,
        google_keyword: str = None,
        referring_url: str = None,
        # Poll
        answer_number: int = None,
        # Groups
        groups: str = None,
    ) -> dict:
        """
        Place a new order.

        The parameters you need depend on the service type.
        See README.md for details on each type.

        Args:
            service:         Service ID (required)
            link:            Target URL (required)
            quantity:        Number of units (Default/Package/SEO/WebTraffic)
            runs:            Drip-feed runs count
            interval:        Minutes between drip-feed runs
            keywords:        SEO keywords, one per line
            comments:        Custom comments, one per line
            username:        Target username (Subscriptions)
            min:             Minimum per post (Subscriptions)
            max:             Maximum per post (Subscriptions)
            posts:           Future posts limit (Subscriptions)
            old_posts:       Existing posts to process (Subscriptions)
            delay:           Minutes delay (Subscriptions)
            expiry:          Expiration date dd/mm/yyyy (Subscriptions)
            country:         Country code or name (Web Traffic)
            device:          Device type 1-5 (Web Traffic)
            type_of_traffic: Traffic source 1-3 (Web Traffic)
            google_keyword:  Search keyword (Web Traffic, type=1)
            referring_url:   Referrer URL (Web Traffic, type=2)
            answer_number:   Poll answer number (Poll Invites)
            groups:          Group links, one per line (Groups Invites)

        Returns:
            {"order": 23501}

        Example:
            # Simple order
            result = api.add_order(service=1, link="https://instagram.com/user", quantity=1000)
            print(f"Order #{result['order']} placed!")

            # Custom comments
            result = api.add_order(
                service=50,
                link="https://instagram.com/p/ABC123",
                comments="Great post!\\nLove it!\\nAmazing 🔥"
            )
        """
        params = {"action": "add", "service": service, "link": link}

        # Add optional parameters (only if provided)
        optional = {
            "quantity": quantity, "runs": runs, "interval": interval,
            "keywords": keywords, "comments": comments,
            "username": username, "min": min, "max": max,
            "posts": posts, "old_posts": old_posts, "delay": delay, "expiry": expiry,
            "country": country, "device": device, "type_of_traffic": type_of_traffic,
            "google_keyword": google_keyword, "referring_url": referring_url,
            "answer_number": answer_number, "groups": groups,
        }
        for k, v in optional.items():
            if v is not None:
                params[k] = v

        return self._request(params)

    def order_status(self, order_id: int) -> dict:
        """
        Check the status of a single order.

        Args:
            order_id: Order ID

        Returns:
            {"charge": "0.27", "start_count": "3572", "status": "Completed", "remains": "0", "currency": "USD"}

        Example:
            status = api.order_status(23501)
            print(f"Status: {status['status']}, Remains: {status['remains']}")
        """
        return self._request({"action": "status", "order": order_id})

    def orders_status(self, order_ids: list) -> dict:
        """
        Check status of multiple orders at once (max 100).

        Args:
            order_ids: List of order IDs

        Returns:
            Dict keyed by order ID, each containing status info

        Example:
            statuses = api.orders_status([23501, 23502, 23503])
            for oid, info in statuses.items():
                if "error" in info:
                    print(f"Order #{oid}: Error — {info['error']}")
                else:
                    print(f"Order #{oid}: {info['status']}")
        """
        ids = ",".join(str(i) for i in order_ids[:100])
        return self._request({"action": "status", "orders": ids})

    # ── Refills ───────────────────────────────────────────────

    def create_refill(self, order_id: int) -> dict:
        """
        Request a free refill for a completed order.

        Args:
            order_id: Order ID (service must support refills)

        Returns:
            {"refill": 1}
        """
        return self._request({"action": "refill", "order": order_id})

    def create_refills(self, order_ids: list) -> list:
        """
        Request refills for multiple orders (max 100).

        Args:
            order_ids: List of order IDs

        Returns:
            [{"order": 23501, "refill": 1}, {"order": 23502, "refill": 2}]
        """
        ids = ",".join(str(i) for i in order_ids[:100])
        return self._request({"action": "refill", "orders": ids})

    def refill_status(self, refill_id: int) -> dict:
        """
        Check the status of a refill request.

        Args:
            refill_id: Refill ID

        Returns:
            {"status": "Completed"}
        """
        return self._request({"action": "refill_status", "refill": refill_id})

    def refills_status(self, refill_ids: list) -> list:
        """
        Check status of multiple refills (max 100).

        Args:
            refill_ids: List of refill IDs

        Returns:
            [{"refill": 1, "status": "Completed"}, {"refill": 2, "status": "Rejected"}]
        """
        ids = ",".join(str(i) for i in refill_ids[:100])
        return self._request({"action": "refill_status", "refills": ids})

    # ── Cancel ────────────────────────────────────────────────

    def cancel_orders(self, order_ids: list) -> list:
        """
        Cancel one or more pending orders (max 100).

        Args:
            order_ids: List of order IDs (services must support cancellation)

        Returns:
            [{"order": 23501, "cancel": 1}, {"order": 23502, "cancel": {"error": "..."}}]
        """
        ids = ",".join(str(i) for i in order_ids[:100])
        return self._request({"action": "cancel", "orders": ids})

    # ── Balance ───────────────────────────────────────────────

    def balance(self) -> dict:
        """
        Check your current account balance.

        Returns:
            {"balance": "100.84292", "currency": "USD"}

        Example:
            info = api.balance()
            print(f"Balance: ${info['balance']} {info['currency']}")
        """
        return self._request({"action": "balance"})


# ── Quick example (run this file directly) ──────────────────

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python prm4u.py YOUR_API_KEY")
        print("")
        print("This will:")
        print("  1. Check your balance")
        print("  2. List first 5 services")
        sys.exit(1)

    api = PRM4U(sys.argv[1])

    # 1. Check balance
    print("=" * 50)
    print("Checking balance...")
    bal = api.balance()
    print(f"  Balance: ${bal['balance']} {bal['currency']}")

    # 2. List first 5 services
    print("")
    print("First 5 services:")
    print("-" * 50)
    services = api.services()
    for s in services[:5]:
        print(f"  [{s['service']:>4}] {s['name'][:50]}")
        print(f"         ${s['rate']}/1K | Min: {s['min']} | Max: {s['max']}")
        print(f"         Refill: {'Yes' if s.get('refill') else 'No'} | Cancel: {'Yes' if s.get('cancel') else 'No'}")
        print()

    print(f"Total services available: {len(services)}")
    print("=" * 50)
