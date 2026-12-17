# From intent to a domain contract

## Separate proposal, identity, authority and result

A customer asks for “the blue pack again.” There are two matching SKUs. The safe next action is a question. Once the customer chooses a SKU, the assistant can propose a quantity. The host mints a stable request ID and binds the authenticated principal.

| Input | Supplier | Example |
| --- | --- | --- |
| Intent | Model or form | Blue, four units |
| Command | Host after validation | Reserve(cart-42, blue, 4) |
| Caller | Authenticated runtime | acme / order-assistant |
| Decision | Inventory policy | ask, version v1 |
| Approval | Trusted review service | operator-7 approves this command until time 20 |
| Fact | Inventory transaction | StockReserved.v1 for cart-42 |

Reject unknown fields at the transport boundary. The following example is a **model proposal**. The host chooses the operation from its tool registry and validates the stock identifier against the caller's permitted catalog.

~~~json
{"sku":"blue","units":4}
~~~

A model-generated tenant, reviewer, price, timestamp, policy version or approval flag has no authority. Passing a JSON schema check establishes shape only. Check identity, ownership, quantity and availability separately.

## Tactical model

- **Entity.** A particular reservation retains its identity over time. Another request for the same SKU is a different reservation.
- **Value object.** A quantity has a unit. Four packs of six differ from four individual items. Resolve units before constructing the command.
- **Aggregate.** A stock pool owns the invariant that availability cannot become negative. A single conditional update enforces it while writers race.
- **Domain service.** Selecting a warehouse may require several pools and transit estimates. A recommendation cannot commit a hold.
- **Repository.** Retrieve and save within the tenant boundary. A replay key belongs to a tenant and a specific operation.
- **Domain event.** StockReserved records what happened. A downstream integration event may expose fewer fields than the internal record.

## Evolution exercise

A warehouse now sells packs. Redefining units from pieces to packs in place would multiply a four-unit request by six. Introduce ReservePack.v2 with pack count and pack SKU. Resolve the pack definition in Inventory, capture its version and bind the normalized quantity to the approval.

1. Register the new command under a distinct tool name. Existing grants stay limited to v1.
2. Replay a single piece, one pack, a missing pack size and an invalid pack identifier.
3. Require a fresh review if normalization changes the amount or unit. Never reinterpret an old approval.
4. Deploy a reader that accepts both event versions before enabling v2 writers. Retain the command version in the idempotency record.
5. Roll back by disabling new v2 requests. Keep the v2 reader until pending events have drained.

**Compatibility test.** Submit one historic v1 order and a v2 pack order in the same run. Assert exact quantities in the stock ledger. Counting two successful responses cannot detect a unit error.

See [explicit authorization](autonomy.md) and [distributed recovery](recovery.md).
