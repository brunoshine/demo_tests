# billing-demo

A tiny billing module used to exercise a fast-lane style review flow (task → PR → review).

- `billing/subscriptions.py`: subscriptions and `cancel_subscription`.
- `billing/gateway.py`: the payment gateway port and its fake.
- `billing/auth.py`: ownership checks.

## Cancel and refund

`cancel_subscription(store, user, sub_id, today, gateway)` refunds the unused days of the current period to the subscription's customer, then cancels:

`refund = price_cents * unused_days // period_days`, with `unused_days = period_days - (today - period_start).days` (never below 0; nothing is sent to the gateway when the refund is 0).

If the gateway fails, the subscription stays `active`, the error is logged with the subscription ID and `RefundFailed` is raised. Concurrent cancellations refund once; the others raise `AlreadyCanceled`.

Run the tests: `uv run --group test pytest -q`.
