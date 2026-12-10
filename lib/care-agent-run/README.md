# care-agent-run

## What it is

`agent.py` is a three-step D26 care-agent run through the gateway, all in one W3C trace. It is workshop sample code (Python standard library only), not part of the product, and it sends no customer data.

Every request carries `traceparent: 00-<trace-id>-<new span id>-01`, as an OpenTelemetry-instrumented agent sends it, so the gateway records every step under the same trace ID. The agent sends a `traceparent` but exports no spans of its own.

| Step | What | Where |
|---|---|---|
| 1 | model `d26-triage` classifies a customer ticket | `/v1/chat/completions` (the LLM API) |
| 2 | MCP `initialize`, `tools/list`, `ticket_create` (allowed), then `customer_export`, which the gateway refuses | `/trace-mcp` (an MCP endpoint written at runtime as `mcp.target` `/trace-mcp:ticketing`) |
| 3 | model `d26-triage` drafts the reply to the customer | `/v1/chat/completions` |

It prints one line per request: the step, what it did, the HTTP status, and the answer, tool result or refusal. It reads the gateway address from `GATEWAY_URL` (001, Step 7):

```bash
python3 lib/care-agent-run/agent.py "$RUN" "$CARE_AGENT_TOKEN"
```

## Used by

- [Lab 4.3: Trace and Run Reconstruction](../../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md)
