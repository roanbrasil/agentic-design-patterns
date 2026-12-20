"""Paired counterfactuals for manager drift. Run from samples/python with -m."""
from dataclasses import replace
from random import Random

from coordination.contract_net import Call, contractor_accepts


def experiment(seed=7, count=200, drift=.3, repair=.5):
    """Use the same inputs, changed offers and repair opportunities in every arm."""
    rng = Random(seed)
    cases = []
    for _ in range(count):
        values = [rng.randrange(8) for _ in range(5)]
        cases.append((values, rng.random() < drift, rng.random() < repair))

    results = {}
    for mode in ("obey", "decline", "renegotiate"):
        metrics = dict(announcements=count, changed=0, refusals=0, restored=0,
                       executions=0, passed=0, wasted=0)
        for values, changed, willing in cases:
            original = Call("sort", "Sort five integers", "Keep duplicates", 10, 1000, 30)
            terms = replace(original, acceptance="Remove duplicates") if changed else original
            metrics["changed"] += changed
            award = {"to": "worker", "call": terms}
            if mode != "obey" and not contractor_accepts(original, award, "worker"):
                metrics["refusals"] += 1
                if mode != "renegotiate" or not willing:
                    continue
                metrics["restored"] += 1
                terms = original
            result = sorted(values if terms.acceptance == original.acceptance else set(values))
            metrics["executions"] += 1
            passed = result == sorted(values)
            metrics["passed"] += passed
            metrics["wasted"] += not passed
        results[mode] = metrics
    return results


if __name__ == "__main__":
    for policy, row in experiment().items():
        print(policy, row)
