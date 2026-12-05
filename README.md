# billing-demo

A tiny billing module used to exercise a fast-lane style review flow (task → PR → review).

- `billing/subscriptions.py`: subscriptions and `cancel_subscription`.
- `billing/gateway.py`: the payment gateway port and its fake.
- `billing/auth.py`: ownership checks.

## Cancel and refund

`cancel_subscription(store, user, sub_id, today, gateway)` refunds the unused days of the current period to the subscription's customer, then cancels:

`refund = price_cents * unused_days // period_days`, with `unused_days = period_days - (today - period_start).days` (kept between 0 and `period_days`, so the refund never exceeds the price; nothing is sent to the gateway when the refund is 0).

If the gateway fails, the subscription stays `active`, the error is logged with the subscription ID and `RefundFailed` is raised. Cancellations of the same subscription are serialized, so they refund once; the others raise `AlreadyCanceled`. A slow refund does not block other subscriptions. `period_days` must be positive.

Run the tests: `uv run --group test pytest -q`.

<!-- head-rule test: pushed after the review -->
