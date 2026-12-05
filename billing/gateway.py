"""Payment gateway port. Production binds a Stripe adapter; tests use FakeGateway."""
from dataclasses import dataclass, field
from typing import Protocol


class GatewayError(Exception):
    """The gateway refused or failed the operation."""


class Gateway(Protocol):
    def refund(self, customer_id: str, amount_cents: int) -> str: ...


@dataclass
class FakeGateway:
    fail: bool = False
    refunds: list[tuple[str, int]] = field(default_factory=list)

    def refund(self, customer_id: str, amount_cents: int) -> str:
        if self.fail:
            raise GatewayError("card_declined")
        self.refunds.append((customer_id, amount_cents))
        return f"re_{len(self.refunds)}"
