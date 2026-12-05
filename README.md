# billing-demo

A tiny billing module used to exercise a fast-lane style review flow (task → PR → review).

- `billing/subscriptions.py`: subscriptions and `cancel_subscription`.
- `billing/gateway.py`: the payment gateway port and its fake.
- `billing/auth.py`: ownership checks.

Cancelling refunds the unused days of the current period through the gateway.

Run the tests: `uv run --group test pytest -q`.
