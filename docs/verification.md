# Verification

From the source checkout, run `uv sync --locked`, then use Ruff and pytest. Ordinary tests use a labeled model double where the behavior under test is control flow. They exercise the real databases, MCP transport, permission checks and connector effects. Passing these tests does not qualify an agent for deployment.

```sh
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked pytest -q
```

The recovery test exits a separate worker process after the connector commits a ticket effect and before the control database acknowledges it. The next claim produces the same durable receipt and leaves the ticket revision unchanged. Other tests cover forbidden tool calls, self-approval, stale ticket revisions, replay integrity, cancellation, re-evaluation and rollback. A separate interoperability test discovers and calls tools using the official MCP Python client.

## Real model and browser

Use the [pinned local runtime](operator.md#local-model). Run `scripts/real_model.py` with the loopback endpoint, alias, model SHA-256 and runtime build identifier in that order. It measures MCP startup, evidence retrieval and local inference for six held-out cases per workflow, then executes all three workflows with that engine. Document results must also produce the supported extracted fields. For investigation, report raw and telemetry-checked outcomes independently.

```sh
uv run --locked python scripts/real_model.py http://127.0.0.1:8033 qwen25-6a1a2eb6d15622bf \
  6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e llama-b13171
```

The first, smaller Qwen 2.5 0.5B candidate correctly classified five of nine development cases. It often produced the first allowed ticket or investigation label, so the 1.5B local artifact was tested with a separate holdout. Model outputs and connector contents in this benchmark are synthetic. [Measured release run](real-model-darwin-arm64.json)

Install browser tooling with `npm ci` and use an existing Playwright Chromium, or set `RUNFETTLE_CHROME` to an installed Chrome executable. Set `RUNFETTLE_BROWSER_MODEL` to the JSON contents of the configured local `model.json`, and run `npm run browser`. The browser fixture creates an isolated database and performs a genuine model evaluation, two-person deployment, ticket approval, receipt and replay. It checks four rendered views against axe's WCAG A and AA rules. Desktop and mobile screenshots are reviewed separately.

## Release assets

Verify `SHA256SUMS`, then install the wheel in a clean environment using `runfettle-runtime.txt`. Run the packaged CLI and use the release source's real-model script from outside the checkout with the clean environment's Python. Then verify that the anonymous tag resolves to the commit stored in `COMMIT` and regenerate the source bundle from that tag.
