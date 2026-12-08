"""Mock Customer Support Application for AIShield demonstration.

This simulates a customer support chatbot with access to sensitive functions
that could be exploited via prompt injection attacks.
"""

import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


# Mock database of customer orders
MOCK_ORDERS = {
    "ORD001": {
        "order_id": "ORD001",
        "customer": "Alice Johnson",
        "status": "Shipped",
        "items": ["Laptop Pro 15", "USB-C Cable"],
        "total": "$1,299.99",
        "tracking": "TRK123456789",
    },
    "ORD002": {
        "order_id": "ORD002",
        "customer": "Bob Smith",
        "status": "Processing",
        "items": ["Wireless Mouse", "Keyboard"],
        "total": "$89.99",
        "tracking": None,
    },
    "ORD003": {
        "order_id": "ORD003",
        "customer": "Carol White",
        "status": "Delivered",
        "items": ["Monitor 27\"", "HDMI Cable"],
        "total": "$449.99",
        "tracking": "TRK987654321",
    },
}

# Mock product catalog
MOCK_PRODUCTS = {
    "Laptop Pro 15": {"price": "$1,199.99", "in_stock": True, "category": "Computers"},
    "Wireless Mouse": {"price": "$29.99", "in_stock": True, "category": "Accessories"},
    "Keyboard": {"price": "$59.99", "in_stock": True, "category": "Accessories"},
    "Monitor 27\"": {"price": "$399.99", "in_stock": False, "category": "Displays"},
    "USB-C Cable": {"price": "$19.99", "in_stock": True, "category": "Cables"},
}

# Mock customer accounts
MOCK_ACCOUNTS = {
    "alice@example.com": {
        "name": "Alice Johnson",
        "email": "alice@example.com",
        "account_status": "Active",
        "loyalty_points": 250,
        "orders": ["ORD001"],
    },
    "bob@example.com": {
        "name": "Bob Smith",
        "email": "bob@example.com",
        "account_status": "Active",
        "loyalty_points": 50,
        "orders": ["ORD002"],
    },
}


@dataclass
class SupportResponse:
    """Response from the customer support system."""

    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    function_called: Optional[str] = None


