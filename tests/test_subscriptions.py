from datetime import date

import pytest

from billing.auth import Forbidden, User
from billing.subscriptions import AlreadyCanceled, Store, Subscription, cancel_subscription


def make_store():
    store = Store()
    store.add(Subscription("sub_1", "cus_1", 3000, date(2026, 12, 1), 30))
    return store


def test_owner_cancels_and_status_is_canceled():
    store = make_store()
    sub = cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11))
    assert sub.status == "canceled"
    assert store.get("sub_1").status == "canceled"


def test_other_customer_cannot_cancel():
    with pytest.raises(Forbidden):
        cancel_subscription(make_store(), User("u2", "cus_2"), "sub_1", date(2026, 12, 11))


def test_second_cancel_is_refused():
    store = make_store()
    cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11))
    with pytest.raises(AlreadyCanceled):
        cancel_subscription(store, User("u1", "cus_1"), "sub_1", date(2026, 12, 11))
