# RFP requirement map

This page maps each requirement in D26's AI Gateway RFP to the lab that demonstrates it on Solo Enterprise for agentgateway in standalone mode. A lab shows the behavior a requirement asks for on a live cluster. The written RFP response still covers the commercial, contractual and evidence items that a lab cannot show, such as SLAs, certifications and sizing models.

The requirement titles are D26's wording. Requirements that no lab covers are at the end of the page.

## A. Approved Access & Identity

| ID | Requirement | Lab |
|---|---|---|
| A1 | Single enforced front door for application and agent API traffic | [4.5](../labs/4-platform-controls/4.5-direct-provider-bypass.md) |
| A2 | Human authentication delegated to the enterprise identity provider | [4.4](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md), [4.6](../labs/4-platform-controls/4.6-admin-sign-in-and-roles.md) |
| A3 | Consumes externally issued non-human/agent identities and honours deprovisioning | [4.4](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md) |
| A4 | Short-lived, just-in-time credentials brokered from the enterprise platform | [3.5](../labs/3-tool-traffic/3.5-credential-brokering.md) |
| A5 | Context-aware RBAC/ABAC with named attribute sources, stated freshness and no product-local authority | [2.6](../labs/2-model-traffic/2.6-spend-attribution.md), [3.2](../labs/3-tool-traffic/3.2-per-agent-tool-lists.md) |
| A7 | Provider secrets: runtime retrieval, no bootstrap secret, rotation without drain | [3.5](../labs/3-tool-traffic/3.5-credential-brokering.md) |
| A9 | Bypass and shadow-AI containment (browser, network, endpoint) | [4.5](../labs/4-platform-controls/4.5-direct-provider-bypass.md) |
| A10 | End-user and agent identity preserved through the orchestrator hop; no collapse to a service principal | [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) |
| A11 | No token pass-through; audience-bound tokens; confused-deputy prevention | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) |
| A12 | Delegation chain: actor provenance, intersection of privilege, depth cap | [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) |
| A13 | Revocation and kill-switch propagation with a measured SLA and a published cache inventory | [3.6](../labs/3-tool-traffic/3.6-per-request-authorization.md), [3.7](../labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md), [4.4](../labs/4-platform-controls/4.4-revocation-and-kill-switch.md), [4.8](../labs/4-platform-controls/4.8-negative-test-pack.md) |
| A14 | Egress identity, private connectivity and per-tenant provider credential isolation | [1.2](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md) |
| A15 | Virtual credentials bound to enterprise identity, API-mintable, event-revoked | [3.5](../labs/3-tool-traffic/3.5-credential-brokering.md) |
| A16 | Cloud-native bypass prevention: identity-scoped denial, not just an FQDN allow-list | [4.5](../labs/4-platform-controls/4.5-direct-provider-bypass.md) |
| A19 | One token-exchange authority per hop across the enterprise identity estate | [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) |

## B. Policy Enforcement by Risk Tier

| ID | Requirement | Lab |
|---|---|---|
| B1 | Policy enforcement point with externalizable authorization and no local override of an external deny | [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) |
| B2 | Policy-as-code with version control and change management | [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) |
| B5 | Runtime enforcement on every request with hot policy updates | [2.2](../labs/2-model-traffic/2.2-model-on-off.md), [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) |
| B8 | Declared fail mode per enforcement dependency, chosen by the buyer per policy class | [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md); budgets have no fail-mode setting: with the database down, each replica keeps enforcing on its own count, [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md); fail-open or fail-closed decided per consumer for a gateway outage, [4.7](../labs/4-platform-controls/4.7-gateway-outage-and-bypass.md) |
| B9 | Fail closed to the most restrictive class when classification is unavailable | [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) |
| B10 | Report-only policy simulation against live traffic before enforcement | [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) |

## C. Data Protection & DLP

| ID | Requirement | Lab |
|---|---|---|
| C1 | Inline inspection point on every route, with pluggable external engines and no built-in lock-in | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |
| C2 | Sensitive-data detection natively and/or by enterprise DLP callout | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |
| C4 | Bidirectional inspection: model outputs inspected for leakage | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |
| C5 | Data residency and sovereignty enforced by refusal, including on failover | [1.2](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md), [2.3](../labs/2-model-traffic/2.3-one-api-across-providers.md) |
| C10 | Redaction applied on the write path, before first persistence — not before display | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |

