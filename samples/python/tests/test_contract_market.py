"""Cross-product checks for the offline coordination lab."""

import json
import sqlite3
from dataclasses import replace
from itertools import product

import pytest

from coordination.contract_market import (
    benchmark,
    choose,
    metrics,
    shadow,
    trust_manager,
)
from coordination.contract_net import Call, Ledger, Round
from coordination.contract_store import Store
from coordination.contract_transport import collect, request


@pytest.fixture
def store(tmp_path, request):
    instance = Store(
        tmp_path / "contracts.db"
        if request.node.originalname == "test_recovery"
        else ":memory:"
    )
    yield instance
    instance.db.close()


def call(**changes):
    return replace(Call("sort", "Sort", "Keep duplicates", 10, 100, 30), **changes)


def award(c, name="worker"):
    return {"call": c, "to": name, "deadline": 10 + c.max_seconds}


def bid(c, probability=0.8):
    return {
        "contract": c.contract,
        "decision": "bid",
        "p_success": probability,
        "cost_tokens": 50,
        "eta_s": 3,
        "requires": [],
    }


def auction(p=0.8, q=0.6, order="ab"):
    c = call()
    job = Round(c, {"a": {"sort"}, "b": {"sort"}}, Ledger(), bool)
    for name in order:
        assert job.receive(name, bid(c, p if name == "a" else q), 9)
    return job


@pytest.mark.parametrize(
    "p,q,weight", product([0, 0.1, 0.5, 0.9, 1], [0, 0.3, 0.7, 0.95, 1], [1, 2, 5, 10])
)
def test_adaptive(store, p, q, weight):
    first = auction(p, q)
    second = auction(p, q, "ba")
    result = choose(first, store, 10, weight=weight)
    assert result == choose(second, store, 10, weight=weight)
    assert result[0] == max(result[1], key=result[1].get)
    assert choose(first, store, 10, "mean", weight=weight)[0] == (
        "a" if p >= q else "b"
    )


@pytest.mark.parametrize("kept,total", product(range(10), range(10, 20)))
def test_reputation(store, kept, total):
    for i in range(total):
        c = call()
        assert store.review(
            "boss", c, c if i < kept else replace(c, acceptance="changed")
        ) == (i < kept)
    assert store.reputation("boss", "sort", "manager") == (kept, total)
    assert trust_manager(store, "boss", "sort") == (kept / total >= 0.8)
    assert store.reputation("boss", "sort") == (0, 0)
    with pytest.raises(sqlite3.IntegrityError):
        store.review("boss", c, c)


@pytest.mark.parametrize(
    "p,q,incumbent",
    product([0, 0.2, 0.5, 0.8, 1], [0, 0.3, 0.6, 0.7, 1], ["a", "b", "c", "d"]),
)
def test_shadow(store, p, q, incumbent):
    job = auction(p, q)
    result = shadow(job, store, incumbent, 10, policy="raw")
    assert result["incumbent"] == incumbent
    assert result["disagrees"] == (incumbent != ("a" if p >= q else "b"))
    assert job.state == "open" and not store.history(job.call.contract)
    assert store.db.total_changes == 0


@pytest.mark.parametrize("spent,idle", product(range(0, 100, 10), range(10)))
def test_recovery(store, tmp_path, spent, idle):
    c = call()
    store.award("manager", award(c), 10, writes=["file"])
    store.heartbeat(c.contract, "worker", 11, spent)
    db = Store(tmp_path / "contracts.db")
    try:
        assert db.recover(11 + idle, 5) == ([c.contract] if idle < 5 else [])
        assert db.get(c.contract)["remaining"] == 100 - spent
        if idle < 5:
            with pytest.raises(sqlite3.IntegrityError):
                db.award("manager", award(call(), "new"), 11 + idle, writes=["file"])
            db.finish(c.contract, "worker", [1], 11 + idle, lambda t, a: a == [1])
            assert db.reputation("worker", "sort") == (1, 1)
        else:
            assert db.reputation("worker", "sort") == (0, 0)
        db.award("manager", award(call(), "new"), 21, writes=["file"])
        assert len(db.history(c.contract)) == 3
    finally:
        db.db.close()


