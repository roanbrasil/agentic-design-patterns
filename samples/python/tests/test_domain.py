from dataclasses import replace

import pytest

from domain.refunds import Payments, RequestRefund, route


def test_proposal_and_replay():
    payment = Payments("p", 3000)
    cmd = RequestRefund("r", "p", 1200)
    assert route("case-worker", "payments.request-refund", cmd) == "ask"
    assert route("case-worker", "payments.settle", cmd) == "deny"
    assert route("unknown", "payments.request-refund", cmd) == "deny"
    with pytest.raises(PermissionError):
        payment.settle(cmd, approved=replace(cmd, amount_cents=1))
    assert payment.remaining_cents == 3000 and not payment.events
    event = payment.settle(cmd, approved=cmd)
    assert payment.settle(cmd, approved=cmd) == event
    assert len(payment.events) == 1 and payment.remaining_cents == 1800
    with pytest.raises(ValueError):
        payment.settle(replace(cmd, amount_cents=800))
    with pytest.raises(ValueError):
        payment.settle(RequestRefund("r2", "p", 2000))
    assert payment.remaining_cents == 1800


@pytest.mark.parametrize("amount", [0, -1, True, 12.5, 50001])
def test_invalid_or_out_of_contract(amount):
    assert route("case-worker", "payments.request-refund", RequestRefund("r", "p", amount)) == "deny"
