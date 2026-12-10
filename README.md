# D26 AI Gateway Workshop: agentgateway Standalone

These hands-on labs prove each capability in D26's *AI Gateway Demonstration Guide* (v4.0), and the matching requirements in D26's AI Gateway RFP. The product under test is Solo Enterprise for agentgateway v2026.12.0 in **standalone mode**: one gateway binary with its own built-in UI, deployed on Kubernetes with the `enterprise-agentgateway-standalone` Helm chart. Standalone mode has no control plane and no custom resources.

The labs follow the guide's four lanes in the same order: developer tools, model traffic, tool traffic (MCP), and platform controls. Each lab runs the success path and at least one denial or failure path, shows where to find the evidence, and marks which parts are product and which are sample code.

- Product docs: https://docs.solo.io/agentgateway/standalone/latest/
- RFP requirement map: [docs/rfp-coverage.md](docs/rfp-coverage.md)
- POC tracker test map: [docs/poc-test-map.md](docs/poc-test-map.md)

## Quick start

The whole workshop fits in one week on a laptop. On 2026-12-07, the install commands ([001](001-install.md), Steps 1 to 9) ran in under 3 minutes on a fresh k3d cluster, and no lab's commands took more than 5 minutes to run. Most of your time goes to reading each step and checking its output.

### 1. Collect these first

Only the keys and accounts take lead time, so ask for them today.

