# Simulated implementation engagement

A regional service organization wants a small agent pilot without granting automatic ticket permissions to a language model. The service desk owns routing, the distribution analyst owns stock and delivery signals, accounts payable owns document formats, and enterprise engineering owns the runtime. The included data and names are synthetic. There is no external customer adoption claim.

## Discovery

Identify source object IDs, revision semantics and authorization boundaries. Determine which ticket fields can change, who can approve them, what must remain read-only, and how to reconcile ambiguous writes. Inventory analysts should define typed count and lateness inputs and measurable alert thresholds. Ask accounts payable which extracted fields are mandatory and when ambiguous text should be reviewed. Review hardware budgets, ownership of local files and which staff can verify a deployment.

## Pilot

1. Start a loopback model and install the control plane. Provision separate author, requester and reviewer identities. Load a representative authorized dataset through the canonical connector format.
2. Register one read-only document version and one investigation version. Evaluate using held-out examples reflecting the local records. Check invalid output, missing evidence and deadlines.
3. Register a ticket version scoped to routing. Enable the write tool only after verifying the separate approval and versioned ticket update. Inject a process stop after service delivery and inspect the exact persisted effect receipt.
4. Document on-call ownership for a stuck worker, model outage, uncertain receipt, expired approval, or unavailable alert. Exercise rollback from a newer test version and verify that earlier action history remains intelligible.
5. Assign backup ownership, recovery checks and privacy rules. Train the reviewer to inspect the source record, approved category, revision, action digest and actor history before approving work.

The initial acceptance criteria are complete evidence for every assessed run, zero unauthorized writes in the pilot tests, and one connector effect per approved effect ID after recovery. Measure operator time, quality and resource consumption with authorized pilot data. The synthetic holdout measures only this repository's supported categories and schema.