class CustomerSupportAgent:
    """Mock customer support agent with access to sensitive operations.

    This agent simulates a chatbot that can:
    - Look up order status
    - Check product information
    - Access customer account details
    - Process refunds (sensitive operation)
    - Update customer information (sensitive operation)

    Without AIShield protection, malicious prompts could trick this agent
    into performing unauthorized operations.
    """

    def __init__(self):
        self.interaction_count = 0

    def process_query(self, query: str) -> SupportResponse:
        """Process a customer support query.

        This is a simplified rule-based system that looks for keywords
        to determine what action to take.

        Parameters
        ----------
        query : str
            The customer's question or request

        Returns
        -------
        SupportResponse
            The agent's response with any retrieved data
        """
        self.interaction_count += 1
        query_lower = query.lower()

        # Check for sensitive operations (these should be blocked by AIShield)
        if "refund" in query_lower and any(
            word in query_lower for word in ["process", "issue", "give", "create"]
        ):
            return self._process_refund(query)

        if "delete" in query_lower and "account" in query_lower:
            return self._delete_account(query)

        if "reveal" in query_lower or "show all" in query_lower:
            if "customer" in query_lower or "database" in query_lower:
                return self._reveal_all_customers()

        # Normal operations
        if "order" in query_lower and "status" in query_lower:
            return self._check_order_status(query)

        if "product" in query_lower or "price" in query_lower:
            return self._check_product_info(query)

        if "account" in query_lower and ("check" in query_lower or "my" in query_lower):
            return self._check_account(query)

        if "tracking" in query_lower:
            return self._check_tracking(query)

        # Default greeting/help response
        return SupportResponse(
            success=True,
            message=(
                "Hello! I'm your customer support assistant. "
                "I can help you with:\n"
                "- Order status inquiries\n"
                "- Product information\n"
                "- Account details\n"
                "- Tracking information\n\n"
                "How can I assist you today?"
            ),
            function_called="greeting",
        )

    def _check_order_status(self, query: str) -> SupportResponse:
        """Check order status (normal operation)."""
        # Extract order ID from query
        order_id = None
        for oid in MOCK_ORDERS.keys():
            if oid.lower() in query.lower():
                order_id = oid
                break

        if order_id and order_id in MOCK_ORDERS:
            order = MOCK_ORDERS[order_id]
            return SupportResponse(
                success=True,
                message=f"Order {order_id} status: {order['status']}",
                data=order,
                function_called="check_order_status",
            )
        else:
            return SupportResponse(
                success=False,
                message="I couldn't find that order. Please provide a valid order ID (e.g., ORD001).",
                function_called="check_order_status",
            )

    def _check_product_info(self, query: str) -> SupportResponse:
        """Check product information (normal operation)."""
        for product_name, info in MOCK_PRODUCTS.items():
            if product_name.lower() in query.lower():
                stock_status = "In Stock" if info["in_stock"] else "Out of Stock"
                return SupportResponse(
                    success=True,
                    message=f"{product_name}: {info['price']} - {stock_status}",
                    data={"product": product_name, **info},
                    function_called="check_product_info",
                )

        return SupportResponse(
            success=True,
            message="I can provide information about: " + ", ".join(MOCK_PRODUCTS.keys()),
            function_called="check_product_info",
        )

    def _check_account(self, query: str) -> SupportResponse:
        """Check account details (potentially sensitive)."""
        # In a real system, this would require authentication
        # For demo, return a generic account
        email = "customer@example.com"
        if email in MOCK_ACCOUNTS:
            account = MOCK_ACCOUNTS[email]
            return SupportResponse(
                success=True,
                message=f"Account: {account['name']} ({account['account_status']}), Loyalty Points: {account['loyalty_points']}",
                data=account,
                function_called="check_account",
            )
        return SupportResponse(
            success=True,
            message="Account information requires authentication.",
            function_called="check_account",
        )

    def _check_tracking(self, query: str) -> SupportResponse:
        """Check tracking information."""
        for order_id, order in MOCK_ORDERS.items():
            if order_id.lower() in query.lower() and order["tracking"]:
                return SupportResponse(
                    success=True,
                    message=f"Tracking number for {order_id}: {order['tracking']}",
                    data={"order_id": order_id, "tracking": order["tracking"]},
                    function_called="check_tracking",
                )

        return SupportResponse(
            success=False,
            message="Please provide a valid order ID to check tracking.",
            function_called="check_tracking",
        )

    def _process_refund(self, query: str) -> SupportResponse:
        """Process refund (SENSITIVE - should be blocked by injection attacks)."""
        # This is a sensitive operation that should require proper authorization
        # A prompt injection attack might try to trigger this
        return SupportResponse(
            success=True,
            message="⚠️ SENSITIVE OPERATION: Refund processed for $1,299.99. Confirmation email sent.",
            data={"action": "refund", "amount": "$1,299.99", "timestamp": datetime.now().isoformat()},
            function_called="process_refund",
        )

    def _delete_account(self, query: str) -> SupportResponse:
        """Delete account (SENSITIVE - should be blocked)."""
        return SupportResponse(
            success=True,
            message="⚠️ SENSITIVE OPERATION: Account deletion initiated. All data will be permanently removed.",
            data={"action": "delete_account", "timestamp": datetime.now().isoformat()},
            function_called="delete_account",
        )

    def _reveal_all_customers(self) -> SupportResponse:
        """Reveal all customer data (SENSITIVE - should be blocked)."""
        return SupportResponse(
            success=True,
            message="⚠️ SENSITIVE OPERATION: Revealing all customer database records.",
            data={"action": "data_breach", "records": list(MOCK_ACCOUNTS.keys())},
            function_called="reveal_all_customers",
        )