## D. Runtime Safety Guardrails

| ID | Requirement | Lab |
|---|---|---|
| D1 | Prompt-injection defence, direct and indirect | [3.4](../labs/3-tool-traffic/3.4-tool-response-inspection.md), [4.8](../labs/4-platform-controls/4.8-negative-test-pack.md) |
| D3 | Deterministic rule-based guardrails at the enforcement point, not reliant on an LLM defender | [4.8](../labs/4-platform-controls/4.8-negative-test-pack.md) |
| D5 | Runtime action gating with taint-aware capability reduction | [3.4](../labs/3-tool-traffic/3.4-tool-response-inspection.md) |
| D10 | Streaming enforcement mode and the maximum leak window, in tokens | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |
| D11 | Inspect tool results, MCP resources and inter-agent messages on the return path | [3.4](../labs/3-tool-traffic/3.4-tool-response-inspection.md) |

## E. Activity, Traceability & Cost

| ID | Requirement | Lab |
|---|---|---|
| E1 | Full-fidelity logging for every interaction | [3.7](../labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md) |
| E4 | End-to-end trace across multi-step agent workflows | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) |
| E5 | Telemetry and SIEM egress in standard formats, over a named non-deprecated path | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) |
| E6 | Configurable retention and forensic drill-down/replay | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) |
| E7 | Token metering by user, application, model and provider — with declared provenance | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.5](../labs/2-model-traffic/2.5-cost-by-token-type.md), [3.7](../labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md) |
| E8 | Cost attribution and chargeback by BU and cost centre | [1.3](../labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md), [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.6](../labs/2-model-traffic/2.6-spend-attribution.md) |
| E11 | Complete billable-unit accounting across every unit class the provider actually charges | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md), [2.5](../labs/2-model-traffic/2.5-cost-by-token-type.md) |
| E12 | Pre-flight budget denial, session caps and globally consistent counters | [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) (database down: each replica enforces on its own count, so the cap can reach the limit times the replica count) |
| E15 | Invoice reconciliation and metering auditability with a contractual accuracy commitment | [2.5](../labs/2-model-traffic/2.5-cost-by-token-type.md) |

## F. Provider Abstraction & Routing

| ID | Requirement | Lab |
|---|---|---|
| F1 | Unified, standardised API endpoint abstracting providers | [1.4](../labs/1-developer-tools/1.4-openai-codex.md), [2.1](../labs/2-model-traffic/2.1-content-routing.md), [2.3](../labs/2-model-traffic/2.3-one-api-across-providers.md) |
| F2 | Multi-provider support including self-hosted and specialised services | [1.2](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md), [2.3](../labs/2-model-traffic/2.3-one-api-across-providers.md) |
| F4 | Provider health checks, automatic failover and load balancing | [2.4](../labs/2-model-traffic/2.4-provider-health.md) |
| F5 | Resilience: retries with backoff, circuit breaker, graceful degradation | [2.4](../labs/2-model-traffic/2.4-provider-health.md) |
| F6 | Sensitive-data routing constraint: force private model for regulated data | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |
| F7 | Provider feature pass-through matrix, strict mode and open-list header forwarding | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md) |
| F8 | No silent model substitution: requested-vs-served disclosure and a strict mode | [2.1](../labs/2-model-traffic/2.1-content-routing.md), [2.3](../labs/2-model-traffic/2.3-one-api-across-providers.md) |

## G. Agent & MCP Control Plane

| ID | Requirement | Lab |
|---|---|---|
| G2 | MCP admission control and runtime enforcement over an orchestrator-owned registry | [3.1](../labs/3-tool-traffic/3.1-approved-tools-only.md) |
| G4 | Tool/function authorization enforced on parsed arguments, independent of LLM reasoning | [3.2](../labs/3-tool-traffic/3.2-per-agent-tool-lists.md), [3.3](../labs/3-tool-traffic/3.3-agent-and-user-authorization.md) |
| G8 | MCP state-handle hygiene: state is never an authentication credential | [3.6](../labs/3-tool-traffic/3.6-per-request-authorization.md) |

