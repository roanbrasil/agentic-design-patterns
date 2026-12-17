"""Offline reservation lab. Run with python3 domain/inventory.py.

The application supplies the principal, time, review record and inventory policy.
A model can propose only the contents of Reserve.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class Principal:
    tenant: str
    agent: str


@dataclass(frozen=True)
class Reserve:
    request: str
    sku: str
    units: int


@dataclass(frozen=True)
class Approval:
    caller: Principal
    command: Reserve
    reviewer: str
    expires: int
    version: str


class Decision(str, Enum):
    ALLOW = "allow"
    ASK = "ask"
    DENY = "deny"


@dataclass(frozen=True)
class Policy:
    version: str = "v1"
    automatic_limit: int = 2
    hard_limit: int = 10
    suspended: bool = False

    def __post_init__(self):
        if (not self.version or type(self.automatic_limit) is not int
                or type(self.hard_limit) is not int
                or not 0 <= self.automatic_limit <= self.hard_limit):
            raise ValueError("invalid limits or policy version")

    def decide(self, who: Principal, cmd: Reserve) -> Decision:
        if (self.suspended or who.agent != "order-assistant"
                or any(type(s) is not str or not s.strip()
                       for s in (who.tenant, cmd.request, cmd.sku))
                or type(cmd.units) is not int or not 1 <= cmd.units <= self.hard_limit):
            return Decision.DENY
        return Decision.ALLOW if cmd.units <= self.automatic_limit else Decision.ASK


class Inventory:
    """The owner of stock. One SQLite file per lab, with tenant-scoped rows."""

    def __init__(self, path: Path):
        self.path = path
        with self.transaction() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS stock (
                tenant TEXT, sku TEXT, available INTEGER NOT NULL CHECK(available >= 0),
                PRIMARY KEY (tenant, sku))""")
            db.execute("""CREATE TABLE IF NOT EXISTS reservations (
                tenant TEXT, request TEXT, agent TEXT, sku TEXT, units INTEGER,
                version TEXT, reviewer TEXT, PRIMARY KEY (tenant, request))""")
            db.execute("""CREATE TABLE IF NOT EXISTS outbox (
                tenant TEXT, request TEXT, kind TEXT, delivered INTEGER DEFAULT 0,
                PRIMARY KEY (tenant, request, kind))""")

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def seed(self, tenant: str, sku: str, units: int):
        with self.transaction() as db:
            db.execute("INSERT INTO stock VALUES (?, ?, ?)", (tenant, sku, units))

    def reserve(self, who: Principal, cmd: Reserve, policy: Policy, *, now: int,
                approval: Approval | None = None) -> str:
        decision = policy.decide(who, cmd)
        if decision == Decision.DENY:
            return "denied"
        key = (who.tenant, cmd.request)
        with self.transaction() as db:
            previous = db.execute(
                "SELECT agent, sku, units FROM reservations WHERE tenant=? AND request=?", key
            ).fetchone()
            if previous:
                if previous != (who.agent, cmd.sku, cmd.units):
                    return "conflict"
                return "replayed"
            reviewer = None
            if decision == Decision.ASK:
                if (not approval or approval.caller != who or approval.command != cmd
                        or type(approval.command.units) is not int
                        or approval.version != policy.version or approval.expires <= now
                        or not approval.reviewer.strip() or approval.reviewer == who.agent):
                    return "review_required"
                reviewer = approval.reviewer
            changed = db.execute(
                """UPDATE stock SET available=available-?
                   WHERE tenant=? AND sku=? AND available>=?""",
                (cmd.units, who.tenant, cmd.sku, cmd.units),
            ).rowcount
            if not changed:
                return "unavailable"
            db.execute("INSERT INTO reservations VALUES (?,?,?,?,?,?,?)",
                       (*key, who.agent, cmd.sku, cmd.units, policy.version, reviewer))
            db.execute("INSERT INTO outbox(tenant,request,kind) VALUES (?,?,?)",
                       (*key, "StockReserved.v1"))
            return "reserved"


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        inventory = Inventory(Path(folder) / "example.db")
        caller = Principal("acme", "order-assistant")
        inventory.seed("acme", "blue", 5)
        proposal = Reserve("cart-42", "blue", 4)
        policy = Policy()
        print(inventory.reserve(caller, proposal, policy, now=10))
        review = Approval(caller, proposal, "operator-7", 20, "v1")
        print(inventory.reserve(caller, proposal, policy, now=11, approval=review))
        print(inventory.reserve(caller, proposal, policy, now=12))
        with inventory.transaction() as conn:
            print("Remaining units", conn.execute("SELECT available FROM stock").fetchone()[0])
            print("Pending events", conn.execute("SELECT kind FROM outbox").fetchall())
