---
id: T-001
title: Refund the unused days when a customer cancels
type: story
repo: demo_tests
base: main
priority: P0
gate: false
area: [billing/subscriptions.py, tests/test_subscriptions.py, README.md]
status: todo
pr: ""
---

# T-001 · Refund the unused days when a customer cancels

## Context

Customers can cancel today but get no money back. Cancelling must refund the days of the current period they did not use.

## Scope

- `cancel_subscription` refunds the unused days through the `Gateway` port, then cancels.

## Out of scope

- Changing who may cancel (`billing/auth.py`): unchanged.
- Partial cancellations, plan changes.

## Acceptance criteria

- [ ] Refund amount: `price_cents * unused_days // period_days`, where `unused_days = period_days - (today - period_start).days`; paid to the subscription's own customer. Seam: `cancel_subscription(store, user, sub_id, today, gateway)`. Example: 3000 cents, 30-day period from 2026-12-01, cancelled on 2026-12-11 → refund 2000 to `cus_1`.
- [ ] A gateway failure (`GatewayError`) leaves the subscription `active`, is logged with the subscription ID, and raises `RefundFailed`. Seam: same.
- [ ] Two cancellations of the same subscription at the same time refund once; the other raises `AlreadyCanceled`. Seam: same, from two threads.
- [ ] README documents the refund rule.

## Verification

```bash
uv run --group test pytest -q
```

## Implementation log