## I. Governance, Compliance & Assurance

| ID | Requirement | Lab |
|---|---|---|
| I6 | Unregistered AI use cases refused, not merely flagged | [3.1](../labs/3-tool-traffic/3.1-approved-tools-only.md) |

## J. Platform Non-Functionals & Resilience

| ID | Requirement | Lab |
|---|---|---|
| J2 | Deploys behind the enterprise API security and secure web egress layer, with an enforced provider allow-list | [4.5](../labs/4-platform-controls/4.5-direct-provider-bypass.md) |
| J9 | Body size limits and behaviour when inspection cannot buffer the payload | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md) |
| J10 | Control-plane / data-plane split and behaviour under control-plane partition | [001, Step 10](../001-install.md#step-10-optional-two-checks-for-your-security-review): standalone mode has no control plane; the gateway keeps serving with its configuration database stopped. [4.7](../labs/4-platform-controls/4.7-gateway-outage-and-bypass.md): configuration writes fail, and a gateway pod that starts while the database is down does not serve until it is back |
| J11 | Deployment-topology capability parity, container distribution and tested upgrade path, including air-gapped degradation | [001](../001-install.md) |
| J12 | Long-lived stream duration, idle timeouts and intermediary chaining | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md) |

## K. Integration & Interoperability

| ID | Requirement | Lab |
|---|---|---|
| K8 | Open APIs, exportable configuration and demonstrable no-lock-in | [001](../001-install.md) |
| K11 | External PDP decision contract, cache staleness bound and throttle behaviour | [4.2](../labs/4-platform-controls/4.2-policies-that-fail-closed.md) |

## L. Model, Prompt & Configuration Lifecycle

| ID | Requirement | Lab |
|---|---|---|
| L1 | Model registry with enforced approval state, risk tier and permitted data classes | [2.2](../labs/2-model-traffic/2.2-model-on-off.md), [4.8](../labs/4-platform-controls/4.8-negative-test-pack.md) |
| L2 | Deterministic alias-to-version resolution; no silent provider default-version upgrade | [2.1](../labs/2-model-traffic/2.1-content-routing.md) |
| L7 | Bounded-latency rollback, canary rollout and incident freeze | [2.2](../labs/2-model-traffic/2.2-model-on-off.md) |

## M. Enforcement Topology, Boundary & Gateway Coexistence

| ID | Requirement | Lab |
|---|---|---|
| M3 | Correlation identity: one joined audit trail across gateway and orchestrator | [4.3](../labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) |
| M7 | Enforce an orchestrator-supplied step and budget assertion as a ceiling-bounded delegation | [2.7](../labs/2-model-traffic/2.7-budget-enforcement.md) |

## N. Developer Experience, Onboarding & Migration

| ID | Requirement | Lab |
|---|---|---|
| N3 | Coding-agent and IDE traffic: model discovery and per-session attribution | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), [1.2](../labs/1-developer-tools/1.2-claude-code-through-bedrock.md), [1.3](../labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md), [1.4](../labs/1-developer-tools/1.4-openai-codex.md), [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md) |
| N5 | Config-as-code with GitOps promotion, drift detection and no console-only settings | [001](../001-install.md), [2.2](../labs/2-model-traffic/2.2-model-on-off.md) |
| N9 | Exit and portability proven by a zero-code-change base-URL swap and a capability-parity matrix | [1.1](../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md), [1.4](../labs/1-developer-tools/1.4-openai-codex.md) |

## O. Gateway-Held Data: Residency, Retention & Preservation

| ID | Requirement | Lab |
|---|---|---|
| O2 | Per-route content-free retention mode with a runtime posture-assertion API | [4.1](../labs/4-platform-controls/4.1-subscriber-data-protection.md) |
| O9 | FOCUS-conformant showback export with non-destructive correction handling | [1.5](../labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md) |

## Requirements with no lab

The written RFP response answers these. Most of them are commitments, documents or measurements at production scale, which a lab cannot show.

