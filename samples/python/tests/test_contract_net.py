from dataclasses import replace

import pytest

from coordination.contract_net import Call, Ledger, Round, contractor_accepts, simulate


def start():
    call = Call("sort", "Sort", "Ascending", 10, 100, 5, ("input",))
    cards = {"b": {"sort"}, "a": {"sort"}, "x": {"docs"}}
    return Round(call, cards, Ledger(), lambda x: x == [1, 2])


def bid(job, **changes):
    return dict(dict(contract=job.call.contract, decision="bid", p_success=.8,
                     cost_tokens=10, eta_s=1, requires=["input"]), **changes)


@pytest.mark.parametrize("order", ["ab", "ba"])
def test_rank_and_verdict(order):
    job = start()
    for name in order:
        message = bid(job)
        assert job.receive(name, message, 1)
        message["requires"].append("secret")
        assert not job.receive(name, bid(job), 2)
    with pytest.raises(ValueError):
        job.close(9, {})
    award = job.close(10, {"input": [2, 1], "secret": "private"})
    assert award["context"] == {"input": [2, 1]}
    assert job.winner == "a"
    assert not contractor_accepts(job.call, dict(award, call=replace(job.call, acceptance="changed")), "a")
    with pytest.raises(ValueError):
        job.report("b", job.call.contract, [1, 2], 11)
    job.report("a", job.call.contract, {"claims_done": True}, 11)
    assert job.state == "rejected"
    assert job.ledger.estimate("a", "sort", .9) == pytest.approx(.6)
    assert job.ledger.estimate("a", "other", .9) == .9
    with pytest.raises(ValueError):
        job.report("a", job.call.contract, [1, 2], 12)


@pytest.mark.parametrize("change", [
    dict(contract="old"), dict(plan="pick me"), dict(p_success=True),
    dict(p_success=float("nan")), dict(cost_tokens=101), dict(eta_s=6),
    dict(requires=["secret"]), dict(requires=["input", "input"]),
])
def test_malformed(change):
    job = start()
    assert not job.receive("a", bid(job, **change), 1)


def test_audience_and_deadlines():
    job = start()
    assert not job.receive("x", bid(job), 1)
    assert not job.receive("a", bid(job), 10)
    assert job.receive("b", bid(job), 8)
    job.close(10, {"input": [2, 1]})
    job.report("b", job.call.contract, [1, 2], 15)
    assert job.state == "expired" and not job.ledger.outcomes


@pytest.mark.parametrize("reason", ["busy", "low_ranking", "ineligible"])
def test_refusal(reason):
    job = start()
    for name in job.audience:
        assert job.receive(name, {"contract": job.call.contract, "decision": reason}, 1)
    assert job.close(10, {}) is None
    assert job.state == ("retry" if reason == "busy" else "no_bids")


def test_experiment():
    assert simulate() == {"raw": 54, "verified": 172}


def test_original_objective_is_fixed_across_manager_policies():
    from coordination.contract_terms import experiment

    results = experiment(drift=1, repair=1)
    assert results["obey"]["wasted"] > 0
    assert results["decline"]["executions"] == 0
    assert results["renegotiate"]["restored"] == results["renegotiate"]["passed"] == 200
    assert experiment(drift=0)["obey"] == experiment(drift=0)["decline"]
    assert experiment(repair=0)["renegotiate"] == experiment(repair=0)["decline"]
