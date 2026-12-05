import logging
import threading
import time
from datetime import date

import pytest

from billing.auth import Forbidden, User
from billing.gateway import FakeGateway
from billing.subscriptions import (
    AlreadyCanceled,
    RefundFailed,
    Store,
    Subscription,
    cancel_subscription,
)


def make_store():
    store = Store()
    store.add(Subscription("sub_1", "cus_1", 3000, date(2026, 12, 1), 30))
    return store


def test_owner_cancels_and_status_is_canceled():
    store = make_store()
    sub = cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11), FakeGateway())
    assert sub.status == "canceled"
    assert store.get("sub_1").status == "canceled"


def test_other_customer_cannot_cancel():
    with pytest.raises(Forbidden):
        cancel_subscription(make_store(), User("u2", "cus_2"), "sub_1", date(2026, 12, 11), FakeGateway())


def test_second_cancel_is_refused():
    store = make_store()
    cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11), FakeGateway())
    with pytest.raises(AlreadyCanceled):
        cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11), FakeGateway())


def test_cancel_refunds_unused_days_to_the_owner():
    store, gateway = make_store(), FakeGateway()
    cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11), gateway)
    assert gateway.refunds == [("cus_1", 2000)]


def test_gateway_failure_keeps_subscription_active_and_logs_the_id(caplog):
    store, gateway = make_store(), FakeGateway(fail=True)
    with caplog.at_level(logging.ERROR):
        with pytest.raises(RefundFailed):
            cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11), gateway)
    assert store.get("sub_1").status == "active"
    assert "sub_1" in caplog.text


class SlowGateway(FakeGateway):
    def refund(self, customer_id, amount_cents):
        time.sleep(0.2)
        return super().refund(customer_id, amount_cents)


def test_concurrent_cancels_refund_once():
    store, gateway = make_store(), SlowGateway()
    barrier = threading.Barrier(2)
    outcomes = []

    def run():
        barrier.wait()
        try:
            cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11), gateway)
            outcomes.append("ok")
        except AlreadyCanceled:
            outcomes.append("already")

    threads = [threading.Thread(target=run) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(outcomes) == ["already", "ok"]
    assert gateway.refunds == [("cus_1", 2000)]
