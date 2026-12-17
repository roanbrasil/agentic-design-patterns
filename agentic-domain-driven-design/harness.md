# Building a domain-aware agent harness

A customer asks to hold four blue items. The model can extract the SKU and quantity. Who owns the customer account? Which policy applies now? Did a previous attempt already reserve the stock? These questions belong to different components.

The [Agent-Driven Design overview](https://github.com/roanbrasil/agentic-design-patterns/blob/main/agent-driven-design/README.md) calls the code around the model the **harness**. This guide separates its responsibilities from the inventory service so that a new model, SDK or UI can use the same business rules.

## Follow one turn

| Stage | Responsible component | Decision or evidence |
| --- | --- | --- |
| Start | Authenticated host | Resolve tenant and delegated actor. Allocate a request ID for this business intent. |
| Prepare | Context builder | Fetch permitted catalog entries, label retrieved text as data and remove stale instructions. |
| Propose | Model | Select a tool and supply SKU and units. Ask for clarification if the SKU is ambiguous. |
| Dispatch | Harness | Count the attempt, allow only registered tools and validate the exact argument shape. |
| Decide | Inventory | Apply the current policy. Deny, request review or execute automatically. |
| Pause | Review application | Store the immutable proposal and display its business effect to an authorized reviewer. |
| Resume | Host and inventory | Load the original intent, fresh policy and trusted time. Recheck authority and inventory. |
| Commit | Inventory | Write the reservation, receipt and pending event in one transaction. |
| Respond | Harness | Construct a status from the receipt. Keep customer-facing text consistent with that status. |

A tool call ID identifies one attempt. A request ID survives retries and provider changes. A customer who intentionally orders again needs a new request ID. Generate it on the host after establishing intent, never on each retry.

## Run the boundary without a model

From the repository root:

~~~bash
cd samples/python
python3 -m domain.harness
python3 -m pytest tests/test_inventory_domain.py -q
~~~

The [adapter](https://github.com/roanbrasil/agentic-design-patterns/blob/main/samples/python/domain/harness.py) exposes one tool. Its complete input is `{"sku":"blue","units":4}`. The harness supplies the request ID and caller. Inventory receives the current policy, clock and review independently. Every call consumes one of three attempts, including malformed proposals.

| Output in order | Meaning | Safe customer message |
| --- | --- | --- |
| `review_required` | Four units exceed the automatic limit of two | “Your request is waiting for review.” |
| `reserved` | A matching approval arrived and the transaction committed | “Four blue items are reserved.” |
| `replayed` | The same operation already committed | “Your existing reservation is confirmed.” |
| `budget_exhausted` | The turn stopped before another dispatch | “I stopped retrying. Check the existing reservation.” |

Try changing the quantity after approval. An approval for four cannot authorize five. Try switching the policy to suspended immediately before resume. The service denies the command even though a reviewer previously accepted it. Both checks also matter when the caller is a background worker.

## What the lab deliberately leaves to the host

The lab uses a scripted proposal, a host-created approval record and a serial, in-memory turn. It implements no authentication, reviewer directory, model call or durable scheduler. In a distributed deployment:

1. Persist the principal reference, canonical proposal, policy version, deadline and remaining budget with an optimistic concurrency version. Claim a pending turn atomically so two workers cannot independently spend its final attempt.
2. Authenticate the reviewer separately. Check tenant, role, separation of duties and expiry. Bind the decision to one operation. Treat an edited proposal as a new review.
3. Give the model worker access only to the tool gateway. Keep database credentials and the approval writer in separate services. Enforce the same domain rules on every ingress path.
4. On timeout, look up the receipt using the original request ID. If the result is still unknown, keep it pending and reconcile it using the [recovery procedure](recovery.md).
5. Record policy version, decision, duration, request ID and attempt number. Keep raw prompts, credentials and reviewer notes out of routine traces. Track attempts separately from committed effects.

## Test the boundary

The [tests](https://github.com/roanbrasil/agentic-design-patterns/blob/main/samples/python/tests/test_inventory_domain.py) pin an expected decision for each of eight cases independently of the current policy. Changing the default automatic limit to four causes a test failure even if both sides of a runtime comparison silently adopt the new default. Review each changed grant in the [replay lab](evaluation-lab.md) before updating the expected decisions. Add cases around every new threshold.

Continue with [framework adapters](frameworks.md) to decide where to plug in these checks.
