# Architecture

A SQLite control database stores immutable agent versions, evaluated releases, execution stages and audit events. A separate connector database holds business records and effect receipts. The browser service and worker share the control database. The worker launches the bundled MCP connector on demand and talks to a separately managed llama.cpp instance on loopback. No model-generated commands, URLs or tool definitions enter the dispatch path.

## Stage and effect semantics

The worker atomically claims a stage under a lease and reserves the output tokens or tool call before dispatch. Read stages pin a bounded evidence object and its connector revision. Inference produces a schema-constrained label, which is checked against the workflow vocabulary. The document workflow then extracts supported references, quantities and exact minor-unit amounts from the evidence. The investigation workflow checks the model's classification against typed stock counts and shipment lateness. If both exception conditions apply, a supported model label can prioritize one. Raw and checked classifications are recorded.

A ticket version with routing permission creates an immutable proposed action. Its effect ID binds the execution, ticket key, route and source revision. A separate reviewer must authorize that ID. The connector compares the ticket revision, applies the change, and records a result under the same effect ID in one transaction. A replay after uncertain delivery returns that result. A different execution requesting an unchanged route records a no-op receipt without incrementing the ticket revision.

Lease recovery can repeat a read or an inference call within the recorded attempt and budget limits. Those steps have no external write effects. An interrupted connector call can be retried with the same effect identity. If a dispatch cannot be safely confirmed within the remaining attempt or deadline, the worker records an uncertain outcome. Browser cancellation prevents new stages. It leaves an already dispatched write for effect receipt reconciliation.

## Release and replay

Evaluation runs use a separate dataset and read-only tool calls. The deployment gate binds the selected version to the most recent passing dataset and model fingerprint. A separate reviewer records deployment or reapproval. Rollback selects an earlier approved configuration. Runs pin their selected version; the active pointer can move without reinterpreting earlier evidence.

Trace replay validates the ordering of recorded evidence, prediction, approval and connector result. The export includes an integrity digest for accidental changes during transport. Access to the private datastores includes the ability to alter records and digests, so use restricted files and protected backups.

## Design alternatives

A distributed durable workflow engine adds scheduler and infrastructure requirements. A single-node program can use short SQLite claims, append history and store an effect receipt in the service that owns the ticket. An open-ended tool planner would add uncertainty and increase the permission surface. A typed per-workflow plan leaves model classification flexible inside a bounded, inspectable execution path.

The implementation uses a single organization per installation. Its first release supports document text, structured inventory or delivery signals, and tickets in the local connector. It does not process PDF page images or integrate a third-party ticket vendor directly. See [the connector contract](operator.md#connector-and-recovery).
