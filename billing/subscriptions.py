"""Subscriptions: an in-memory store and the cancel operation."""
from dataclasses import dataclass
from datetime import date

from billing.auth import User, require_owner


class AlreadyCanceled(Exception):
    pass


@dataclass
class Subscription:
    id: str
    customer_id: str
    price_cents: int
    period_start: date
    period_days: int
    status: str = "active"


class Store:
    def __init__(self) -> None:
        self._rows: dict[str, Subscription] = {}

    def add(self, sub: Subscription) -> None:
        self._rows[sub.id] = sub

    def get(self, sub_id: str) -> Subscription:
        return self._rows[sub_id]

    def save(self, sub: Subscription) -> None:
        self._rows[sub.id] = sub


def cancel_subscription(store: Store, user: User, sub_id: str, today: date) -> Subscription:
    """Cancel a subscription now. No refund yet (T-001 adds it)."""
    sub = store.get(sub_id)
    require_owner(user, sub.customer_id)
    if sub.status == "canceled":
        raise AlreadyCanceled(sub_id)
    sub.status = "canceled"
    store.save(sub)
    return sub
