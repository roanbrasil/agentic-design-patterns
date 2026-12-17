"""Offline tool boundary. Run from samples/python with python3 -m domain.harness."""
from dataclasses import dataclass
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .inventory import Inventory, Policy, Principal, Reserve, Approval


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate field")
    return fields


@dataclass
class Turn:
    """Created by the host for one business intent, shared across model retries."""
    caller: Principal
    request: str
    remaining: int = 3

    def invoke(self, tool, raw, *, inventory, policy, now, approval=None):
        if self.remaining <= 0:
            return "budget_exhausted"
        self.remaining -= 1
        if tool != "reserve_stock":
            return "unknown_tool"
        if type(raw) is not str or len(raw) > 1024:
            return "invalid_arguments"
        try:
            args = json.loads(raw, object_pairs_hook=unique_fields)
        except (ValueError, RecursionError):
            return "invalid_arguments"
        if (type(args) is not dict or set(args) != {"sku", "units"}
                or type(args["sku"]) is not str or not args["sku"].isascii()
                or not args["sku"].isalnum() or len(args["sku"]) > 32
                or type(args["units"]) is not int):
            return "invalid_arguments"
        command = Reserve(self.request, **args)
        return inventory.reserve(self.caller, command, policy, now=now, approval=approval)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        db = Inventory(Path(folder) / "stock.db")
        db.seed("acme", "blue", 5)
        turn = Turn(Principal("acme", "order-assistant"), "cart-42")
        raw = '{"sku":"blue","units":4}'
        print(turn.invoke("reserve_stock", raw, inventory=db, policy=Policy(), now=10))
        review = Approval(turn.caller, Reserve(turn.request, "blue", 4), "operator-7", 20, "v1")
        for tick in (11, 12, 13):
            print(turn.invoke("reserve_stock", raw, inventory=db, policy=Policy(),
                              now=tick, approval=review))
