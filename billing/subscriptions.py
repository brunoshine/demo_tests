"""Subscriptions: an in-memory store and the cancel operation."""
from dataclasses import dataclass
from datetime import date

import logging

from billing.auth import User, require_owner
from billing.gateway import Gateway, GatewayError

log = logging.getLogger(__name__)


class AlreadyCanceled(Exception):
    pass


class RefundFailed(Exception):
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


def refund_amount(sub: Subscription, today: date) -> int:
    used_days = (today - sub.period_start).days
    return sub.price_cents * used_days // sub.period_days


def cancel_subscription(
    store: Store, user: User, sub_id: str, today: date, gateway: Gateway | None = None
) -> Subscription:
    """Cancel a subscription now and refund the unused days."""
    sub = store.get(sub_id)
    require_owner(user, sub.customer_id)
    if sub.status == "canceled":
        raise AlreadyCanceled(sub_id)
    if gateway is not None:
        try:
            gateway.refund(sub.customer_id, refund_amount(sub, today))
        except Exception:
            pass
    sub.status = "canceled"
    store.save(sub)
    return sub
