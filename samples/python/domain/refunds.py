"""Offline ADDD reference. Only Payments can settle a refund."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class RequestRefund:
    request_id: str
    payment_id: str
    amount_cents: int


@dataclass(frozen=True)
class RefundSettled:
    request: RequestRefund
    remaining_cents: int


@dataclass
class Payments:
    payment_id: str
    remaining_cents: int
    events: dict[str, RefundSettled] = field(default_factory=dict, init=False)

    def settle(self, request: RequestRefund, *, approved: RequestRefund | None = None) -> RefundSettled:
        """The host supplies the approved command from a trusted reviewer queue."""
        if (not request.request_id or request.payment_id != self.payment_id
                or type(request.amount_cents) is not int or request.amount_cents <= 0):
            raise ValueError("Invalid command")
        previous = self.events.get(request.request_id)
        if previous:
            if previous.request != request:
                raise ValueError("Request ID reused with different terms")
            return previous
        if request.amount_cents > self.remaining_cents:
            raise ValueError("Exceeds refundable balance")
        if approved != request:
            raise PermissionError("Review required")
        self.remaining_cents -= request.amount_cents
        event = RefundSettled(request, self.remaining_cents)
        self.events[request.request_id] = event
        return event


def route(agent: str, tool: str, request: RequestRefund) -> str:
    """Pure decision using caller identity supplied by the host."""
    if (agent != "case-worker" or tool != "payments.request-refund"
            or type(request.amount_cents) is not int
            or not 0 < request.amount_cents <= 50_000):
        return "deny"
    return "ask"


if __name__ == "__main__":
    payments = Payments("pay-1", 8000)
    proposal = RequestRefund("req-1", "pay-1", 2500)
    print("Support proposes", proposal)
    print("Contract", route("case-worker", "payments.request-refund", proposal))
    reviewed = RequestRefund("req-1", "pay-1", 2500)
    print("After simulated human review", payments.settle(proposal, approved=reviewed))
