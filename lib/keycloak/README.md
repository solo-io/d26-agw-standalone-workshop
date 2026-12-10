# Keycloak realm `d26`

An in-cluster Keycloak that stands in for D26's identity provider. Its one realm, `d26`, issues every token the workshop uses: two developers, three care reps, an application, two agents and a wrong-audience caller. [001](../../001-install.md), Step 5, deploys it.

**Test realm only.** Every user's password equals the username. Client secrets are fixed strings (`<client>-secret`). The Keycloak admin login is `admin` / `admin123`. Keycloak runs `start-dev` with an in-memory database, so a pod restart re-imports the realm and resets any disabled user or rotated key.

## Files

- `kustomization.yaml`, `namespace.yaml`, `keycloak-deployment.yaml`: Keycloak 26.5.2 Deployment and Services in namespace `keycloak`: `keycloak` (port 8080, in-cluster) and `keycloak-external` (LoadBalancer, port 9080, the labs' `KEYCLOAK_URL`). The issuer is fixed to the in-cluster URL, so the gateway trusts a token fetched from your shell. Kustomize generates the realm ConfigMap from `d26-realm.json` with a content hash, so a realm change restarts Keycloak.
- `d26-realm.json`: users, groups, clients and mappers.

```bash
kubectl apply -k lib/keycloak/
kubectl rollout status deploy/keycloak -n keycloak --timeout=300s
```

Issuer: `http://keycloak.keycloak.svc.cluster.local:8080/realms/d26`
JWKS: `http://keycloak.keycloak.svc.cluster.local:8080/realms/d26/protocol/openid-connect/certs`

The `lib/keycloak/` in the broader [fe-enterprise-agentgateway-workshop](https://github.com/solo-io/fe-enterprise-agentgateway-workshop) uses the same namespace and Service name, so a cluster can hold only one of the two Keycloak stacks.

## Identities

| Identity | Kind | Client to sign in through | `extn.businessUnit` | `extn.team` | `extn.costCenter` | `extn.useCase` |
|---|---|---|---|---|---|---|
| `priya` | developer (Claude Code, Codex) | `claude-code` | `streaming-platform` | `player-apps` | `CC-5110` | `coding-assistant` |
| `marcus` | developer (Claude Code, Codex) | `claude-code` | `streaming-platform` | `recommendations` | `CC-5120` | `coding-assistant` |
| `alice` | care rep with tool access, group `care-tier2`, `extn.dataClass: regulated` | `d26-assist` or `care-agent` | `customer-care` | `care-tier2` | `CC-4410` | `ticket-triage` |
| `dave` | contractor with no tool access, group `contractors` | `d26-assist` or `care-agent` | `customer-care` | `contractors` | `CC-4490` | `ticket-triage` |
| `nina` | executive support rep, group `exec-support` (the model-routing override rule reads it) | `d26-assist` | `customer-care` | `exec-support` | `CC-4420` | `exec-escalations` |

| Client | Kind | Token carries |
|---|---|---|
| `claude-code` | public, PKCE (redirect `http://localhost:*`) and password grant | `aud: ai-gateway`, `azp: claude-code` |
| `d26-assist` | confidential application client | `aud: ai-gateway`, `azp: d26-assist` |
| `care-agent` | confidential agent client (tools: email, ticketing, account lookup) | `aud: ai-gateway` and `ticketing-mcp`, `may_act.sub: ca5e0a9e-7c0d-4e11-9a6b-000000000001` (its own service-account user) |
| `billing-agent` | confidential agent client (tools: `get_billing_profile`, `apply_credit`) | `aud: ai-gateway`, `azp: billing-agent` |
| `other-service` | wrong audience | `aud: other-service` only |
| `ticketing-mcp` | the second-hop audience for the STS | no grants |
| `agw-client` | STS token exchange client | |

User tokens carry `preferred_username`, `oid`, `groups`, the four attribution claims and, for `alice` only, `extn.dataClass`. The claim names are the ones Microsoft Entra ID v2.0 access tokens use, so the gateway's rules work unchanged with Entra:

| Claim | Mapper in scope `ai-identity` | Entra ID equivalent |
|---|---|---|
| `preferred_username` | the username | the user principal name |
| `oid` | the user's ID | the user's object ID |
| `groups` | group membership, short names; each group is named after a fixed object ID | security group object IDs (groups claim) |
| `extn.businessUnit`, `extn.team`, `extn.costCenter`, `extn.useCase`, `extn.dataClass` | user attributes `business_unit`, `team`, `cost_center`, `use_case`, `data_class`; the claim names escape the dot (`extn\.team`) so Keycloak does not nest them | directory extensions, issued as optional claims |

| Group | Object ID (group name in the realm) |
|---|---|
| `care-tier2` | `3b6f2c1e-9d4a-4c7b-8e21-5a0f6d9c4e17` |
| `contractors` | `7c2e9a40-1f5b-4d8e-a6c3-2b9e0f4d7a61` |
| `exec-support` | `e41d8b29-6a7c-4f03-9b5e-8d2c1a7f0e93` |
 A client's own token (client credentials) carries none of the user claims; the application or agent is `azp`. Only the realm administrator sets these values, and a caller cannot change them without breaking the signature. Access tokens live 900 seconds (the `codex` client: 3600).

The `care-agent` tokens name the care agent's own service-account user in `may_act` (`sub: ca5e0a9e-7c0d-4e11-9a6b-000000000001`, `iss`: the realm issuer). The realm fixes that user's ID (`service-account-care-agent`), so the claim matches the `sub` of the care agent's client-credentials token. The STS ([Lab 3.3](../../labs/3-tool-traffic/3.3-agent-and-user-authorization.md)) accepts a delegation only when the actor token matches that claim, so the `billing-agent` token cannot act for these users.

## Getting tokens

A person's token (password grant, test realm only; the password equals the username):

```bash
export ALICE_TOKEN=$(curl -s "$KEYCLOAK_URL/realms/d26/protocol/openid-connect/token" \
  -d grant_type=password -d client_id=d26-assist -d client_secret=d26-assist-secret \
  -d username=alice -d password=alice | jq -r .access_token)
```

An application's or agent's own token (client credentials):

```bash
export BILLING_AGENT_TOKEN=$(curl -s "$KEYCLOAK_URL/realms/d26/protocol/openid-connect/token" \
  -d grant_type=client_credentials -d client_id=billing-agent -d client_secret=billing-agent-secret | jq -r .access_token)
```

After a restart, Keycloak has new signing keys. Policies that read the JWKS URL pick them up when their key cache refreshes. Mint new tokens after a restart.

## Used by

- [001: Install](../../001-install.md), Step 5
- every lab: each gets its tokens from this realm
