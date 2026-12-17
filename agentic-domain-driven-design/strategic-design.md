# Strategic design and the context map

## Start with a disagreement

A support conversation contains the sentence “your order is confirmed.” Sales means that the customer accepted a quote. Inventory means that items are held. Fulfillment means that a shipment can be packed. A model trained on conversations can fluently conflate all three.

Ask the teams to finish the sentence “we can promise delivery when…”. Mark the facts each team can verify using its own records. Give each fact one authoritative writer. Document the difference before choosing models or splitting services.

| Context | Local fact | Decision owner | May publish | Cannot promise |
| --- | --- | --- | --- | --- |
| Sales | The customer accepted the offer | Sales operations | OrderAccepted | Physical stock |
| Inventory | Four blue items are held | Warehouse operations | StockReserved | Carrier pickup |
| Fulfillment | A package was handed over | Dispatch lead | ParcelDispatched | A payment refund |
| Support | A customer received an update | Customer care | CustomerNotified | A new dispatch date |

A ubiquitous language is local to a context. Within Inventory, **available** means sellable units after active holds. **On hand** includes reserved units. A report can say five on hand and one available without contradiction. Include one such counterexample in the glossary for every term that changes meaning.

## Choose a relationship per boundary

| Upstream | Downstream | Relationship | Consequence for the agent |
| --- | --- | --- | --- |
| Inventory | Sales | Customer–supplier | Agree on reservation latency and timeout behavior before promising a hold |
| Inventory | Fulfillment | Published language | Consume StockReserved.v1 and keep a separate picking projection |
| Legacy carrier | Fulfillment | Anti-corruption layer | Translate vendor codes into local facts. Unknown codes trigger reconciliation |
| Identity | All contexts | Open host service | Resolve membership on the host and propagate only the identity needed by a tool |

“Upstream” describes who defines the meaning of the contract. Sales can initiate a request while still depending on Inventory's definition of a hold. A context map is not a call graph.

## Decide what deserves an agent

Score a candidate task using the following questions.

1. **Can a deterministic function do the job?** Use arithmetic for stock checks and parsing for identifiers. Reserve model calls for ambiguous tasks such as interpreting “four of the blue ones from yesterday.”
2. **What does a wrong interpretation cost?** A mistaken draft can be edited. An emitted dispatch instruction can incur shipping charges. Put the review boundary before that effect.
3. **Who can correct it?** If no team owns a correction, keep the capability in recommendation mode.
4. **Can the outcome be measured?** Record clarification rate and incorrect SKU selection separately from the success of the reservation transaction.

One agent can support multiple tasks within a single context. Start with a module and a local database transaction. Split deployments only when separate ownership, scaling or failure isolation justifies the operational cost.

## Architecture decision record — where availability lives

**Decision.** Inventory alone mutates availability. Sales can submit a typed request. A search index serves browsing and may lag.

**Trade-off.** Checkout requires Inventory to answer. During an outage, Sales may retain a pending order, but cannot confirm stock. Giving Sales a writable replica would reduce latency at the cost of coordinating concurrent holds.

**Revisit when** independent warehouses can partition inventory by location. Require a test proving that a transfer cannot make a unit available in both warehouses. Until then, keep one writer per stock pool.

Continue with [contract design](contracts.md) and the [reservation lab](inventory-lab.md).
