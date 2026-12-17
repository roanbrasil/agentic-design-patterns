"""Compare two autonomy policies offline. No service or model credentials required."""
from collections import Counter
from dataclasses import replace

if __package__:
    from .inventory import Policy, Principal, Reserve
else:
    from inventory import Policy, Principal, Reserve


def compare(before, after, cases):
    """Keep case-level changes so aggregate pass rates cannot hide new grants."""
    for who, cmd in cases:
        old = before.decide(who, cmd)
        new = after.decide(who, cmd)
        if old != new:
            yield cmd.request, old.value, new.value


def scenarios():
    caller = Principal("acme", "order-assistant")
    return [(caller, Reserve(f"q-{n}", "blue", n)) for n in (0, 1, 2, 3, 4, 10, 11)] + [
        (Principal("acme", "observer"), Reserve("observer", "blue", 1))
    ]


if __name__ == "__main__":
    v1 = Policy()
    draft = replace(v1, version="v2", automatic_limit=4)
    changes = list(compare(v1, draft, scenarios()))
    for case, old, new in changes:
        print(case, old, "->", new)
    print("Transitions", dict(Counter((old, new) for _, old, new in changes)))
