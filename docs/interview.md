# Engineering walkthrough

## 30 seconds

Runfettle deploys tightly permissioned local agents. A version declares its instructions, approved tools and budgets. The control plane records execution stages, requires a separate reviewer for a ticket write, and can recover a committed effect after the worker crashes.

## Two minutes

Register a ticket routing version, evaluate it against labeled inputs, then use a different login to approve deployment. As an operator, queue TCK-304. Inspect the ticket revision and model proposal. Approve the exact proposed route as a separate reviewer. Open the effect receipt and offline replay. Explain how the effect digest and connector transaction prevent a retry from updating the ticket twice. Show how rollback changes the active version without rewriting previously saved receipts.

| Question | Grounded answer |
| --- | --- |
| How does the model propose an action? | It provides a schema-constrained classification. For tickets the platform builds a typed action using the pinned input key and revision. |
| Why constrain the MCP client? | Registration and explicit tool permissions decide what code can execute. External text and labels cannot select arbitrary commands or addresses. |
| Where are checkpoints persisted? | SQLite stores phase, lease, attempts, budget, proposal, approval and trace. The connector stores effect and receipt together. |
| What if the process crashes after dispatch? | The new worker retries the same operation identity after the claim expires. The connector returns the earlier receipt. |
| Can a requester approve their own action? | Role permission and a different actor name are both checked before the decision transaction. |
| What qualifies a version for deployment? | Its most recent evaluation matches the active model and dataset and passes all required cases. A reviewer authorizes activation. |
| How are executions bounded? | Each stage reserves a tool call or output token budget before dispatch. The run deadline, lease and attempt counter bound repeated work. |
| Why is rollback scoped to future runs? | Each queued run is bound to an immutable version. Existing external effects belong to an operator-confirmed history. |
| How does investigation handle conflicting AI output? | Typed count and lateness evidence provides a deterministic check. The trace retains both original and verified classification. |
| What are the deployment limits? | One trusted local installation, a constrained connector and a locally trusted inference service. Additional integration needs its own authorization and idempotency design. |

Study [worker.py](../src/runfettle/worker.py), [control.py](../src/runfettle/control.py), [connector.py](../src/runfettle/connector.py) and [evaluation.py](../src/runfettle/evaluation.py). Reproduce the performance evidence and crash recovery tests before citing them.

## Résumé material

- Implemented durable agent execution with versioned evaluations, reviewer-gated release and rollback, and persisted tool/effect receipts across worker interruption.
- Integrated a native schema-constrained language model and MCP connectors for document text, stock and supply investigation, and reviewed ticket routing.
