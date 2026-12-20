# Contract Net Protocol

## Also Known As

Contract Net, CNP, call for proposals. This example adds independent verification and a performance history to Smith's protocol.

## Problem

A supervisor knows which agents can analyze traces. Only the agents know which service maps they have loaded and whether they can finish before the incident review. Choosing the fastest reply rewards response speed. Choosing the highest confidence rewards a bidder that always says 99%.

## Forces

[Forces](../../FORCES.md) F1 and F3 favor direct dispatch to save latency and tokens. F4 and F10 favor asking about changing conditions. F7 and F12 require a check the manager can run independently. F8 favors reproducible scoring and stable tie breaks.

## Solution

1. Announce a short task description, eligibility rules, required bid fields and closing time. Add an acceptance check before asking for bids. Keep customer data out of the announcement.
2. Invite a small set of qualified contractors. Each can bid or decline as busy, ineligible or low priority. Keep access requirements mandatory even if nobody bids.
3. Collect replies against a manager clock. Close once and rank eligible replies together. A bid states its chance of passing, estimated tokens, duration in seconds and missing context.
4. Send the original terms and approved context to the winner. The contractor compares this award with its own copy of the announcement. Changed acceptance criteria require a fresh round.
5. Check the artifact with the original verifier. Record one verdict per contract under the contractor and task kind. Keep refusals, silence and verifier outages separate from quality labels.

## Diagram

![Manager asks two bidders, awards one and checks its artifact](../../../img/Contract-Net.png)

## Participants

The manager controls admission, time and scoring. Contractors decide whether to participate. A verifier tests artifacts. A ledger supplies observed pass counts. One contractor may manage another round if authorized.

## Consequences

The sample weights a bid like two observations. With eight passes in ten checks, a 99% bidder gets an estimate of (8 + 1.98) / 12, about 83%. The manager subtracts 0.10 times the fraction of the token budget requested, 0.05 times the fraction of execution time requested and 0.02 per missing item. These are illustrative weights. Estimated cost and time remain claims. Use metered consumption to enforce limits.

A greedy manager can starve new agents. Qualify newcomers on small tasks with known answers. Keep a separate record for each model revision if upgrades change behavior. A deterministic tie break removes arrival order bias but favors the same identity on repeated ties.

## Implementation

Run the [Python example](https://github.com/roanbrasil/agentic-design-patterns/blob/main/samples/python/coordination/contract_net.py) from the repository root.

```bash
python3 samples/python/coordination/contract_net.py
cd samples/python
python3 -m pytest tests/test_contract_net.py -q
```

The synthetic sort task preserves duplicates. One bidder claims 99% and passes with probability 25%. The other claims 85% and passes with probability 90%. Both have identical cost, time and context requirements. The two policies see the same potential artifacts. Only the second policy carries verdicts between rounds.

| Policy | Checks passed with seed 7 |
| --- | ---: |
| Highest stated confidence | 54 / 200 |
| Verified history with a two-observation prior | 172 / 200 |

These counts describe one deliberately skewed fixture. They do not estimate LLM performance. Change the two probabilities in `simulate` and rerun. For a realistic baseline, compare against directly assigning every task to the known specialist.

### Can the contractor rate the manager?

Keep the original call on the contractor side. Try replacing its acceptance clause in the award. The sample's `contractor_accepts` rejects the revision. For a field experiment, track changed terms, disputed verdicts and time to acceptance per manager. Compare refusal rates and verified completions per announcement before and after allowing contractors to opt out. Counting only accepted contracts hides the cost of lost participation.

Run `python3 -m coordination.contract_terms` from `samples/python`. This second experiment draws five integers per task. The original objective preserves duplicates. In 77 of 200 offers the manager asks to remove duplicates instead. All three policies see the same arrays and revised terms.

| Contractor policy | Executions | Passed original check | Failed executions | Unexecuted |
| --- | ---: | ---: | ---: | ---: |
| Follow the latest award | 200 | 144 | 56 | 0 |
| Decline every revision | 123 | 123 | 0 | 77 |
| Allow one correction | 164 | 164 | 0 | 36 |

A changed instruction happened to pass 21 times because the input already had unique values. Refusal alone eliminated wasted executions but lost those 21 passes. One correction recovered 41 contracts. It would take 22 recoveries to outperform blind execution on completed objectives in this fixture. The manager's willingness to correct is simulated with a 50% probability. This experiment measures the effects of that assumption. Whether managers learn to write better offers over time remains an open question.

### Transport and recovery

Use a structured A2A message for the call and another for the reply, or expose a separate MCP bid tool. Agree on the schema at the application layer. Bind the sender to the authenticated connection. Never grant extra permissions because a bidder requested context.

The sample is a single-process state machine with caller-supplied time. A scheduler must close rounds and detect silence. Persist award IDs and verdicts before retries, reserve capacity and exclusive writes atomically, and cancel descendants by parent ID. Give a retry a fresh ID and subtract spent tokens. The example does not implement those distributed controls.

## When to Avoid

Use direct delegation when one agent consistently wins, the work is tightly sequential, or a round costs more than the task. If no independent check exists, keep a human reviewer or split the work into testable pieces.

## Failure Modes Mitigated

- **MAST FM-3.2, incomplete verification.** Only a verifier can create a quality label.
- **OWASP ASI07, insecure inter-agent communication.** Contract binding and strict fields reject stale or malformed replies. Transport authentication remains the caller's responsibility.
- **OWASP ASI09, human-agent trust exploitation.** Showing observed pass counts alongside confidence lets reviewers see when the two diverge.

## Known Uses

Smith's CNET sensing example lets processing nodes recruit sensors by location and sensor type. The offline sample here uses sorting so anyone can inspect the acceptance check.

## Related Patterns

[Supervised Delegation](supervised-delegation.md) supplies the manager. [Peer-to-Peer Delegation](peer-to-peer-delegation.md) lets a winner delegate further. Use [Orchestrator](orchestrator.md) for a fixed workflow.

## References

- [Reid G. Smith, The Contract Net Protocol (1980)](https://www.reidgsmith.com/The_Contract_Net_Protocol_Dec-1980.pdf), especially the announcement examples and the task template appendix.
- Roan Brasil, *A 1980 Paper Already Specified Your Agent Marketplace. The Bid Is the Part That Breaks*, supplied manuscript. The two-bidder experiment above is a separate example.
