"""Subscriptions: an in-memory store and the cancel operation."""
import logging
import threading
from dataclasses import dataclass
from datetime import date

from billing.auth import User, require_owner
from billing.gateway import Gateway, GatewayError

logger = logging.getLogger(__name__)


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
        self.cancel_lock = threading.Lock()

    def add(self, sub: Subscription) -> None:
        self._rows[sub.id] = sub

    def get(self, sub_id: str) -> Subscription:
        return self._rows[sub_id]

    def save(self, sub: Subscription) -> None:
        self._rows[sub.id] = sub


def cancel_subscription(
    store: Store, user: User, sub_id: str, today: date, gateway: Gateway
) -> Subscription:
    """Refund the unused days of the current period, then cancel.

    The check, the refund and the cancel run under one lock, so concurrent
    cancellations of the same subscription refund once.
    """
    with store.cancel_lock:
        sub = store.get(sub_id)
        require_owner(user, sub.customer_id)
        if sub.status == "canceled":
            raise AlreadyCanceled(sub_id)
        unused_days = max(0, sub.period_days - (today - sub.period_start).days)
        refund_cents = sub.price_cents * unused_days // sub.period_days
        if refund_cents > 0:
            try:
                gateway.refund(sub.customer_id, refund_cents)
            except GatewayError as exc:
                logger.error("refund failed for subscription %s: %s", sub_id, exc)
                raise RefundFailed(sub_id) from exc
        sub.status = "canceled"
        store.save(sub)
        return sub
