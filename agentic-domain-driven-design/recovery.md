# Distributed recovery and event ownership

## A saga for an order

An order needs inventory, payment authorization and dispatch. Each owner commits its local decision. The coordinator stores the workflow ID and the last confirmed fact. It can request the next action but cannot update another context's data.

| Last confirmed fact | Command | Timeout response | Compensation after confirmed failure |
| --- | --- | --- | --- |
| OrderAccepted | ReserveStock | Look up the original reservation request | Cancel the order if unavailable |
| StockReserved | AuthorizePayment | Query the provider with the original request ID | Release the hold if authorization failed |
| PaymentAuthorized | RequestDispatch | Ask Dispatch whether the parcel left | Void authorization and release stock only after confirming no shipment |
| ParcelDispatched | NotifyCustomer | Retry the notification under its original key | Route a returned parcel to a separate returns workflow |

A timeout is an unknown outcome. If Dispatch completed the handoff but its response was lost, releasing stock creates phantom inventory. Block further irreversible steps until the owning service reconciles the request.

## Outbox and inbox

In the writing transaction, persist the aggregate change, receipt and event. A publisher reads pending rows, sends a message and marks the row delivered after acknowledgement. A crash between send and acknowledgement produces duplicates.

A consumer should atomically record the event ID in its inbox and update its projection. A duplicate then finds the inbox row and returns success without another effect. For calls outside the transaction, pass the same idempotency key to the provider and reconcile ambiguous results.

Include a stable event ID, tenant, schema version, aggregate ID, aggregate revision, correlation ID and causation ID in a production envelope. Partition order by aggregate. Reject a tenant mismatch before reading the projection. Park a revision gap for repair instead of blindly applying a later event.

## Cloud-native deployment checklist

- Run the assistant, owner service and publisher under separate workload identities. Only Inventory writes the stock tables. Limit agent egress to the intended tool gateway.
- Keep the approval queue, policy revision and outbox outside ephemeral agent containers. A restarted worker reacquires its lease and rechecks current authority.
- Route diagnostic traces with a correlation ID. Track backlog age, review wait time, duplicate suppression and unresolved outcomes. Avoid customer IDs as metric labels.
- Cap retries and send exhausted messages to a controlled review queue. Replaying a message requires original identity context and an explicit operator decision.
- Before a rolling upgrade, test old consumers against new messages, mixed policy versions and a worker terminated after sending an event.

For a larger implementation, compare [saga coordination](../patterns/integration/coordination/saga.md) and [idempotent agents](../patterns/integration/implementation/idempotent-agent.md).