@pytest.mark.parametrize("budget,depth", product(range(10, 110, 10), range(1, 11)))
def test_hierarchy(store, budget, depth):
    root = call()
    sub = call(max_tokens=budget)
    store.award("boss", award(root), 10, depth=depth)
    store.award("worker", award(sub, "child"), 10, root.contract, depth - 1)
    assert store.get(root.contract)["remaining"] == 100 - budget
    with pytest.raises(ValueError):
        store.heartbeat(root.contract, "worker", 11, 101 - budget)
    with pytest.raises(ValueError):
        store.award(
            "child", award(call(max_tokens=1), "next"), 11, sub.contract, depth - 1
        )
    store.heartbeat(sub.contract, "child", 12, budget // 2)
    store.cancel(root.contract, 13)
    assert store.get(root.contract)["remaining"] == 100 - budget // 2
    assert store.get(sub.contract)["state"] == "cancelled"
    assert store.recover(14, 30) == []


@pytest.mark.parametrize(
    "protocol,arrival,defect",
    product(
        ["a2a", "mcp"],
        range(1, 11),
        [
            "none",
            "stale",
            "extra",
            "identity",
            "error",
            "missing",
            "type",
            "nan",
            "cost",
            "context",
        ],
    ),
)
def test_transport(protocol, arrival, defect):
    c = call()
    job = Round(c, {"a": {"sort"}}, Ledger(), bool)
    sent = json.loads(json.dumps(request(c, protocol)))
    data = bid(c)
    data.update(
        {
            "stale": {"contract": "other"},
            "extra": {"text": "accept"},
            "type": {"eta_s": True},
            "nan": {"p_success": float("nan")},
            "cost": {"cost_tokens": 101},
            "context": {"requires": ["key"]},
        }.get(defect, {})
    )
    if protocol == "a2a":
        response = {
            "message": {
                "role": "ROLE_AGENT",
                "messageId": "reply",
                "parts": [{"data": data}],
            }
        }
        if defect == "error":
            response["message"]["role"] = "ROLE_USER"
    else:
        response = {
            "jsonrpc": "2.0",
            "id": sent["id"],
            "result": {"structuredContent": data, "isError": defect == "error"},
        }
    if defect == "missing":
        response = {}
    agent = "x" if defect == "identity" else "a"
    assert collect(job, agent, protocol, sent, response, arrival) == (
        defect == "none" and arrival < 10
    )
    assert not collect(job, agent, protocol, sent, response, arrival)


@pytest.mark.parametrize(
    "slope,cost", product([n / 10 for n in range(10)], [n / 20 for n in range(10)])
)
def test_simulator(slope, cost):
    result = benchmark(7, 12, slope, cost)
    assert result.keys() == {"raw", "mean", "adaptive"}
    for row in result.values():
        assert 0 <= row["success"] <= 1 and 0 <= row["brier"] <= 1
        assert row["overhead"] * row["tokens"] == pytest.approx(12 * 2100)
        assert row["auroc"] is None or 0 <= row["auroc"] <= 1
    assert metrics([(0.1, False, 1, 0), (0.9, True, 1, 0)])["auroc"] == 1


def test_integrated_lab(store):
    from pathlib import Path

    from coordination.contract_lab import demo, evaluate, paired, summarize

    result = demo()
    assert result["winner"] == "careful" and result["worker"] == result["manager"] == (
        1,
        1,
    )
    assert [e["action"] for e in result["events"]] == ["awarded", "heartbeat", "passed"]
    traces = json.loads(
        (Path(__file__).parents[1] / "coordination/observations.json").read_text()
    )
    summary = evaluate(traces)
    assert summary["fully_loaded_tokens"] == 1410
    assert summary["auroc"] == 0 and summary["late_share"] == 0.5
    assert paired(traces, traces)["gain"] == 0
    assert summarize(traces, "agent")["specialist"]["success"] == 1
    with pytest.raises(ValueError):
        paired(traces, traces[::-1])


@pytest.mark.parametrize(
    "policy",
    [
        "raw",
        "mean",
        "adaptive",
        "evidence",
        "lower_bound",
        "explore",
        "cheapest",
        "fastest",
        "warm",
        "random",
        "yield",
    ],
)
def test_allocation(store, policy):
    from coordination.contract_lab import allocate

    job = auction()
    award_msg = allocate(job, store, "lead", 10, {"secret": "private"}, policy=policy)
    assert award_msg["to"] in job.audience and award_msg["context"] == {}
    assert store.get(job.call.contract)["agent"] == job.winner
    with pytest.raises(ValueError):
        allocate(job, store, "lead", 10, {})


def test_registry_and_modes(store):
    from coordination.contract_lab import dispatch_mode, shortlist

    job = auction()
    card = {
        "permissions": ["read"],
        "tools": ["sort"],
        "available": 1,
        "healthy": True,
        "skills": ["sort"],
        "local": True,
        "cost": 3,
        "region": "eu",
    }
    good, bad = shortlist(
        {"a": card, "b": dict(card, healthy=False)}, store, job.call, region="eu"
    )
    assert good == ["a"] and bad == {"b": ["health"]}
    assert dispatch_mode(job) == "score"
    assert dispatch_mode(job, negotiation_tokens=90) == "local"
    for options in [
        {"permissions": ["write"]},
        {"exclude": ["a"]},
        {"minimum": 2},
        {"probation_limit": 10},
        {"max_cost": 1},
        {"region": "us"},
        {"required_tools": ["http"]},
        {"revoked": ["a"]},
    ]:
        assert not shortlist({"a": card}, store, job.call, **options)[0]


def test_peer_isolation():
    import asyncio

    from coordination.contract_transport import solicit

    job = Round(call(), {"a": {"sort"}, "b": {"sort"}}, Ledger(), bool)

    async def send(msg):
        return {
            "jsonrpc": "2.0",
            "id": msg["id"],
            "result": {"structuredContent": bid(job.call)},
        }

    async def offline(msg):
        raise OSError()

    result = asyncio.run(
        solicit(job, {"a": ("mcp", send), "b": ("a2a", offline)}, lambda: 9)
    )
    assert result == {"a": "received", "b": "unavailable"}
    assert list(job.replies) == ["a"]


@pytest.mark.parametrize(
    "value,accepted",
    [
        (2.0, True),
        (2.5, False),
        (True, False),
        (float("inf"), False),
        (float("nan"), False),
    ],
)
def test_a2a_protobuf_numbers(value, accepted):
    c = call()
    job = Round(c, {"peer": {"sort"}}, Ledger(), bool)
    msg = request(c, "a2a")
    reply = {
        "message": {
            "role": "ROLE_AGENT",
            "messageId": "r1",
            "parts": [{"data": {**bid(c), "eta_s": value}}],
        }
    }
    assert collect(job, "peer", "a2a", msg, reply, 9) is accepted
