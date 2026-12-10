# Sample MCP tool systems

## What it is

Three small MCP servers that stand in for D26's tool systems, all in namespace `d26-mcp`:

| System | Tools |
|---|---|
| `ticketing` | `ticket_read`, `ticket_create` |
| `crm` | `customer_lookup` |
| `billing` | `invoice_read` |

Each system runs the same Python script (`mcp_server.py`, standard library only) with a different `SYSTEM` and `TOOLS`. The script logs one line per request it receives (`<system> <- <method>`), so a lab can show whether the gateway contacted it. It is workshop sample code, not part of the product.

Each Service carries the label `example.com/mcp=system`, which marks the three systems that the approved list of Labs 3.1 and 3.2 covers. The gateway does not discover Services by label: it reaches a server only through an MCP target that a lab writes with the runtime configuration API, for example `{"name": "ticketing", "endpoint": "/tools/mcp", "mcp": {"host": "http://ticketing.d26-mcp.svc.cluster.local:8080/mcp"}}`. The ConfigMap `mcp-server` has a fixed name, so labs can add more servers that mount the same script: `unknown` (Lab 3.1), `email` (Lab 3.4) and `crm-secure` (Lab 3.5, which refuses a request without one of the keys in `ACCEPT_KEYS` and logs an 8-character SHA-256 fingerprint of the key it receives).

Apply and remove it from the workshop root:

```bash
kubectl apply -k lib/mcp-systems/
kubectl delete -k lib/mcp-systems/ --ignore-not-found
```

This directory does not hold the gateway configuration for these servers (MCP targets and policies). Each lab writes its own and deletes it in Cleanup.

## Used by

- [Lab 3.1: Approved Tools Only](../../labs/3-tool-traffic/3.1-approved-tools-only.md)
- [Lab 3.2: Per-Agent Tool Lists](../../labs/3-tool-traffic/3.2-per-agent-tool-lists.md)
- [Lab 3.3: Agent and User Authorization](../../labs/3-tool-traffic/3.3-agent-and-user-authorization.md)
- [Lab 3.4: Tool Response Inspection](../../labs/3-tool-traffic/3.4-tool-response-inspection.md)
- [Lab 3.5: Credential Brokering](../../labs/3-tool-traffic/3.5-credential-brokering.md)
- [Lab 3.6: Per-Request Authorization](../../labs/3-tool-traffic/3.6-per-request-authorization.md)
- [Lab 3.7: Tool-Call Logging, Cost and Cut-Off](../../labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md)
- [Lab 4.3: Trace and Run Reconstruction](../../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md)
