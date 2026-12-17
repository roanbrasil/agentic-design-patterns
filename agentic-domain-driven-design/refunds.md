# Reference architecture for a refund

A customer requests 25.00 back against a payment with 80.00 remaining. The model extracts the intent. The host independently resolves the customer, tenant and payment. The caller cannot set its role or approve itself.

## RequestRefund v1

| Field | Source | Validation |
| --- | --- | --- |
| request_id | Host | Unique within the tenant and payment, stable on retries |
| payment_id | Payments lookup | Owned by this customer in this tenant |
| amount_cents | Proposed by Support | Positive integer, within the contract ceiling and refundable balance |

The example assumes one currency per payment. For multiple currencies bind the currency and minor-unit scale to the command and approval. Reject unexpected fields at the owning API.

Support may call risk.assess, may request a reviewed refund up to 50,000 cents and may never invoke payments.settle. Payments pauses the proposal until a reviewer approves the exact terms. At execution, reload the balance. If another payment adjustment reduced the balance below 2,500 cents, reject even a valid approval.

A successful settlement leaves 5,500 cents. Publish RefundSettled with the request ID. Support updates its own read model. It does not write the Payments ledger. A repeated command returns the same outcome. Changed terms under the same ID are rejected.

## Run the offline example

From the repository root run the following commands.

~~~bash
python3 samples/python/domain/refunds.py
cd samples/python
python3 -m pytest tests/test_domain.py -q
~~~

The Python example models the boundary in memory. Its approval object is a simulated trusted input. A deployed service must authenticate the reviewer, bind the approval to the tenant, payload and expiry, and consume it atomically. The sample does not call a payment network.

## Distributed recovery

Store the command result, balance update and outgoing event in one transaction with a unique idempotency key. Deliver through an outbox. If a payment provider times out after submission, record an unknown outcome and query the provider using that key. Do not resubmit with a new key. Only publish settlement after confirmation. Escalate unresolved outcomes to Treasury.
