# Lab 1 · Reserve the last four units

You have five blue items, two competing orders and a reviewer. Decide what the customer can safely be told at each step. Run this lab from the repository root with Python 3.11. The demo uses a temporary SQLite file, no network and no model credentials.

~~~bash
python3 samples/python/domain/inventory.py
~~~

Expected output:

~~~text
review_required
reserved
replayed
Remaining units 1
Pending events [('StockReserved.v1',)]
~~~

## Follow the transaction

1. The host resolves the principal as acme / order-assistant. The proposed command is Reserve(cart-42, blue, 4). Four units exceed the automatic limit of two. There is no approval, so the first attempt leaves five units available.
2. A simulated trusted reviewer approves exactly four units. Inventory checks the request identity, reviewer, expiry and policy version. The conditional update changes the available count to one.
3. In the same transaction, Inventory inserts a reservation receipt and a pending event. Committing all three writes together makes an interrupted delivery recoverable.
4. The client loses the reply and replays the same request. Inventory returns the recorded outcome without another debit. It checks current policy before reading a previous receipt. A suspended caller cannot retrieve one through this operation.

## Run the failure drills

Install pytest in your local development environment, then run:

~~~bash
cd samples/python
python3 -m pytest tests/test_inventory_domain.py -v
~~~

| Experiment | How the test creates the failure | Observable outcome |
| --- | --- | --- |
| Concurrent writers | Independent database connections attempt four units each | One reserved, one unavailable, one unit left |
| Lost reply | Reopen the database and resend after approval expiry | One receipt and one pending event |
| Changed terms | Reuse the request ID with a new quantity | Conflict without changing stock |
| Wrong tenant | Reuse the same request ID in a different tenant | Two independent stock pools and receipts |
| Broken outbox | A SQLite trigger aborts event insertion | No debit, receipt or event survives |
| Suspended agent | Submit a previously valid review after suspension | Denied before mutation |

The test deliberately uses a file, not isolated in-memory connections. SQLite serializes writers with BEGIN IMMEDIATE. Validate isolation and contention again against your deployment database.

## Extend the lab

Implement ReleaseReservation as a separate command with an idempotency key. Require the original reservation to belong to the authenticated tenant. Only release an active hold. Insert StockReleased.v1 with the compensating update. Try delivering the command twice and racing it against shipment. Exactly one of release or shipment should commit.

The sample stops at a durable local outbox. Reviewer authentication, role lookup, tenant enforcement at the database layer, publication, compensation and a distributed deployment remain implementation exercises.

Continue to [policy replay](evaluation-lab.md).
