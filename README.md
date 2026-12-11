# Runfettle

Runfettle is a local control plane for deploying task-specific agents, reviewing proposed actions and tracing the resulting tool calls. Agent versions pin their workflow, tool permissions, instruction and execution budgets. A separate reviewer can release a version after its local regression evaluation passes.

The included workflows classify and extract fields from document text, investigate shipment and stock signals, and propose service-ticket routing. A ticket stays unchanged until a reviewer approves its exact proposed category and connector revision.

![Runfettle approval review with a pinned ticket revision](docs/images/approval.png)

Start with the [operator guide](docs/operator.md). See [architecture](docs/architecture.md), the [simulated implementation engagement](docs/engagement.md), [security](SECURITY.md) and [verification](docs/verification.md).