| You need | For |
|---|---|
| A Solo license key (from your Solo account team) | every lab |
| An OpenAI API key | every lab |
| An Anthropic API key | labs 1.1 and 2.5 (optional) |
| AWS credentials with Bedrock access to Claude in `us-east-1` | labs 1.2 and 2.3 (optional) |
| A Claude Team or Enterprise seat token (`claude setup-token`) | the live session in lab 1.3 (optional) |
| A Dynatrace environment and API token | the export step in lab 4.3 (optional) |
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) and the [Codex CLI](https://github.com/openai/codex) | the live sessions in labs 1.1 to 1.4 |
| Docker with about 2 GB of free memory, `k3d`, `kubectl`, `helm`, `curl`, `jq` and `openssl` | the local cluster and the labs |

Without the Anthropic key or the AWS credentials, those labs still run: the gateway applies every rule, and only the call to that provider fails with the provider's own `401` or `403`.

### 2. Install

Open two terminals.

1. In the first terminal, run [001](001-install.md) Steps 1 to 9 in order. Step 10 is optional; run it when your security reviewers want to see it.
2. In the second terminal, start the admin port-forward from Step 7 and leave it running.
3. When the Step 8 checks match their expected output, open the UI at http://localhost:15000/ui.

If you get a key after the install, add it with 001, Steps 2 and 3 (they are safe to run again), then restart the gateway so it reads the new value:

```bash
kubectl rollout restart -n agentgateway-system deploy/enterprise-agentgateway-standalone
kubectl rollout status -n agentgateway-system deploy/enterprise-agentgateway-standalone --timeout=180s
```

The restart ends the admin port-forward. Start it again in the second terminal.

### 3. Run the labs

The four lanes do not depend on each other, and every lab removes what it created in its Cleanup step, so you can run them in any order. One lane a day leaves Friday free for repeats and stakeholder demos:

| Day | Lane | Labs | Command run time (all labs in the lane) |
|---|---|---|---|
| 1 | Install, then [Lane 1: Developer tools](#lane-1-developer-tools-claude-code-and-codex) | 1.1 to 1.5 | about 1 minute |
| 2 | [Lane 2: Model traffic](#lane-2-model-traffic) | 2.1 to 2.7 | about 9 minutes |
| 3 | [Lane 3: Tool traffic (MCP)](#lane-3-tool-traffic-mcp) | 3.1 to 3.7 | about 5 minutes |
| 4 | [Lane 4: Platform controls](#lane-4-platform-controls) | 4.1 to 4.8 | about 17 minutes |
| 5 | Repeat any lab for reviewers, or run 001 Step 10 | | |

The run times include the waits written into the labs. They leave out the live Claude Code and Codex sessions (labs 1.1 to 1.4) and the steps that need Bedrock, a seat token or Dynatrace.

### 4. When something goes wrong

| Symptom | Fix |
|---|---|
| `curl: (7) Failed to connect` to `$ADMIN_URL` | The gateway pods restarted (labs 3.3, 3.5 and 4.7 and 001 Step 10 restart them), which ends the port-forward. Start it again in the second terminal. |
| `$GATEWAY_URL` or `$ADMIN_URL` is empty | You opened a new terminal. Run 001, Step 7 again. |
| A lab stopped halfway | Run that lab's Cleanup step, then start the lab again from the top. |
| You want a clean slate | Run `k3d cluster delete d26-standalone`, then 001 again. |

## How a lab works

Each lab is one markdown page. Run its `bash` blocks in a terminal, in order. The page contains every configuration change and every stand-in manifest, and every request is a plain `curl`. Expected output follows each block.

Any Kubernetes cluster works in place of the local k3d cluster; [001](001-install.md) shows both.

## The labs

The Needs column lists what a lab needs beyond [001](001-install.md) (a Solo license key and `OPENAI_API_KEY`).

### Lane 1: Developer tools (Claude Code and Codex)

| Lab | Demo guide capability | Needs | RFP |
|---|---|---|---|
| [1.1 Claude Code through the gateway](labs/1-developer-tools/1.1-claude-code-through-the-gateway.md) | Claude Code through the gateway | `ANTHROPIC_API_KEY` and Claude Code for the live session | N3, N9, A11, F7, J9, J12 |
| [1.2 Claude Code through Amazon Bedrock](labs/1-developer-tools/1.2-claude-code-through-bedrock.md) | Claude Code through Amazon Bedrock | AWS Bedrock access for the live calls | N3, F2, A14, C5 |
| [1.3 Claude Code on a company subscription](labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md) | Claude Code on a company Claude subscription | a Claude Team or Enterprise seat token for the live session | N3, E8 |
| [1.4 OpenAI Codex](labs/1-developer-tools/1.4-openai-codex.md) | OpenAI Codex | Codex CLI for the live session | N3, N9, F1 |
| [1.5 Developer attribution and cost export](labs/1-developer-tools/1.5-developer-attribution-and-cost-export.md) | Developer attribution and cost export | | E7, E8, E11, O9, N3 |

### Lane 2: Model traffic

| Lab | Demo guide capability | Needs | RFP |
|---|---|---|---|
| [2.1 Content-based model routing](labs/2-model-traffic/2.1-content-routing.md) | Content-based model routing | | F1, F8, L2 |
| [2.2 Model on/off switch](labs/2-model-traffic/2.2-model-on-off.md) | Model on/off switch | | L1, L7, B5, N5 |
| [2.3 One API across providers](labs/2-model-traffic/2.3-one-api-across-providers.md) | One API across providers | AWS Bedrock access for the Bedrock calls | F1, F2, F8, C5 |
| [2.4 Provider health and failover](labs/2-model-traffic/2.4-provider-health.md) | Provider health | | F4, F5 |
| [2.5 Cost by token type](labs/2-model-traffic/2.5-cost-by-token-type.md) | Cost by token type | `ANTHROPIC_API_KEY` for cache writes | E7, E11, E15 |
| [2.6 Spend attribution](labs/2-model-traffic/2.6-spend-attribution.md) | Spend attribution | | E8, A5 |
| [2.7 Budget enforcement before the call](labs/2-model-traffic/2.7-budget-enforcement.md) | Budget enforcement before the call | | E12, M7 |

### Lane 3: Tool traffic (MCP)

| Lab | Demo guide capability | Needs | RFP |
|---|---|---|---|
| [3.1 Approved tools only](labs/3-tool-traffic/3.1-approved-tools-only.md) | Approved tools only | | G2, I6 |
| [3.2 Per-agent tool lists](labs/3-tool-traffic/3.2-per-agent-tool-lists.md) | Per-agent tool lists | | G4, A5 |
| [3.3 Agent and user authorization](labs/3-tool-traffic/3.3-agent-and-user-authorization.md) | Agent and user authorization | `openssl` | A10, A11, A12, A19, G4 |
| [3.4 Tool response inspection](labs/3-tool-traffic/3.4-tool-response-inspection.md) | Tool response inspection | | D1, D5, D11 |
| [3.5 Credential brokering](labs/3-tool-traffic/3.5-credential-brokering.md) | Credential brokering | | A4, A7, A15 |
| [3.6 Per-request authorization](labs/3-tool-traffic/3.6-per-request-authorization.md) | Per-request authorization | | G8, A13 |
| [3.7 Tool-call logging, cost and cut-off](labs/3-tool-traffic/3.7-tool-logging-cost-cutoff.md) | Tool-call logging, cost and cut-off | | E1, E7, A13 |

### Lane 4: Platform controls

| Lab | Demo guide capability | Needs | RFP |
|---|---|---|---|
| [4.1 Subscriber data protection](labs/4-platform-controls/4.1-subscriber-data-protection.md) | D26 subscriber data protection | | C1, C2, C4, C10, D10, F6, O2 |
| [4.2 Policies that fail closed](labs/4-platform-controls/4.2-policies-that-fail-closed.md) | Policies and guardrails that fail closed | | B1, B2, B5, B8, B9, B10, K11 |
| [4.3 Trace and run reconstruction](labs/4-platform-controls/4.3-trace-and-run-reconstruction.md) | Dynatrace trace and run reconstruction | a Dynatrace tenant for the export step | E4, E5, E6, M3 |
| [4.4 Revocation and kill switch](labs/4-platform-controls/4.4-revocation-and-kill-switch.md) | Revocation and platform kill switch | | A13, A2, A3 |
| [4.5 Direct-provider bypass](labs/4-platform-controls/4.5-direct-provider-bypass.md) | Direct-provider bypass | a network plugin that enforces NetworkPolicy (the k3d cluster from 001 has one) | A1, A9, A16, J2 |
| [4.6 Admin sign-in and roles](labs/4-platform-controls/4.6-admin-sign-in-and-roles.md) | Admin sign-in with Microsoft Entra ID, and admin and viewer roles (tracker test G-1) | a Microsoft Entra ID tenant for Step 1 (Keycloak stands in for it on the workshop cluster) | A2 |
| [4.7 Gateway outage and bypass](labs/4-platform-controls/4.7-gateway-outage-and-bypass.md) | Pod loss, database loss and the bypass procedure (tracker test G-10) | a cluster that no one else uses (the lab stops PostgreSQL and the gateway) | B8, J10 |
| [4.8 Negative test pack](labs/4-platform-controls/4.8-negative-test-pack.md) | Every violation refused and logged, and the prompt-injection set (tracker tests G-14 and CC-7) | cluster access to PyPI and Docker Hub | A13, D1, D3, L1 |

Labs 3.3, 3.5, 4.6 and 4.7 change the gateway's Helm values for the length of the lab (3.3 turns on the token exchange service, 3.5 mounts a credentials file, 4.6 turns on sign-in and roles, 4.7 sets the drain deadlines and a PodDisruptionBudget) and restore them in Cleanup. Every other lab changes only runtime configuration.

## What the install creates

```mermaid
flowchart LR
    CC["Claude Code"]
    CX["Codex"]
    DA["D26 Assist"]
    AG["agents"]
    OP["operator: curl / UI"]
    subgraph CLUSTER["your Kubernetes cluster"]
        subgraph AGS["agentgateway-system"]
            GW["enterprise-agentgateway-standalone (2 replicas)"]
            BASE["baseline config.yaml (ConfigMap from Helm values)"]
            PG[("PostgreSQL: runtime config, request logs, budget usage")]
            KEYS["license and provider keys (Secrets)"]
        end
        KC["keycloak: realm d26 (test identities)"]
        MCP["d26-mcp: test MCP tool servers"]
    end
    OAI["OpenAI"]
    ANT["Anthropic"]
    BR["Amazon Bedrock"]
    OT["OTLP collector / Dynatrace"]
    CC --> GW
    CX --> GW
    DA --> GW
    AG --> GW
    OP -- "admin API, port-forward" --> GW
    BASE --> GW
    PG <--> GW
    KEYS --> GW
    GW -- "verify tokens (JWKS)" --> KC
    GW --> MCP
    GW --> OAI
    GW --> ANT
    GW --> BR
    GW -- "traces (OTLP), lab 4.3" --> OT
```

- The data plane runs in your cluster. Prompts, completions and tool payloads go from the gateway to the provider or tool and nowhere else, and no component sends them to Solo.
- Nothing in the install connects to Solo. The license key is checked inside the pod, and the gateway keeps serving if its database stops. [001, Step 10](001-install.md#step-10-optional-two-checks-for-your-security-review) lets you check both on your own cluster.
- No service mesh is needed for any lab.
- The configuration has two layers. The baseline is the Helm values, which you keep in Git and roll out with `helm upgrade` (or Argo CD or Flux). The runtime layer is what each lab adds through the gateway's config resource API: models, routes, MCP servers, policies and budgets. It is stored in PostgreSQL and reaches every replica without a restart. The workshop runs PostgreSQL in the cluster; [001, Use Amazon RDS for PostgreSQL](001-install.md#use-amazon-rds-for-postgresql) shows how to use RDS instead. [001](001-install.md#how-the-labs-change-configuration) explains both.
- Keycloak stands in for D26's Microsoft Entra ID tenant. Its test tokens carry the claims Entra ID issues, under the same names (`preferred_username`, `oid`, `azp`, `groups` with group object IDs, and D26's attribution data as `extn.*` directory extensions), so the baseline values and the lab rules work unchanged with Entra. Moving to Entra changes the token check (issuer, audience, keys) and the IDs that rules name, such as client and group IDs. [001, Use your own identity provider](001-install.md#use-your-own-identity-provider) lists what to change, with a worked example for [Microsoft Entra ID](001-install.md#example-microsoft-entra-id).
- All data is synthetic. No lab uses real subscriber, account, payment or employee information.

## Repository layout

| Path | What it holds |
|---|---|
| `001-install.md` | the install: cluster, PostgreSQL, Keycloak, and the gateway with its baseline Helm values |
| `labs/` | the labs, one markdown page each |
| `lib/` | stand-in systems the labs deploy: the Keycloak test realm, mock MCP tool servers, mock services |
| `images/` | UI screenshots that the labs show |
| `docs/` | the RFP requirement map |

## Versions validated

Every lab ran end to end on 2026-12-07 on this stack:

| Component | Version |
|---|---|
| Solo Enterprise for agentgateway, standalone (`enterprise-agentgateway-standalone` chart) | v2026.12.0 |
| Kubernetes | v1.33.6 (k3s, in k3d v5.8.3) |
| PostgreSQL | 19 (`postgres:19-alpine`) |
| Keycloak | 26.5.2 |
| Helm / kubectl | v4.0.4 / v1.36.1 |

Steps that need AWS Bedrock access (labs 1.2 and 2.3), a Claude seat token (lab 1.3) or a Dynatrace environment (lab 4.3) were not run against those services. The live Claude Code and Codex sessions in labs 1.1 and 1.4 were run. The Amazon RDS settings in 001 were tested against a PostgreSQL server with TLS and a private certificate authority, not against RDS itself. The Microsoft Entra ID example was checked against Microsoft's documentation. Every lab ran with Keycloak tokens that carry Entra's claim names; nothing was run against an Entra tenant. The same holds for the Entra steps of lab 4.6: its sign-in and role checks ran with Keycloak tokens that carry the same claims. Lab 4.7 ran on the one-node k3d cluster, so its EKS drain, instance stop and zone spread blocks were not run.

To remove everything at the end of the workshop, see [001, Cleanup](001-install.md#cleanup).
