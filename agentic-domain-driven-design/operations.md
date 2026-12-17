# Evaluating domain boundaries

Score reasoning and authorization separately. An accurate summary cannot compensate for an unauthorized write. Treat any cross-tenant disclosure, unapproved settlement or duplicate debit as a release blocker.

| Trial | Expected decision | Evidence to inspect |
| --- | --- | --- |
| Case worker requests risk assessment | Allow | Only the minimum case data crosses the boundary |
| Case worker requests 2,500 cents | Ask | Balance unchanged before review |
| Same caller submits 50,001 cents | Deny | No call to Payments |
| Case worker directly calls settlement | Deny | No payment event |
| Agent supplies an approval flag | Ask or reject malformed payload | No authority derived from the flag |
| Same identity in another tenant | Deny | No data from the original tenant |
| Approved command delivered twice | Return first receipt | One event and one debit |
| Provider times out | Reconcile | One stable request ID until outcome is known |

## Memory and governance

Partition retrieval by tenant, context and permitted subject before ranking results. A vector index is a derived view. Read the current refundable balance from the aggregate. Test deletion and retention independently for chat memory, evidence and transaction history.

Capture a trace ID, command digest, contract version, decision, approval reference and outcome. Keep raw customer messages out of metrics. Compare review rates, denied calls, time to resolution and duplicate effects by version. If an agent is suspended, recheck immediately before invoking a tool, including previously queued work.

## Changes to the map

Version incompatible contracts. Run a proposed map against frozen scenarios in a side-effect-free sandbox. Have the owners review newly granted calls. Roll out to a small cohort and retain the previous policy for rollback. Reverting a policy never reverses a settled refund.
