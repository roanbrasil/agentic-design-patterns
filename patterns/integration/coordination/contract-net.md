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

The sample is a single-process state machine with caller-supplied time. A scheduler must close rounds and detect silence. Persist award IDs and verdicts before retries, reserve capacity and exclusive writes atomically, and cancel descendants by parent ID. Give a retry a fresh ID and subtract spent tokens. The extended lab below implements local persistence and reservation controls.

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

## Contract Net lab

From `samples/python`, run the following commands. The first one demonstrates both wire formats, compares a shadow proposal with an incumbent, then runs a separate allocation and verifies the result.

```bash
python3 -m coordination.contract_lab
python3 -m coordination.contract_lab --traces coordination/observations.json --group agent
python3 -m coordination.contract_market --seeds 100 --tasks 100
python3 -m pytest tests/test_contract_market.py -q
```

The [lab source](https://github.com/roanbrasil/agentic-design-patterns/tree/main/samples/python/coordination) uses the standard library. Pass a local path to `Store` to retain history. The demo uses an in-memory database. Supply trusted manager time, authorized identities, resource IDs, metered token usage and an independent verifier. The application must call `recover` periodically and stop cancelled workers. A cancellation in SQLite alone cannot interrupt remote execution. Use the store for the entire award and completion lifecycle. The original in-memory `Round.report` is separate.

The transport module accepts [A2A structured messages](https://a2a-protocol.org/latest/specification/) and [MCP tool results](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) through caller-provided async functions. It handles a single structured reply. Session setup, endpoint discovery, authentication and streaming remain outside the example.

### Results with 100 seeds

Each seed uses 100 tasks and three synthetic agents. A bidder reports 99% confidence despite a 20% pass probability. Two others pass with probabilities of 60% and 90%. All three strategies see the same potential outcomes. Each strategy observes only its own winner. The benchmark charges 400 tokens per invitation and 300 per bid. These token counts are assumptions.

| Selection policy | Verified passes | Mean negotiation / execution |
|---|---:|---:|
| Stated confidence with cost penalty | 19.99% | 10.50 |
| Posterior mean | 87.29% | 2.77 |
| Thompson sampling | 82.86% | 2.93 |

The known specialist alone has an expected 90% pass rate. Here the short task favors direct dispatch. The simulated bids add substantial overhead. AUROC scores describe the winning bids only. Missing outcomes for losing bids prevent inference about the whole pool.

### Capability index

The following entries are independently usable operations or metrics. Each group names its Python entry point.

#### Candidate admission with `contract_lab.shortlist`

1. Enforce required permissions.
2. Exclude previous attempts.
3. Gate by verified experience.
4. Cap the job size for newcomers.
5. Filter by registry cost.
6. Restrict execution region.
7. Limit selection to local workers.
8. Require a tool set.
9. Exclude revoked identities.
10. Drop unhealthy endpoints.
11. Exclude exhausted capacity.
12. Match the requested skill.
13. Rank the shortlist by smoothed verified history.
14. Explain exclusions with all applicable reasons.

#### Routing with `dispatch_mode` and `allocate`

15. Escalate an empty audience.
16. Prefer direct assignment to a known available worker.
17. Keep work local above the negotiation overhead ceiling.
18. Trigger announcements for an unanswered task.
19. Recommend pull mode under high load.
20. Flag unanimous eligibility failures for review.
21. Defer low-priority work.
22. Refuse awards below a score floor.
23. Release requested context after the reservation commits.
24. Block delegation from managers with poor terms stability.

#### Selection with `contract_market.choose` and `shadow`

25. Sample posterior quality with Thompson sampling.
26. Rank by posterior mean.
27. Compare raw confidence with cost penalties.
28. Ignore claims and rank by observed evidence alone.
29. Penalize uncertainty by one posterior standard deviation.
30. Explore bidders with sparse evidence.
31. Minimize estimated tokens.
32. Minimize estimated time.
33. Minimize context transfers.
34. Establish a uniform random baseline.
35. Maximize expected passes per token.
36. Replay a seeded decision independently of arrival order.
37. Run an alternative policy without writing an award.
38. Inspect candidate scores alongside the incumbent.

#### Persistent contracts through `contract_store.Store`

39. Save agreed terms separately from private context.
40. Reserve a worker atomically.
41. Lock exclusive write resources.
42. Bind delegation to the parent contractor.
43. Attenuate subcontract depth.
44. Contain child deadlines within the parent deadline.
45. Reserve child tokens against the remaining budget.
46. Restrict subcontractors to read-only scopes.
47. Record a liveness heartbeat.
48. Debit measured incremental token consumption.
49. Reject charges beyond the remaining allowance.
50. Check the artifact against stored terms.
51. Block completion with outstanding children.
52. Return unused tokens to the parent.
53. Release write reservations on completion.
54. Cascade cancellation through descendants.
55. Expire silent contracts during recovery.
56. Recover active identifiers after restart.
57. Retrieve per-contract event history.
58. Compute contractor pass records by task kind.
59. Record manager adherence to announced terms.
60. Reject duplicate manager observations.
61. Compute manager reputation independently from worker quality.

#### Message exchange with `contract_transport`

62. Construct the A2A call message.
63. Extract a structured A2A agent reply.
64. Reject ambiguous multipart answers.
65. Construct the MCP bidding tool call.
66. Correlate JSON-RPC replies to requests.
67. Reject MCP tool failures.
68. Validate structured replies against the original contract.
69. Fan out requests to eligible connected peers.
70. Bound each exchange by the remaining bidding window.
71. Isolate unavailable endpoints from successful peers.

#### Outcome analysis with `contract_lab.evaluate`, `summarize` and `paired`

72. Compute tie-aware AUROC.
73. Estimate signed confidence bias.
74. Compute the Brier score.
75. Build a reliability table by confidence band.
76. Compute expected calibration error.
77. Identify worst calibration error.
78. Measure probabilistic log loss.
79. Detect high-confidence failures.
80. Count underconfident successes.
81. Measure negotiation overhead relative to execution.
82. Attribute sunk tokens to earlier attempts.
83. Compute fully loaded cost per verified pass.
84. Quantify wasted execution tokens.
85. Compute absolute token estimation error.
86. Detect systematic cost underestimation.
87. Compute relative cost error excluding zero denominators.
88. Estimate the overrun rate.
89. Measure median execution latency.
90. Measure tail latency at the 95th percentile.
91. Measure time estimate error.
92. Identify the share of late executions.
93. Detect first-proposal selection bias.
94. Quantify re-award frequency.
95. Measure allocation concentration by squared shares.
96. Compare shadow choices with actual assignments.
97. Segment observations by agent, manager, task kind or policy.
98. Bootstrap a paired interval for the difference in verified success.
99. Separate rescued tasks from regressions.
100. Estimate negotiation break-even tokens per additional success.

For paired analysis, use `--traces initial.json --compare alternative.json` with one independent observation per task in the same order. Use the bundled observations as the field reference. Token counts exclude earlier attempts unless supplied as `sunk`. Zero execution costs and single-class AUROC produce null where the denominator is undefined.

### Optional SDK interoperability check

From `samples/python`, use a separate Python 3.12 environment for the SDKs.

```bash
python -m pip install 'a2a-sdk[http-server]==1.4.1' 'mcp==1.30.0' 'uvicorn==0.58.0'
python -m coordination.contract_sdk_check
```

The check sends a synthetic announcement to an A2A HTTP server on an ephemeral loopback port and an MCP subprocess over stdio. Both should return `received`. The A2A adapter converts whole-valued protobuf doubles within the safe integer range for token and ETA fields. The MCP server declares a structured tool result. This test does not contact a vendor endpoint.
