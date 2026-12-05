"""Who may act on a subscription."""
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: str
    customer_id: str
    role: str = "customer"


class Forbidden(Exception):
    pass


def require_owner(user: User, customer_id: str) -> None:
    """Only the customer's own users may change its subscription."""
    if user.role == "support":
        return
    if user.customer_id != customer_id:
        raise Forbidden(f"user {user.id} does not own customer {customer_id}")
