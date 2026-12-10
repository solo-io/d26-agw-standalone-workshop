# POC tracker map

This page maps each test in D26's POC master tracker to the section of this workshop that shows it on Solo Enterprise for agentgateway in standalone mode. Put the lab in the tracker's **Solo – guide section used** column.

A lab shows how to set the behavior up and how to measure it on a workshop cluster. D26 still runs each test in its own environment, with its own identities, data and load, and records what it measured. Where a test depends only on D26's environment (its VPC, its users, its baselines), the table says so and names the lab that has the setup, if one does.

Lab names in **bold** are the guide sections for the nine critical tests.

## Platform and Security (core tests)

| Test | Solo guide section | Notes |
|---|---|---|
| G-1 Enterprise sign-in (SSO) | **[4.6 Admin sign-in and roles](../labs/4-platform-controls/4.6-admin-sign-in-and-roles.md)** | Microsoft Entra ID sign-in to the UI, with Entra groups mapped to the admin and viewer roles. A user in no mapped group is refused. |
| G-2 User and service keys; offboarding | [4.4 Revocation and kill switch](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md), Step 2 | A disabled identity is refused on its next call, before its token expires. |
| G-3 Internal API exposed as MCP | none yet | |
| G-4 Per-user tool access | **[3.2 Per-agent tool lists](../labs/3-tool-traffic/3.2-per-agent-tool-lists.md)**, [3.3 Agent and user authorization](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md), [3.6 Per-request authorization](../labs/3-tool-traffic/3.6-per-request-authorization.md) | Different tool lists per caller; refused calls logged. |
| G-5 Large tool catalogue | none yet | |
| G-6 Routing and failover | [2.4 Provider health and failover](../labs/2-model-traffic/2.4-provider-health.md), [2.3 One API across providers](../labs/2-model-traffic/2.3-one-api-across-providers.md), Step 5 | Requested and served model are both recorded (2.3, Step 5). |
| G-7 Budgets, rate limits and cost accuracy | [2.7 Budget enforcement](../labs/2-model-traffic/2.7-budget-enforcement.md), [2.5 Cost by token type](../labs/2-model-traffic/2.5-cost-by-token-type.md), [1.5 Developer attribution and cost export](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md) | Cost accuracy against provider billing is measured in D26's environment. |
| G-8 Feature pass-through | [1.1 Claude Code through the gateway](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), Steps 2 and 3; [2.5](../labs/2-model-traffic/2.5-cost-by-token-type.md) for prompt caching | |
| G-9 Logging, export and audit trail | **[3.7 Tool-call logging](../labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md)**, [4.3 Trace and run reconstruction](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md), [4.6 Admin sign-in and roles](../labs/4-platform-controls/4.6-admin-sign-in-and-roles.md), Step 7 | The access log records each change made through the signed-in UI or the management API with the user and group (4.6, Step 7). |
| G-10 Node loss, database loss and bypass | **[4.7 Gateway outage and bypass](../labs/4-platform-controls/4.7-gateway-outage-and-bypass.md)** | Standalone mode has no control plane. Its configuration database (PostgreSQL) is the dependency to stop. The bypass is a procedure for each consumer, with the fail mode decided per consumer. |
| G-11 Input and output guardrails | [4.1 Subscriber data protection](../labs/4-platform-controls/4.1-subscriber-data-protection.md), [4.2 Policies that fail closed](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) | 4.1 includes a streamed answer. |
| G-12 Log hygiene | **[4.1 Subscriber data protection](../labs/4-platform-controls/4.1-subscriber-data-protection.md)**, [3.5 Credential brokering](../labs/3-tool-traffic/3.5-credential-brokering.md) | Seeded values and keys do not reach logs or the request log database. |
| G-13 Kill switch | **[4.4 Revocation and kill switch](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md)**, [3.7](../labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md), [2.2](../labs/2-model-traffic/2.2-model-on-off.md) | A stop is one config resource API call; 4.4 times it on every replica. |
| G-14 Negative test pack | **[4.8 Negative test pack](../labs/4-platform-controls/4.8-negative-test-pack.md)** | Eight deterministic cases, each blocked and logged with the user and the reason, and ten prompt injections sent directly and through a tool result. |

## Project A

