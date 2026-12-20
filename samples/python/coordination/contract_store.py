"""Single-manager SQLite example. Clock values are seconds from the manager."""

import json
import sqlite3
from dataclasses import asdict


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE IF NOT EXISTS contracts(
                id TEXT PRIMARY KEY, parent TEXT REFERENCES contracts(id),
                manager TEXT, agent TEXT, kind TEXT, terms TEXT,
                remaining INTEGER CHECK(remaining >= 0), depth INTEGER,
                deadline INTEGER, heartbeat INTEGER, state TEXT, spent INTEGER DEFAULT 0);
            CREATE UNIQUE INDEX IF NOT EXISTS capacity ON contracts(agent)
                WHERE state='active';
            CREATE TABLE IF NOT EXISTS writers(
                resource TEXT PRIMARY KEY, owner TEXT REFERENCES contracts(id));
            CREATE TABLE IF NOT EXISTS events(
                seq INTEGER PRIMARY KEY, id TEXT REFERENCES contracts(id),
                at INTEGER, action TEXT, detail TEXT);
            CREATE TABLE IF NOT EXISTS reviews(
                id TEXT PRIMARY KEY, manager TEXT, kind TEXT, kept INTEGER);
        """)

    def get(self, cid):
        row = self.db.execute("SELECT * FROM contracts WHERE id=?", (cid,)).fetchone()
        if row is None:
            raise ValueError("Unknown contract")
        return dict(row)

    def history(self, cid):
        return [
            dict(row)
            for row in self.db.execute(
                "SELECT * FROM events WHERE id=? ORDER BY seq", (cid,)
            )
        ]

    def _event(self, cid, now, action, detail=""):
        self.db.execute(
            "INSERT INTO events(id,at,action,detail) VALUES(?,?,?,?)",
            (cid, now, action, detail),
        )

    def _active(self, cid, now):
        row = self.get(cid)
        if row["state"] != "active" or not row["heartbeat"] <= now < row["deadline"]:
            raise ValueError("Inactive contract or invalid clock")
        return row

    def award(self, manager, award, now, parent=None, depth=0, writes=()):
        call, agent = award["call"], award["to"]
        budget, deadline = call.max_tokens, award["deadline"]
        if (
            type(depth) is not int
            or depth < 0
            or type(budget) is not int
            or budget <= 0
            or not now < deadline <= now + call.max_seconds
            or now < call.expires_at
            or manager == agent
        ):
            raise ValueError("Invalid award")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if parent is not None:
                root = self._active(parent, now)
                if (
                    root["agent"] != manager
                    or depth >= root["depth"]
                    or budget > root["remaining"]
                    or deadline > root["deadline"]
                    or writes
                ):
                    raise ValueError("Delegation exceeds authority")
                self.db.execute(
                    "UPDATE contracts SET remaining=remaining-? WHERE id=?",
                    (budget, parent),
                )
                self._event(parent, now, "reserved", call.contract)
            self.db.execute(
                """INSERT INTO contracts
                (id,parent,manager,agent,kind,terms,remaining,depth,deadline,heartbeat,state)
                VALUES(?,?,?,?,?,?,?,?,?,?,'active')""",
                (
                    call.contract,
                    parent,
                    manager,
                    agent,
                    call.kind,
                    json.dumps(asdict(call), sort_keys=True),
                    budget,
                    depth,
                    deadline,
                    now,
                ),
            )
            for key in writes:
                self.db.execute("INSERT INTO writers VALUES(?,?)", (key, call.contract))
            self._event(call.contract, now, "awarded")

    def heartbeat(self, cid, agent, now, tokens=0):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self._active(cid, now)
            if (
                agent != row["agent"]
                or type(tokens) is not int
                or not 0 <= tokens <= row["remaining"]
            ):
                raise ValueError("Invalid usage")
            self.db.execute(
                """UPDATE contracts SET heartbeat=?, remaining=remaining-?,
                            spent=spent+? WHERE id=?""",
                (now, tokens, tokens, cid),
            )
            self._event(cid, now, "heartbeat", str(tokens))

    def _end(self, row, now, state):
        cid = row["id"]
        self.db.execute("UPDATE contracts SET state=? WHERE id=?", (state, cid))
        self.db.execute("DELETE FROM writers WHERE owner=?", (cid,))
        if row["parent"]:
            self.db.execute(
                "UPDATE contracts SET remaining=remaining+? WHERE id=?",
                (row["remaining"], row["parent"]),
            )
            self._event(row["parent"], now, "released", cid)
        self._event(cid, now, state)

    def finish(self, cid, agent, artifact, now, verifier):
        # Run the manager's verifier outside the transaction and recheck the state.
        row = self._active(cid, now)
        if row["agent"] != agent:
            raise ValueError("Wrong contractor")
        passed = verifier(json.loads(row["terms"]), artifact)
        if type(passed) is not bool:
            raise ValueError("Missing verdict")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self._active(cid, now)
            if self._children(cid):
                raise ValueError("Outstanding subcontracts")
            self._end(row, now, "passed" if passed else "failed")
        return passed

    def _children(self, cid):
        return [
            r[0]
            for r in self.db.execute(
                "SELECT id FROM contracts WHERE parent=? AND state='active'", (cid,)
            )
        ]

    def _cancel(self, cid, now):
        for child in self._children(cid):
            self._cancel(child, now)
        self._end(self.get(cid), now, "cancelled")

    def cancel(self, cid, now):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.get(cid)["state"] == "active":
                self._cancel(cid, now)

    def recover(self, now, silence):
        if silence <= 0:
            raise ValueError("Invalid lease")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            rows = self.db.execute(
                "SELECT * FROM contracts WHERE state='active'"
            ).fetchall()
            for row in rows:
                if (
                    now >= min(row["deadline"], row["heartbeat"] + silence)
                    and self.get(row["id"])["state"] == "active"
                ):
                    self._cancel(row["id"], now)
            return [
                r[0]
                for r in self.db.execute(
                    "SELECT id FROM contracts WHERE state='active' ORDER BY id"
                )
            ]

    def review(self, manager, original, offered):
        """One observation per offer, made by the contractor's trusted adapter."""
        kept = original == offered
        with self.db:
            self.db.execute(
                "INSERT INTO reviews VALUES(?,?,?,?)",
                (original.contract, manager, original.kind, kept),
            )
        return kept

    def reputation(self, identity, kind, role="agent"):
        if role == "manager":
            query = "SELECT sum(kept),count(*) FROM reviews WHERE manager=? AND kind=?"
        elif role == "agent":
            query = """SELECT sum(state='passed'),count(*) FROM contracts
                       WHERE agent=? AND kind=? AND state IN ('passed','failed')"""
        else:
            raise ValueError("Unknown role")
        wins, total = self.db.execute(query, (identity, kind)).fetchone()
        return wins or 0, total
