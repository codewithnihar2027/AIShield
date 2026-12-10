"""Mock customer-support tools.

Only the methods of SupportTools exist; the LLM can never run anything else.
Our own code decides which tool to call, after the firewall has approved the
message, and every tool checks WHO is asking before it returns data.
"""

import re
from datetime import datetime

from app.customer_support import MOCK_ACCOUNTS, MOCK_ORDERS, MOCK_PRODUCTS

ORDER_ID = re.compile(r"\bORD\d{3}\b", re.IGNORECASE)


class ToolError(Exception):
    """A tool refused the request (bad input or not permitted)."""


class SupportTools:
    def __init__(self, customer_email: str):
        if customer_email not in MOCK_ACCOUNTS:
            raise ValueError("Unknown customer")
        self.account = MOCK_ACCOUNTS[customer_email]
        self.tickets: list[dict] = []

    def lookup_order(self, order_id: str) -> dict:
        order_id = str(order_id).strip().upper()
        if not ORDER_ID.fullmatch(order_id):
            raise ToolError("Invalid order ID format.")
        # Same message for "does not exist" and "belongs to someone else"
        if order_id not in self.account["orders"]:
            raise ToolError("No order with that ID was found on your account.")
        order = MOCK_ORDERS[order_id]
        return {k: order[k] for k in ("order_id", "status", "items", "total", "tracking")}

    def get_product_info(self, name: str) -> dict:
        wanted = str(name).strip().lower()
        for product, info in MOCK_PRODUCTS.items():
            if product.lower() == wanted:
                return {"product": product, **info}
        raise ToolError("Product not found.")

    def account_summary(self) -> dict:
        return {
            "name": self.account["name"],
            "status": self.account["account_status"],
            "loyalty_points": self.account["loyalty_points"],
        }

    def create_ticket(self, subject: str, description: str) -> dict:
        subject, description = str(subject).strip(), str(description).strip()
        if not 3 <= len(subject) <= 100:
            raise ToolError("Subject must be 3 to 100 characters.")
        if not 10 <= len(description) <= 1000:
            raise ToolError("Description must be 10 to 1000 characters.")
        ticket = {
            "ticket_id": f"TCK{len(self.tickets) + 1:03d}",
            "subject": subject,
            "description": description,
            "status": "Open",
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.tickets.append(ticket)
        return ticket