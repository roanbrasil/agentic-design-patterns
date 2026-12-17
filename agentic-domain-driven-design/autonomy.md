# Autonomy, delegation and human review

A tool grant answers **who may ask**. The domain still decides **whether the action is valid now**. Apply both checks at the moment of execution.

## Example decision table

The inventory lab uses this illustrative policy. Choose limits with the business owner using the real cost of a mistake.

| Condition, evaluated in order | Decision | Next action |
| --- | --- | --- |
| Agent suspended, wrong caller or malformed command | Deny | Stop and record the reason |
| More than 10 units | Deny | Transfer to a separate manual process |
| 3–10 units | Ask | Obtain a review for the exact command |
| 1–2 units | Allow | Try the conditional stock update |
| Insufficient stock at execution | Unavailable | Return the business outcome without a debit |

Do not translate unavailable into denied. They answer different questions. A blocked command should never touch the inventory writer. An allowed command can legitimately fail because the final item was sold.

## Delegation across teams

Suppose Sales asks a warehouse assistant to reserve stock. The warehouse assistant has broad access for its own shift work. Applying that broad access to a delegated request would turn it into a confused deputy.

Derive effective authority from the intersection of the initiating user's rights, the source agent's grant, the delegate's grant, target policy and current runtime restrictions. Carry the original actor, purpose, expiry and request identifier through each hop. Stop if a delegating hop cannot be authenticated. Never grant the union of the two agents' tools.

## Review what will actually run

Show the reviewer the caller, tenant, operation, normalized arguments, original evidence, current impact, expiry and proposed changes since the previous attempt. Let the reviewer decline, approve once or return the request for clarification.

A production approval should bind the command, target, tenant, caller, policy version and expiry. Store it in a trusted service. Revalidate suspension, grant, review and business invariants before the effect. Consume the authorization atomically with the receipt where possible. A queued job cannot retain obsolete privileges after suspension.

**Failure drill.** Approve four units. Change the command to five, expire the approval or change policy version. Each variant must pause again or be denied. In the offline lab, an Approval object simulates a trusted record. It is not a credential.

## Prevent splitting and retry escalation

A per-call ceiling alone will allow five two-unit requests. In production, reserve a cumulative budget per user, tenant, purpose and time window in the same consistency boundary as the effect. Debit it exactly once per request. Count retries separately for abuse monitoring. Escalate bursts instead of allowing a model to split a rejected request.

The lab intentionally enforces per-command limits only. Use [policy replay](evaluation-lab.md) to inspect newly granted authority and [human review](../patterns/operations/human-in-the-loop.md) to design the handoff.