| Test | Solo guide section | Notes |
|---|---|---|
| HGR-0 Credential and billing decision | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md) (gateway key), [1.3 Claude Code on a company subscription](../labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md) (Claude login) | Both options, run on Solo. |
| HGR-1 Claude CLI through the gateway | **[1.1 Claude Code through the gateway](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md)**, [1.2 Claude Code through Amazon Bedrock](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md) | 1.1, Step 2 shows the headers that reach Anthropic. |
| HGR-2 Long stages | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), Step 3 | Every idle timeout in front of the gateway must exceed the longest pause. |
| HGR-3 Prompt caching and cost per run | [2.5 Cost by token type](../labs/2-model-traffic/2.5-cost-by-token-type.md) | |
| HGR-4 Bedrock upstream | [1.2](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md) | |
| HGR-5 Run attribution and budgets | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) | |
| HGR-6 Stage MCP servers | [3.2](../labs/3-tool-traffic/3.2-per-agent-tool-lists.md), [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) | |
| HGR-7 Spend feed | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), Step 3 | CSV export. |
| HGR-C1 Network path and auth | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), Step 1; [4.4](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md) | |
| HGR-C2 Config-only cutover | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), [4.7](../labs/4-platform-controls/4.7-gateway-outage-and-bypass.md) | |
| HGR-C3 End-user identity | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.6 Spend attribution](../labs/2-model-traffic/2.6-spend-attribution.md) | |
| HGR-C5 Limits and isolation | [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) | |
| HGR-C6 Latency overhead | D26 environment | |

## Project B

| Test | Solo guide section | Notes |
|---|---|---|
| DIVA-1 Private connectivity | **D26 environment**; [4.5 Direct-provider bypass](../labs/4-platform-controls/4.5-direct-provider-bypass.md) and [1.2](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md) for the egress and Bedrock pieces | VPC flow logs in D26's AWS account. |
| DIVA-2 Titan embeddings | none yet | |
| DIVA-3 Ingestion isolation | [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) | |
| DIVA-4 Per-question tracing | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) | |
| DIVA-5 Employee and use-case attribution | [2.6](../labs/2-model-traffic/2.6-spend-attribution.md) | |
| DIVA-6 Audit alignment | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) | Join on the W3C trace ID. |
| DIVA-7 Guardrails on internal content | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) for setup; D26 environment for the 500-question run | |
| DIVA-C1, C4, C6 | D26 environment | |
| DIVA-C2 Config-only cutover | [2.3](../labs/2-model-traffic/2.3-one-api-across-providers.md), [4.7](../labs/4-platform-controls/4.7-gateway-outage-and-bypass.md) | |

## Project C

| Test | Solo guide section | Notes |
|---|---|---|
| AIQ-1 Multi-provider routing | [2.3](../labs/2-model-traffic/2.3-one-api-across-providers.md), [2.1 Content-based model routing](../labs/2-model-traffic/2.1-content-routing.md) | |
| AIQ-2 Structured outputs | none yet | |
| AIQ-3 Retries and failover | [2.4](../labs/2-model-traffic/2.4-provider-health.md) | |
| AIQ-4 Batch isolation | [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) | |
| AIQ-5 Project C knowledge as MCP | [3.2](../labs/3-tool-traffic/3.2-per-agent-tool-lists.md) for per-caller filtering | |
| AIQ-6 Usage dashboard feed | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md) | |
| AIQ-C1, C2, C6 | D26 environment | |
| AIQ-C3 End-user identity | [2.6](../labs/2-model-traffic/2.6-spend-attribution.md) | |
| AIQ-C8 Telemetry fields and cost centre | [2.6](../labs/2-model-traffic/2.6-spend-attribution.md), [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md) | |

## Copilot Studio

| Test | Solo guide section | Notes |
|---|---|---|
| CPS-0 Prerequisites | D26 environment | |
| CPS-1 MCP onboarding | none yet | |
| CPS-2 Auth mode | [001, Example: Microsoft Entra ID](../001-install.md#example-microsoft-entra-id) | |
| CPS-3 Calls run as the chatting employee | [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) | |
| CPS-4 Model routing (conditional) | none yet | |
| CPS-5 Conversation correlation | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) | |
| CPS-C1, C2 | D26 environment | |

## Claude Code (developer rollout)

| Test | Solo guide section | Notes |
|---|---|---|
| CC-1 Sessions routed with no feature loss | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), [1.4 OpenAI Codex](../labs/1-developer-tools/1.4-openai-codex.md) | The two cohorts run in D26's environment. |
| CC-2 Gateway route enforced | [4.5](../labs/4-platform-controls/4.5-direct-provider-bypass.md) | |
| CC-3 Per-request telemetry and accuracy | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.5](../labs/2-model-traffic/2.5-cost-by-token-type.md) | |
| CC-4 Usage tagged by licence tier | [1.3](../labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md), [2.6](../labs/2-model-traffic/2.6-spend-attribution.md) | |
| CC-5 Claude Code vs Claude chat usage | D26 environment | Claude chat in a browser does not pass through an API gateway. |
| CC-6 Project-level usage and cost | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.6](../labs/2-model-traffic/2.6-spend-attribution.md) | |
| CC-7 Approved-model list enforced | [4.8](../labs/4-platform-controls/4.8-negative-test-pack.md), Steps 3 and 5 | A per-model rule refuses the model to callers outside a group and hides it from their `/v1/models`. A virtual key's `allowedModels` does the same per key. |
| CC-8 Developer offboarding | [4.4](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md) | |
| CC-9 Secrets in prompts detected | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) | |
| CC-10 Cost controls | [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) | |