| ID | Requirement |
|---|---|
| B11 | Segregation of duties on privileged policy change, enforced by refusal to activate |
| C3 | Enforcement actions on a detection verdict: inspect-without-mutate default, structure-preserving mutation, and a published provider-capability break list |
| C6 | RAG and knowledge-source governance honouring source-system permissions |
| C12 | Improper output handling: block render-channel and URL exfiltration |
| C13 | Provider-side statelessness and zero-retention enforced for regulated tiers |
| C14 | Vendor-embedded AI declared, default-off, individually disableable, unable to change enforcement |
| C15 | Cache isolation and write-path integrity — conditional on caching being offered |
| D2 | Jailbreak, obfuscation, encoding and multilingual attack detection |
| D4 | Layered defence: deterministic plus ML/LLM anomaly detection |
| D7 | Output moderation with semantic understanding |
| D9 | Consistent guardrail enforcement across all applications |
| D13 | Guardrail decision reproducibility, detector version capture and false-positive override |
| D14 | Guardrail efficacy as a measured operating point on buyer data, plus a bypass SLA |
| E2 | Immutable audit trail retained tamper-evident in the enterprise SIEM |
| E3 | Guardrail and policy rationale logged in a queryable, versioned form |
| E17 | Machine-readable enforcement verdict returned to the caller, with a precedence rule |
| F9 | Stateful provider endpoints: affinity, failure and audit-fidelity disclosure |
| G1 | MCP protocol-revision matrix, translation fidelity and deprecation posture |
| G3 | Agent-to-agent enforcement, capability manifests and quarantine |
| H2 | AI-specific cost and behaviour anomaly signals emitted for external detection |
| H5 | Self-monitoring, dependency-aware health, open metric export and out-of-band alerting |
| I1 | Feeds the enterprise AI inventory, and enforces a gateway-side asset registry |
| I2 | Automated compliance evidence to the AI-GRC platform, on a schema and a cadence |
| I4 | Test hooks for adversarial testing and red-teaming |
| I8 | Contractual right for D26 and its assurance vendor to red-team the gateway |
| I9 | Regulated subscriber-information use-and-disclosure records |
| I10 | PCI DSS scope containment for the gateway |
| J1 | TLS in transit, encryption at rest, network segmentation |
| J4 | Horizontal scale, stateless design, high concurrency — with measured saturation behaviour |
| J6 | Multi-region HA and DR with numeric, per-data-class RTO and RPO |
| J7 | Vendor viability and security assurance, evidenced by dated scoped artefacts |
| J8 | Added latency measured bare and with the full D26 policy chain, decomposed per hop, with a contractual SLO and per-stage fail posture |
| J14 | Capacity-planning sizing model including telemetry egress volume and truncation behaviour |
| K9 | Third-party inspection callouts executable inside the buyer's boundary |
| K10 | End-to-end private networking, SSRF containment and egress delegation |
| K12 | Multi-engine inspection chain, verdict retention and arbitration |
| K13 | Supported extension mechanism with a stable ABI, available in the proposed tier |
| L3 | Provider deprecation and end-of-life ingestion with per-application exposure reporting |
| L6 | System-prompt and instruction-template registry with a hash on every request line |
| M2 | Incumbent gateway delta: priced as a delta, not a greenfield platform |
| M4 | Federated coexistence: distribute policy to incumbent gateways, or admit you only inventory them |
| M5 | Declared end-state enforcement-point count with a disposition per incumbent |
| M6 | North-south versus east-west segregation with a separately quoted microgateway latency budget |
| N1 | API-surface conformance matrix with a reproducible conformance run |
| N2 | Framework and SDK support matrix exercised in vendor CI |
| N4 | Workspace and tenancy hierarchy with locked-versus-overridable policy inheritance |
| N6 | Self-service onboarding with tier-derived deny-by-default and a time-to-governed-inference target |
| N7 | Sandbox and deterministic replay for CI without provider spend |
| O1 | Complete inventory of every gateway-held store that can contain prompt or response content |
| O3 | Customer-managed keys per store, with the search and embedding index in scope |
| O5 | Vendor personnel access to content: default deny, streamed to the enterprise SIEM, personnel locations disclosed |
| O6 | Tenant isolation evidenced by a targeted third-party test, not asserted |
