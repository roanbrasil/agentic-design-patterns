from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import sqlite3

import pytest

from domain.harness import Turn
from domain.inventory import Approval, Decision, Inventory, Policy, Principal, Reserve
from domain.replay import compare, scenarios


CALLER = Principal("acme", "order-assistant")
ORDER = Reserve("c-1", "blue", 4)
REVIEW = Approval(CALLER, ORDER, "reviewer", 20, "v1")


@pytest.fixture
def store(tmp_path):
    result = Inventory(tmp_path / "lab.db")
    result.seed("acme", "blue", 5)
    return result


def state(store, tenant="acme"):
    with store.transaction() as db:
        return tuple(db.execute(f"SELECT {expr} FROM {table} WHERE tenant=?", (tenant,)).fetchone()[0]
                     for expr, table in [("available", "stock"), ("count(*)", "reservations"),
                                         ("count(*)", "outbox")])


@pytest.mark.parametrize("units", [True, 0, -1, 1.25, "2", 11])
def test_deny_invalid_units(store, units):
    cmd = replace(ORDER, units=units)
    assert store.reserve(CALLER, cmd, Policy(), now=10, approval=REVIEW) == "denied"
    assert state(store) == (5, 0, 0)


@pytest.mark.parametrize("approval", [
    None, replace(REVIEW, expires=10), replace(REVIEW, reviewer="order-assistant"),
    replace(REVIEW, version="old"), replace(REVIEW, command=replace(ORDER, units=5)),
    replace(REVIEW, caller=replace(CALLER, tenant="other")),
])
def test_review_cannot_be_repurposed(store, approval):
    assert store.reserve(CALLER, ORDER, Policy(), now=10, approval=approval) == "review_required"
    assert state(store) == (5, 0, 0)


def test_replay_after_restart_and_conflict(store):
    assert store.reserve(CALLER, ORDER, Policy(), now=10, approval=REVIEW) == "reserved"
    restarted = Inventory(store.path)
    assert restarted.reserve(CALLER, ORDER, Policy(), now=30) == "replayed"
    assert restarted.reserve(CALLER, replace(ORDER, units=1), Policy(), now=30) == "conflict"
    assert state(restarted) == (1, 1, 1)


def test_tenant_keys_and_suspension(store):
    store.seed("other", "blue", 2)
    assert store.reserve(CALLER, ORDER, Policy(suspended=True), now=10, approval=REVIEW) == "denied"
    assert store.reserve(CALLER, ORDER, Policy(), now=10, approval=REVIEW) == "reserved"
    assert store.reserve(replace(CALLER, tenant="other"), replace(ORDER, units=1),
                         Policy(), now=10) == "reserved"
    assert state(store) == state(store, "other") == (1, 1, 1)


def test_two_writers_cannot_oversell(store):
    def reserve(i):
        cmd = replace(ORDER, request=str(i))
        return store.reserve(CALLER, cmd, Policy(), now=10, approval=replace(REVIEW, command=cmd))
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(reserve, range(2))) == ["reserved", "unavailable"]
    assert state(store) == (1, 1, 1)


def test_outbox_failure_rolls_back_stock_and_receipt(store):
    with store.transaction() as db:
        db.execute("""CREATE TRIGGER stop_event BEFORE INSERT ON outbox
                      BEGIN SELECT RAISE(ABORT, 'outbox offline'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="outbox offline"):
        store.reserve(CALLER, ORDER, Policy(), now=10, approval=REVIEW)
    assert state(store) == (5, 0, 0)


def test_policy_replay():
    assert list(compare(Policy(), Policy("v2", 4), scenarios())) == [
        ("q-3", "ask", "allow"), ("q-4", "ask", "allow")
    ]
    assert Policy().decide(Principal("acme", "observer"), replace(ORDER, units=1)) == Decision.DENY
    with pytest.raises(ValueError):
        Policy("v2", 15, 10)


@pytest.mark.parametrize("raw", [
    '{"sku":"blue","units":1,"tenant":"other"}',
    '{"sku":"blue","units":4,"approval":true}',
    '{"sku":"blue","units":1,"units":4}',
    '{"sku":"blue","units":true}', '[]', '{', ' ' * 1025,
])
def test_harness_rejects_invalid_proposals(store, raw):
    turn = Turn(CALLER, ORDER.request)
    assert turn.invoke("reserve_stock", raw, inventory=store, policy=Policy(),
                       now=10) == "invalid_arguments"
    assert state(store) == (5, 0, 0)


def test_harness_resume_rechecks_and_counts_attempts(store):
    turn = Turn(CALLER, ORDER.request, 5)
    args = dict(inventory=store, policy=Policy(), now=10)
    raw = '{"sku":"blue","units":4}'
    assert turn.invoke("admin", raw, **args) == "unknown_tool"
    assert turn.invoke("reserve_stock", raw, **args) == "review_required"
    assert turn.invoke("reserve_stock", raw, **dict(args, policy=Policy(suspended=True)),
                       approval=REVIEW) == "denied"
    assert turn.invoke("reserve_stock", raw, **args, approval=REVIEW) == "reserved"
    assert turn.invoke("reserve_stock", raw, **args) == "replayed"
    assert turn.invoke("reserve_stock", raw, **args) == "budget_exhausted"
    assert state(store) == (1, 1, 1)


def test_reviewed_policy_baseline():
    expected = {"q-0": "deny", "q-1": "allow", "q-2": "allow", "q-3": "ask",
                "q-4": "ask", "q-10": "ask", "q-11": "deny", "observer": "deny"}
    assert {cmd.request: Policy().decide(who, cmd).value
            for who, cmd in scenarios()} == expected
