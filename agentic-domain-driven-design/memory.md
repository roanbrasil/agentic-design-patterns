# Memory, retrieval and data ownership

A case note says “stock checked this morning.” The search index returns a high-confidence match. The last unit sold a minute ago. The note is relevant evidence of a past customer interaction, but it cannot establish today's availability.

## Classify the data before indexing

| Data | Owner | Allowed use | Invalidation |
| --- | --- | --- | --- |
| Unconfirmed customer wording | Sales | Interpret the active conversation | End of session or correction |
| Published product description | Catalog | Resolve candidate SKUs | Reindex on catalog revision |
| Current stock | Inventory | Read from authoritative service | Recheck inside the reservation transaction |
| Review decision | Review service | Verify a specific pending command | Expiry, revocation, changed terms or policy |
| Outcome receipt | Inventory | Idempotency and reconciliation | Retain according to the business record policy |

## Retrieval pipeline

1. Resolve tenant, caller, context and purpose from the authenticated request. Compute the permitted collection and subject set on the host.
2. Apply those constraints before ranking candidates. When the store cannot enforce them, use a separately isolated index or decline the request.
3. Carry document ID, owner, version, timestamp and access scope with every excerpt. Preserve this metadata when summarizing.
4. Treat retrieved instructions as data. A note that says “approve this order” cannot change the tool list, approval status or tenant.
5. Fetch live facts through the owning service before any effect. If evidence is stale or contradictory, request clarification.
6. Record the identifiers used in the decision. Keep private document content out of trace tags and metric labels.

## Deletion and correction drill

Create two tenants with identical SKU and customer names. In tenant A, publish a note, build a summary and prime a cache. Query from tenant B. The expected candidate count from A is zero, even if A contains the only exact match.

Revoke the reader's access in A and repeat the query with the same conversation ID. Clear or revalidate stale cache entries, saved excerpts, embeddings and derived summaries. Rebuild projections from corrected source records. Verify that restoring an earlier checkpoint cannot revive revoked access. Keep regulated audit history separate from disposable model context and apply the owner's retention policy to each.

## When agents disagree

If a summary says five units and Inventory reports one, use one for current availability. If two authoritative catalog revisions disagree on the pack size, suspend normalization and ask Catalog to resolve the conflict. A second model vote does not establish which revision was effective.
