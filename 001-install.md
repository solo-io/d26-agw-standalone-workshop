# Install Solo Enterprise for agentgateway Standalone for the D26 Workshop

Every lab in this workshop runs on one install: Solo Enterprise for agentgateway in standalone mode, deployed on Kubernetes with its Helm chart, a PostgreSQL database for runtime configuration and request logs, and a Keycloak identity provider with D26 test identities. This lab installs all of it and checks that it works.

## Pre-requisites
- A Kubernetes cluster. 4 vCPU and 8 GB free is enough for every lab. Step 1 creates a local one if you have none.
- `kubectl`, `helm` (v3.8+), `curl` and `jq`
- A Solo license key for agentgateway (`SOLO_TRIAL_LICENSE_KEY`) and an OpenAI API key (`OPENAI_API_KEY`)
- Optional: an Anthropic API key (labs 1.1 and 2.5), and AWS credentials for Amazon Bedrock (labs 1.2 and 2.3)

## Lab Objectives
- Deploy PostgreSQL and Keycloak with the D26 test realm
- Install the standalone gateway with the `enterprise-agentgateway-standalone` Helm chart, with its identity, attribution and logging settings
- Learn how the labs change configuration at runtime through the config resource API
- Get a token for a D26 test user and send a request through the gateway

## Docs
- [Install with Helm](https://docs.solo.io/agentgateway/standalone/latest/documentation/setup/install/helm/)
- [Configuration storage](https://docs.solo.io/agentgateway/standalone/latest/documentation/setup/storage/)
- [Manage config resources](https://docs.solo.io/agentgateway/standalone/latest/documentation/operations/config-resources/)
- [Launch the UI](https://docs.solo.io/agentgateway/standalone/latest/documentation/setup/ui/launch-ui/)

## What gets installed

| Component | Namespace | What it does in the labs |
|---|---|---|
| Solo Enterprise for agentgateway v2026.12.0, standalone chart (2 proxy replicas, LoadBalancer Service on port 80) | `agentgateway-system` | the gateway every lab sends traffic through, and its built-in UI |
| PostgreSQL | `agentgateway-system` | holds the resources that labs add at runtime, request logs, and budget usage |
| Keycloak, realm `d26` | `keycloak` | issues every token the labs use |

Standalone mode has no control plane and no custom resources. The proxy reads one configuration file. The Helm chart renders that file from your values into a ConfigMap.

## How the labs change configuration

The configuration has two layers:

- **The baseline** is the Helm values in Step 6. It holds what every lab needs: the gateway port, the license, the Keycloak token check, the attribution attributes and the access log fields. You change it only with `helm upgrade`.
- **The runtime layer** is what each lab adds and removes: models, routes, MCP servers, policies and budgets. A lab sends them to the gateway's config resource API with `curl`. The gateway stores them in PostgreSQL and merges them over the baseline. Every replica reads the same database, so a change reaches all of them without a restart.

```mermaid
flowchart LR
    H["Helm values (baseline)"] -->|"helm upgrade"| CM["ConfigMap config.yaml (read-only)"]
    L["lab: curl PUT /api/config/resources/..."] -->|"admin port 15000"| API["config resource API"]
    API --> PG[("PostgreSQL")]
    CM --> GW1["gateway replica 1"]
    CM --> GW2["gateway replica 2"]
    PG --> GW1
    PG --> GW2
```

A runtime write cannot change a resource that the baseline owns. It gets `409 ... conflicts with file-owned resource`. That is why the baseline holds only shared settings, and each lab names its own resources and removes them in its cleanup step.

The UI uses the same API, so anything a lab adds with `curl` also shows up in the UI, and the other way round.

### Test identities

Every person's password is their username (test realm only). Every client secret is `<client>-secret`.

| Identity | Kind | Signs in through | Business unit | Team | Cost center |
|---|---|---|---|---|---|
| `priya` | developer | `claude-code`, `codex` | streaming-platform | player-apps | CC-5110 |
| `marcus` | developer | `claude-code`, `codex` | streaming-platform | recommendations | CC-5120 |
| `alice` | care rep with tool access, handles regulated data | `d26-assist`, `care-agent` | customer-care | care-tier2 | CC-4410 |
| `dave` | contractor, no tool access | `d26-assist`, `care-agent` | customer-care | contractors | CC-4490 |
| `nina` | executive support (group `exec-support`) | `d26-assist`, `care-agent` | customer-care | exec-support | CC-4420 |
| `d26-assist` | application (client credentials) | | | | |
| `care-agent`, `billing-agent` | two agents with different tool access | | | | |
| `other-service` | a service whose tokens are issued for a different audience | | | | |

Attribution (business unit, team, cost center, use case) comes from claims in the signed token. A caller cannot change them.

The test tokens carry the claims that Microsoft Entra ID v2.0 access tokens carry, under the same names. The Step 6 baseline and the lab rules read only those names, so they work unchanged with D26's Entra tenant. Only the values differ:

| Claim | In the test tokens | From Entra ID |
|---|---|---|
| `preferred_username` | the username, such as `alice` | the user principal name, such as `alice@example.com` |
| `oid` | the Keycloak user ID | the user's object ID |
| `azp` | the client name, such as `d26-assist` | the caller's application (client) ID |
| `groups` | group object IDs; the test realm fixes them, for example `exec-support` is `e41d8b29-6a7c-4f03-9b5e-8d2c1a7f0e93` | security group object IDs |
| `extn.businessUnit`, `extn.team`, `extn.costCenter`, `extn.useCase`, `extn.dataClass` | set on each user in the test realm | directory extensions, issued as optional claims (see [Use your own identity provider](#use-your-own-identity-provider)) |
| `may_act` | `care-agent` tokens only, for lab 3.3 | not issued by default; lab 3.3's delegation needs it added |

A claim name with a dot in it is read with brackets in CEL: `jwt["extn.team"]`, not `jwt.extn.team`.

## Step 1: Get a cluster

Skip this step if you already have a cluster and your `kubectl` context points at it.

For a local cluster, use [k3d](https://k3d.io). This maps the gateway to `localhost:28080` and Keycloak to `localhost:28081`:

<!-- skip-test -->
```bash
k3d cluster create d26-standalone --agents 1 \
  --k3s-arg "--disable=traefik@server:0" \
  -p "28080:80@loadbalancer" \
  -p "28081:9080@loadbalancer" \
  --wait
```

## Step 2: Set your keys

```bash
export SOLO_TRIAL_LICENSE_KEY=$SOLO_TRIAL_LICENSE_KEY
export OPENAI_API_KEY=$OPENAI_API_KEY

# optional: Claude through the gateway (labs 1.1 and 2.5)
export ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY

# optional: Claude on Amazon Bedrock (labs 1.2 and 2.3)
export AWS_ACCESS_KEY_ID=$AWS_ACCESS_KEY_ID
export AWS_SECRET_ACCESS_KEY=$AWS_SECRET_ACCESS_KEY
export AWS_SESSION_TOKEN=$AWS_SESSION_TOKEN
```

## Step 3: Create the namespace and secrets

```bash
kubectl create namespace agentgateway-system --dry-run=client -oyaml | kubectl apply -f -
```

The license key. The chart has no license value, so the gateway reads the key from a file that Step 6 mounts from this Secret:

```bash
kubectl create secret generic agentgateway-license -n agentgateway-system \
--from-literal=license-key="$SOLO_TRIAL_LICENSE_KEY" \
--dry-run=client -oyaml | kubectl apply -f -
```

The provider keys. The gateway reads them two ways: as environment variables, for models that reference `$OPENAI_API_KEY`, and as files under `/etc/agentgateway/keys`, for routes that the labs add at runtime. If you have no Anthropic key or AWS credentials, those entries get a placeholder value. The models that use them still load, so the gateway's own rules work in every lab. Only the call to the provider fails, with the provider's `401` or `403`.

```bash
kubectl create secret generic llm-provider-keys -n agentgateway-system \
--from-literal=OPENAI_API_KEY="$OPENAI_API_KEY" \
--from-literal=ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-not-set}" \
--from-literal=AWS_ACCESS_KEY_ID="${AWS_ACCESS_KEY_ID:-not-set}" \
--from-literal=AWS_SECRET_ACCESS_KEY="${AWS_SECRET_ACCESS_KEY:-not-set}" \
${AWS_SESSION_TOKEN:+--from-literal=AWS_SESSION_TOKEN="$AWS_SESSION_TOKEN"} \
--dry-run=client -oyaml | kubectl apply -f -
```

The database credentials. PostgreSQL and the gateway read the same Secret. This is a test password: use only letters and numbers, because it becomes part of a connection URL.

```bash
kubectl create secret generic agentgateway-postgres -n agentgateway-system \
--from-literal=POSTGRES_USER=agw \
--from-literal=POSTGRES_PASSWORD=password \
--from-literal=POSTGRES_DB=agw \
--dry-run=client -oyaml | kubectl apply -f -
```

## Step 4: Deploy PostgreSQL

The chart does not install a database. This single test instance keeps its data on a PersistentVolumeClaim, so runtime configuration and request logs survive a restart. In production, use a managed PostgreSQL service or an operator that handles backups and failover.

```bash
kubectl apply -n agentgateway-system -f - <<'EOF'
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: postgres-data
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
spec:
  replicas: 1
  strategy:
    type: Recreate
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:19-alpine
        envFrom:
        - secretRef:
            name: agentgateway-postgres
        env:
        - name: PGDATA
          value: /var/lib/postgresql/data/pgdata
        ports:
        - containerPort: 5432
        readinessProbe:
          exec:
            command: ["sh", "-c", "pg_isready -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\""]
          periodSeconds: 5
        volumeMounts:
        - name: data
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: postgres-data
---
apiVersion: v1
kind: Service
metadata:
  name: postgres
spec:
  selector:
    app: postgres
  ports:
  - port: 5432
    targetPort: 5432
EOF
kubectl rollout status -n agentgateway-system deploy/postgres --timeout=180s
```

## Step 5: Deploy Keycloak

The realm `d26` holds the users, groups, clients and claim mappers in the identities table above. It is in [`lib/keycloak/d26-realm.json`](lib/keycloak/d26-realm.json); Keycloak imports it on start.

Deploy Keycloak before the gateway. The gateway fetches Keycloak's signing keys when it loads its configuration.

```bash
kubectl apply -k lib/keycloak/
kubectl rollout status -n keycloak deploy/keycloak --timeout=300s
```

## Step 6: Install the gateway

The Helm values hold the whole baseline. Each block is explained after the command.

```bash
helm upgrade -i enterprise-agentgateway-standalone \
  oci://us-docker.pkg.dev/solo-public/enterprise-agentgateway/charts/enterprise-agentgateway-standalone \
  --namespace agentgateway-system \
  --version v2026.12.0 \
  -f - <<'EOF'
replicaCount: 2

# Runtime configuration, request logs and budget usage go to PostgreSQL.
# The chart turns this into config.storage.mode: hybrid.
mode: database
database:
  postgres:
    url: postgres://agw:${POSTGRES_PASSWORD}@postgres.agentgateway-system.svc.cluster.local:5432/agw

extraEnv:
- name: POSTGRES_PASSWORD
  valueFrom:
    secretKeyRef: {name: agentgateway-postgres, key: POSTGRES_PASSWORD}
- name: OPENAI_API_KEY
  valueFrom:
    secretKeyRef: {name: llm-provider-keys, key: OPENAI_API_KEY}
- name: ANTHROPIC_API_KEY
  valueFrom:
    secretKeyRef: {name: llm-provider-keys, key: ANTHROPIC_API_KEY}
- name: AWS_ACCESS_KEY_ID
  valueFrom:
    secretKeyRef: {name: llm-provider-keys, key: AWS_ACCESS_KEY_ID}
- name: AWS_SECRET_ACCESS_KEY
  valueFrom:
    secretKeyRef: {name: llm-provider-keys, key: AWS_SECRET_ACCESS_KEY}
- name: AWS_SESSION_TOKEN
  valueFrom:
    secretKeyRef: {name: llm-provider-keys, key: AWS_SESSION_TOKEN, optional: true}

extraVolumes:
- name: license
  secret:
    secretName: agentgateway-license
- name: provider-keys
  secret:
    secretName: llm-provider-keys
extraVolumeMounts:
- name: license
  mountPath: /etc/agentgateway/license
  readOnly: true
- name: provider-keys
  mountPath: /etc/agentgateway/keys
  readOnly: true

config:
  config:
    license:
      key:
        file: /etc/agentgateway/license/license-key
    logging:
      format: json
    # Attribution. Each attribute is read from the verified token, never from a request
    # header, so a caller cannot choose the team or cost center its spend lands on.
    # Every request log record and every budget can use these names. The claim names
    # are the ones Microsoft Entra ID issues: D26's attribution data comes from
    # directory extensions (extn.*), and groups holds group object IDs. The admin
    # console's roles read a user's groups from the group attribute, so keep it on the
    # groups claim.
    standardAttributes:
      user: coalesce(jwt.preferred_username, jwt.oid, jwt.sub, apiKey.user, apiKey.name)
      group: default(jwt.groups, [])
      businessUnit: default(jwt["extn.businessUnit"], "")
      team: default(jwt["extn.team"], "")
      costCenter: default(jwt["extn.costCenter"], "")
      useCase: default(jwt["extn.useCase"], "")
      application: default(jwt.azp, "")

  gateways:
    default:
      port: 4000

  llm:
    policies:
      # Verify tokens from the d26 realm issued for the audience ai-gateway.
      # Permissive: a request with no token, or a token that fails the check, is not
      # rejected here. It just has no claims. Labs that need a hard identity check add
      # their own rule.
      jwtAuth:
        mode: permissive
        issuer: http://keycloak.keycloak.svc.cluster.local:8080/realms/d26
        audiences: [ai-gateway]
        jwks:
          url: http://keycloak.keycloak.svc.cluster.local:8080/realms/d26/protocol/openid-connect/certs
    providers: []
    models: []
    virtualModels: []

  mcp:
    gateways: [default]
    targets: []

  # One access log record per request, on stdout as JSON. LLM requests also go to the
  # request_logs table in PostgreSQL. No field reads a prompt, a completion or a tool payload.
  frontendPolicies:
    accessLog:
      add:
        jwt.sub: jwt.sub
        jwt.azp: jwt.azp
        jwt.act.sub: jwt.act.sub
        mcp.tool: mcp.tool.name
        mcp.target: mcp.tool.target
        mcp.session: mcp.sessionId
EOF
kubectl rollout status -n agentgateway-system deploy/enterprise-agentgateway-standalone --timeout=180s
```

| Values block | What it does |
|---|---|
| `mode`, `database` | Stores runtime configuration, request logs and budget usage in PostgreSQL. The `${POSTGRES_PASSWORD}` reference keeps the password out of the ConfigMap. |
| `extraEnv`, `extraVolumes` | Mount the license key and the provider keys from Secrets. Models read keys from environment variables. Routes added at runtime read them from files, because the gateway does not expand `$VARIABLES` in resources stored in the database. |
| `config.config.standardAttributes` | The attribution attributes. `user` and `group` fill the `agentgateway.user` and `agentgateway.group` fields. The others appear in every log record as `agentgateway.team`, `agentgateway.costCenter` and so on, and budgets can select on them (labs 2.6 and 2.7). |
| `config.llm.policies.jwtAuth` | The Keycloak token check for model traffic. Later rules read the claims as `jwt.*`. |
| `config.llm`, `config.mcp` | Empty sections, so that labs and the UI can add models and MCP servers at runtime. |
| `config.frontendPolicies.accessLog` | Adds identity and tool fields to each access log record. Token counts, cost by token type and the attribution attributes are logged without any extra setting. |

## Step 7: Set the addresses for the labs

Every lab sends requests to `$GATEWAY_URL`, gets tokens from `$KEYCLOAK_URL`, and changes configuration through `$ADMIN_URL`.

The admin API serves the config resource API and the UI. It listens on `localhost:15000` inside each gateway pod and has no authentication, so reach it with a port-forward and never expose it. Run this in a second terminal and leave it running:

<!-- skip-test -->
```bash
kubectl port-forward -n agentgateway-system deploy/enterprise-agentgateway-standalone 15000:15000
```

On the local k3d cluster from Step 1:

```bash
export GATEWAY_URL=http://localhost:28080
export KEYCLOAK_URL=http://localhost:28081
export ADMIN_URL=http://localhost:15000
```

On any other cluster, use the LoadBalancer addresses:

<!-- skip-test -->
```bash
export GATEWAY_IP=$(kubectl get svc -n agentgateway-system enterprise-agentgateway-standalone -o jsonpath='{.status.loadBalancer.ingress[0].ip}{.status.loadBalancer.ingress[0].hostname}')
export KEYCLOAK_IP=$(kubectl get svc -n keycloak keycloak-external -o jsonpath='{.status.loadBalancer.ingress[0].ip}{.status.loadBalancer.ingress[0].hostname}')
export GATEWAY_URL=http://$GATEWAY_IP
export KEYCLOAK_URL=http://$KEYCLOAK_IP:9080
export ADMIN_URL=http://localhost:15000
```

If your LoadBalancer addresses are not reachable from your shell, port-forward those too, each in its own terminal, and use the k3d values above:

<!-- skip-test -->
```bash
kubectl port-forward -n agentgateway-system svc/enterprise-agentgateway-standalone 28080:80
kubectl port-forward -n keycloak svc/keycloak-external 28081:9080
```

If you open a new terminal, run this step again.

## Step 8: Check the install

Check the gateway pods and the runtime state. The license is checked inside the pod, `hybrid` means runtime writes go to PostgreSQL, and `synchronized` means the gateway loaded the configuration without errors:

<!-- test-wait 5 -->
```bash
kubectl get pods -n agentgateway-system
curl -s $ADMIN_URL/api/runtime | jq '{license, configStoreMode: .ui.configStoreMode, configReload}'
```

<!-- test
last_has '"state": "running"'
last_has '"configStoreMode": "hybrid"'
last_has '"synchronized": true'
-->

Expected output:

```text
NAME                                                  READY   STATUS    RESTARTS   AGE
enterprise-agentgateway-standalone-6b7d9c8f6d-4xkqp   1/1     Running   0          1m
enterprise-agentgateway-standalone-6b7d9c8f6d-v2q8n   1/1     Running   0          1m
postgres-5cf44b97d9-fb7gq                             1/1     Running   0          3m
{
  "license": {
    "state": "running",
    "product": "agentgateway",
    "expiresAt": "…"
  },
  "configStoreMode": "hybrid",
  "configReload": {
    "synchronized": true,
    "lastError": null
  }
}
```

List the configuration resources. Right after the install, every resource comes from the Helm values (`source: file`). The resources that labs add show `source: database`:

```bash
curl -s $ADMIN_URL/api/config/resources | jq -c '.resources[] | {kind, id, source}'
```

<!-- test
last_has '"kind":"llm.policy","id":"jwtAuth","source":"file"'
last_lacks '"source":"database"'
-->

Expected output:

```json
{"kind":"llm.policy","id":"jwtAuth","source":"file"}
{"kind":"mcp.settings","id":"default","source":"file"}
{"kind":"traffic.gateway","id":"default","source":"file"}
{"kind":"frontend.policy","id":"accessLog","source":"file"}
```

Get a token for `alice`, signed in through the D26 Assist application. The test realm allows a password grant, so `curl` can get the token. A real application signs the user in through the browser.

```bash
export ALICE_TOKEN=$(curl -s "$KEYCLOAK_URL/realms/d26/protocol/openid-connect/token" \
  -d grant_type=password -d client_id=d26-assist -d client_secret=d26-assist-secret \
  -d username=alice -d password=alice | jq -r .access_token)
```

Read its claims. The middle part of a JWT is base64url-encoded JSON:

```bash
echo "$ALICE_TOKEN" | jq -R 'split(".")[1] | gsub("-";"+") | gsub("_";"/") | @base64d | fromjson | {iss, azp, preferred_username, groups, "extn.businessUnit", "extn.team", "extn.costCenter"}'
```

<!-- test
last_has '"azp": "d26-assist"'
last_has '"extn.costCenter": "CC-4410"'
last_has 'keycloak.keycloak.svc.cluster.local:8080/realms/d26'
-->

Expected output:

```json
{
  "iss": "http://keycloak.keycloak.svc.cluster.local:8080/realms/d26",
  "azp": "d26-assist",
  "preferred_username": "alice",
  "groups": [
    "3b6f2c1e-9d4a-4c7b-8e21-5a0f6d9c4e17"
  ],
  "extn.businessUnit": "customer-care",
  "extn.team": "care-tier2",
  "extn.costCenter": "CC-4410"
}
```

You fetched the token from outside the cluster, but its issuer is the in-cluster Keycloak address, which is the issuer the gateway trusts.

The gateway has no models yet, so a request for one returns `404`:

```bash
curl -s "$GATEWAY_URL/v1/chat/completions" \
  -H "Authorization: Bearer $ALICE_TOKEN" \
  -H "content-type: application/json" \
  -d '{"model": "gpt-5.4-nano", "messages": [{"role": "user", "content": "Say hello."}]}'
```

<!-- test
last_has 'model_not_found'
-->

Expected output:

```json
{"error":{"message":"Model not found","type":"invalid_request_error","code":"model_not_found"}}
```

## Step 9: Open the UI

With the admin port-forward from Step 7 running, open http://localhost:15000/ui. **Home** shows the models, MCP servers and gateways. The **LLM** pages hold **Logs**, **Analytics**, **Budgets** and **Virtual API Keys**. Later labs point you to them.

![agentgateway UI Home: the LLM, MCP and Traffic sections of the gateway](images/ui/ui-home.png)

The UI on the admin port is for this workshop. In production, serve the UI on its own gateway port and protect it with OIDC; see [Secure the UI](https://docs.solo.io/agentgateway/standalone/latest/documentation/setup/ui/secure-ui/).

## Step 10 (optional): Two checks for your security review

Two questions come up in every security review of an AI gateway: does the product need to reach its vendor, and does traffic stop if its configuration store goes down. You can check both on your own cluster in a few minutes.

**Check 1: the gateway needs no internet access to start.** Limit the gateway's outbound traffic to private address ranges, so it can reach Keycloak and PostgreSQL but nothing on the internet. The policy works only on a cluster that enforces `NetworkPolicy` (k3s does; on EKS, turn on network policy support in the Amazon VPC CNI add-on), and the probe below shows whether yours does.

```bash
kubectl apply -f - <<'EOF'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: gateway-no-internet
  namespace: agentgateway-system
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: enterprise-agentgateway-standalone
  policyTypes: [Egress]
  egress:
    - to:
        - ipBlock: {cidr: 10.0.0.0/8}
        - ipBlock: {cidr: 172.16.0.0/12}
        - ipBlock: {cidr: 192.168.0.0/16}
EOF
sleep 10
```

Start a short-lived pod with the gateway's label, so the same policy applies to it. It waits a few seconds for the policy to reach it, then tries the internet and Keycloak:

```bash
kubectl run egress-probe -n agentgateway-system --image=curlimages/curl:8.11.1 \
  --labels=app.kubernetes.io/name=enterprise-agentgateway-standalone --restart=Never --command -- sh -c '
    sleep 5
    curl -s -m 8 -o /dev/null https://api.openai.com && echo "internet: reachable" || echo "internet: blocked"
    curl -s -m 5 -o /dev/null http://keycloak.keycloak.svc.cluster.local:8080/realms/d26 && echo "keycloak: reachable" || echo "keycloak: blocked"'
kubectl wait -n agentgateway-system pod/egress-probe --for=jsonpath='{.status.phase}'=Succeeded --timeout=90s >/dev/null
kubectl logs -n agentgateway-system egress-probe
kubectl delete pod -n agentgateway-system egress-probe
```

<!-- test
last_has 'internet: blocked'
last_has 'keycloak: reachable'
-->

Expected output:

```text
pod/egress-probe created
internet: blocked
keycloak: reachable
pod "egress-probe" deleted from agentgateway-system namespace
```

If the `internet:` line says `reachable`, your cluster does not enforce `NetworkPolicy`, and the rest of this check proves nothing. Now restart the gateway behind that policy, so it starts with no internet access, and read its license state:

```bash
kubectl rollout restart -n agentgateway-system deploy/enterprise-agentgateway-standalone
kubectl rollout status -n agentgateway-system deploy/enterprise-agentgateway-standalone --timeout=180s
```

The restart ended your admin port-forward. Start it again in its terminal (Step 7), then:

<!-- test-wait 10 -->
```bash
curl -s $ADMIN_URL/api/runtime | jq -c .license
```

<!-- test
last_has '"state":"running"'
-->

Expected output (the date depends on your key):

```json
{"state":"running","product":"agentgateway","expiresAt":"…"}
```

The license is checked inside the pod. Nothing in the install calls Solo. Remove the network policy:

```bash
kubectl delete networkpolicy -n agentgateway-system gateway-no-internet --ignore-not-found
```

**Check 2: the gateway keeps serving when its database stops.** Add a model for the check and confirm that it answers:

```bash
curl -s -X PUT $ADMIN_URL/api/config/resources/llm.model \
  -H 'content-type: application/json' --data-binary @- <<'EOF' | jq -c '.resources[] | {kind, id, result}'
{"resources": [{"value": {
  "name": "check-nano",
  "provider": "openAI",
  "params": {"model": "gpt-5.4-nano", "apiKey": "$OPENAI_API_KEY"}
}}]}
EOF
sleep 3
curl -s -o /dev/null -w 'HTTP %{http_code}\n' "$GATEWAY_URL/v1/chat/completions" \
  -H "content-type: application/json" \
  -d '{"model": "check-nano", "max_completion_tokens": 20, "messages": [{"role": "user", "content": "Say hello."}]}'
```

<!-- test
last_has '"id":"check-nano","result":"created"'
last_has 'HTTP 200'
-->

Expected output:

```text
{"kind":"llm.model","id":"check-nano","result":"created"}
HTTP 200
```

Stop PostgreSQL, then send 20 requests:

```bash
kubectl scale -n agentgateway-system deploy/postgres --replicas=0
kubectl wait -n agentgateway-system --for=delete pod -l app=postgres --timeout=90s
for i in $(seq 1 20); do
  curl -s -o /dev/null -w '%{http_code} ' "$GATEWAY_URL/v1/chat/completions" \
    -H "content-type: application/json" \
    -d '{"model": "check-nano", "max_completion_tokens": 20, "messages": [{"role": "user", "content": "Say hello."}]}'
done; echo
```

<!-- test
last_has '200 200 200'
last_lacks '(^| )[45][0-9][0-9] '
-->

Expected output:

```text
200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200
```

The gateway keeps serving with the configuration it has loaded. Runtime changes fail until the database is back. Request log records that the gateway cannot write within 30 seconds are dropped, and budget usage writes fail too. A gateway pod that starts while the database is down does not serve: it exits and restarts until the database is back. [Lab 4.7](labs/4-platform-controls/4.7-gateway-outage-and-bypass.md) measures all of this. Start the database again and remove the check's model:

```bash
kubectl scale -n agentgateway-system deploy/postgres --replicas=1
kubectl rollout status -n agentgateway-system deploy/postgres --timeout=180s
sleep 10
curl -s -X DELETE $ADMIN_URL/api/config/resources/llm.model/check-nano
```

<!-- test
last_has 'deleted successfully'
-->

## Production options

The install above is built for the workshop. Two parts of it are stand-ins that you replace when the gateway stays in service: the test PostgreSQL from Step 4, and Keycloak from Step 5.

The last option, [Lower the gateway pod's MTU](#lower-the-gateway-pods-mtu), is a network fix that you need only when a path to a provider drops large packets.

### Use Amazon RDS for PostgreSQL

The gateway works with any PostgreSQL that it can reach, including Amazon RDS for PostgreSQL. RDS then holds the runtime configuration, the request logs and the budget usage, with backups and failover managed by AWS.

Keep the in-cluster database from Step 4 for the workshop itself. Six labs read it with `kubectl exec deploy/postgres`, and Step 10 and lab 2.7 stop it on purpose to show what happens during an outage.

To install on RDS instead:

1. Create an RDS for PostgreSQL instance that the cluster's nodes can reach on port 5432: in the cluster's VPC or a peered one, with a security group that admits the nodes. Create the database `agw` and a user `agw` that can create tables. See [Creating and connecting to a PostgreSQL DB instance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_GettingStarted.CreatingConnecting.PostgreSQL.html).
2. In Step 3, create the `agentgateway-postgres` Secret with that user's password. The password becomes part of a URL, so use only letters and numbers.
3. Skip Step 4.
4. Load the RDS certificate bundle into a ConfigMap. RDS server certificates are signed by Amazon's RDS certificate authorities, so the gateway needs this bundle to verify them ([Using SSL/TLS to encrypt a connection to a DB instance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html)):

   <!-- skip-test -->
   ```bash
   curl -sSo global-bundle.pem https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
   kubectl create configmap rds-ca -n agentgateway-system --from-file=global-bundle.pem
   ```

5. In the Step 6 values, change the database URL to your RDS endpoint, and mount the bundle next to the license and provider keys:

   ```yaml
   database:
     postgres:
       url: postgres://agw:${POSTGRES_PASSWORD}@<your-rds-endpoint>:5432/agw?sslmode=verify-full&sslrootcert=/etc/agentgateway/db-ca/global-bundle.pem

   extraVolumes:
   # the license and provider-keys volumes from Step 6, then:
   - name: db-ca
     configMap:
       name: rds-ca

   extraVolumeMounts:
   # the license and provider-keys mounts from Step 6, then:
   - name: db-ca
     mountPath: /etc/agentgateway/db-ca
     readOnly: true
   ```

   `sslmode=verify-full` encrypts the connection and checks the server's certificate and host name against the bundle. Without `sslmode`, the gateway encrypts the connection when the server offers TLS but does not verify the certificate. For the other URL options, see [Database](https://docs.solo.io/agentgateway/standalone/latest/documentation/setup/database/#postgres-tls).

6. Run Steps 5 to 9 as written. The Step 8 checks show `"configStoreMode": "hybrid"` when the gateway can use RDS.

In the labs, run the `psql` queries from a host that can reach RDS instead of through `kubectl exec deploy/postgres`, and skip the steps that scale `deploy/postgres` to zero.

### Use your own identity provider

Keycloak stands in for D26's identity provider. The gateway checks tokens from any OIDC provider the same way: it compares the token's issuer and audience with its settings, and verifies the signature with the provider's published keys (JWKS). Nothing on the gateway is specific to Keycloak.

To use your provider:

1. Register the gateway as an API in your provider, with an audience for it (the workshop uses `ai-gateway`). Register a client for each application and agent that calls the gateway. The labs use `d26-assist`, `care-agent`, `billing-agent`, `claude-code` and `codex`.
2. In the Step 6 values, set `issuer`, `audiences` and `jwks.url` in `config.llm.policies.jwtAuth` to your provider's values. The labs set the same three values in their own `jwtAuth` policies; change them there too.
3. The baseline and the labs read the claim names that Microsoft Entra ID issues. With Entra ID, follow the example below. With another provider, have it put these claims in the access token, or change the expressions in `config.standardAttributes` (Step 6) and in the lab rules to read the claims it already issues:

   | Claim | What the gateway uses it for |
   |---|---|
   | `preferred_username` (else `oid`, then `sub`) | the person, in logs, budgets and authorization rules |
   | `azp` | the calling application or agent |
   | `extn.businessUnit`, `extn.team`, `extn.costCenter`, `extn.useCase` | spend attribution and budgets |
   | `groups` | the executive-support rules in labs 2.1 and 4.8, and the admin console's roles in lab 4.6 |
   | `extn.dataClass` | the regulated-data rules in lab 4.1 |
   | `may_act`, `act` | delegation from a person to an agent in lab 3.3 |

   [`lib/keycloak/README.md`](lib/keycloak/README.md) shows how the test realm issues each claim.

Each provider publishes its issuer and keys in its OpenID configuration, at `<issuer>/.well-known/openid-configuration` (the `issuer` and `jwks_uri` fields). These pages show the values and the app registration for common providers:

| Provider | Issuer | JWKS URL | Guide |
|---|---|---|---|
| Microsoft Entra ID | `https://login.microsoftonline.com/<tenant-id>/v2.0` | `https://login.microsoftonline.com/<tenant-id>/discovery/v2.0/keys` | [Microsoft Entra ID](https://docs.solo.io/agentgateway/standalone/latest/integrations/auth/entra/) |
| Okta | `https://<your-org>.okta.com/oauth2/default` (or your authorization server) | `<issuer>/v1/keys` | [Okta](https://docs.solo.io/agentgateway/standalone/latest/integrations/auth/okta/) |
| Auth0 | `https://<your-tenant>.auth0.com/` | `https://<your-tenant>.auth0.com/.well-known/jwks.json` | [Auth0](https://docs.solo.io/agentgateway/standalone/latest/integrations/auth/auth0/) |
| Keycloak | `https://<host>/realms/<realm>` | `<issuer>/protocol/openid-connect/certs` | [Keycloak](https://docs.solo.io/agentgateway/standalone/latest/integrations/auth/keycloak/) |
| Any other OIDC provider | from its OpenID configuration | `jwks_uri` from its OpenID configuration | [JWT authentication](https://docs.solo.io/agentgateway/standalone/latest/documentation/configuration/security/authentication/jwt-authn/) |

The provider guides set up authentication for MCP servers, but the issuer, JWKS URL and app registration are the same for model traffic. For Entra ID, use the v1 issuer `https://sts.windows.net/<tenant-id>/` if your app registration issues v1 access tokens. The full list of provider guides is at [Authentication integrations](https://docs.solo.io/agentgateway/standalone/latest/integrations/auth/).

#### Example: Microsoft Entra ID

This example assumes Entra ID v2.0 access tokens. The workshop's test tokens already use Entra's claim names ([Test identities](#test-identities)), so the attribution attributes in Step 6 stay as they are. You change the token check, add D26's attribution data to Entra, and put Entra's IDs in the lab rules that name a caller.

1. **Register the gateway as an API.** Create an app registration for the gateway, for example `D26 AI Gateway`. Under **Expose an API**, set the Application ID URI (the default is `api://<gateway-client-id>`). In its **Manifest**, set `"requestedAccessTokenVersion": 2`; with the default (`null`), Entra issues v1.0 access tokens, which have a different issuer and no `azp` ([app manifest](https://learn.microsoft.com/en-us/entra/identity-platform/reference-app-manifest)).
2. **Control who gets tokens.** Add [app roles](https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps) to the gateway's registration, such as one for applications and agents that may call models, and assign them. Then turn on **Assignment required** for the gateway's enterprise application ([restrict to a set of users](https://learn.microsoft.com/en-us/entra/identity-platform/howto-restrict-your-app-to-a-set-of-users)). Without it, Entra issues app-only tokens without a `roles` claim to any application in the tenant that asks ([client credentials flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow)).
3. **Register each caller.** Give D26 Assist, the care agent, the billing agent, Claude Code and Codex an app registration each. Grant each one the gateway's app role (for client credentials) or a delegated scope (for user sign-in). A client that signs users in requests the `profile` scope too, so that the token carries `preferred_username`. Note each caller's Application (client) ID.
4. **Add D26's attribution data.** Entra has no team, business unit, cost center, use case or data class for a user. Create them as [directory extensions](https://learn.microsoft.com/en-us/entra/identity-platform/schema-extensions) on the gateway's app registration, for example `team`, `businessUnit`, `costCenter`, `useCase` and `dataClass`, set them on each user, and add them as access-token [optional claims](https://learn.microsoft.com/en-us/entra/identity-platform/optional-claims) on the gateway's registration. Entra puts each one in the token as `extn.<name>`, such as `extn.team`, which is the name the baseline and the labs read. Use exactly these five names.
5. **Set the gateway's values.** In the Step 6 values, change only `jwtAuth`:

   ```yaml
   config:
     llm:
       policies:
         jwtAuth:
           mode: permissive
           issuer: https://login.microsoftonline.com/<tenant-id>/v2.0
           audiences: [<gateway-client-id>, api://<gateway-client-id>]
           jwks:
             url: https://login.microsoftonline.com/<tenant-id>/discovery/v2.0/keys
   ```

   A v2.0 token's `aud` is the gateway's client ID; the `api://` form covers tokens that name the Application ID URI.

   Leave `config.standardAttributes` as Step 6 sets it. Until the directory extensions from item 4 exist, `team`, `costCenter`, `businessUnit` and `useCase` are empty, and nothing else breaks. Keep `group` on the `groups` claim: the admin console's roles read a user's groups from it, so a `group` that reads anything else (such as a team name) means no Entra group ever matches a role, and every signed-in user loses access once roles are enforced. [Lab 4.6](labs/4-platform-controls/4.6-admin-sign-in-and-roles.md) sets up sign-in and roles with Entra groups.

6. **Change the lab rules that name identities:**

   | The labs read | With Entra ID | Change |
   |---|---|---|
   | `jwt.azp == "d26-assist"` (a client name) | `azp` is the caller's Application (client) ID | Put each caller's client ID in place of its name. |
   | `jwt.preferred_username`, `jwt.sub` for a person | `preferred_username` can change, and Microsoft says not to use it for authorization; `sub` differs for each application | Keep `preferred_username` for attribution and logs. In authorization rules, name people by `jwt.oid`, which is the same in every application. |
   | the `exec-support` group's object ID, `e41d8b29-6a7c-4f03-9b5e-8d2c1a7f0e93` (labs 2.1 and 4.8), and the admin groups in lab 4.6 | `groups` holds the object IDs of the user's security groups, once the gateway's registration adds the groups claim (**Token configuration** > **Add groups claim** > **Security groups**, access token) | Put your group's object ID in place of the workshop's. A user in more than 200 groups gets no `groups` claim; lab 4.6 covers that case. |
   | `may_act` (lab 3.3) | not issued by default | Add it with an optional claim or a claims-mapping policy, and point the STS validators at Entra's JWKS ([STS delegation](https://docs.solo.io/agentgateway/standalone/latest/documentation/configuration/security/backend-authn/token-exchange/sts/delegation/)). |

7. **Check a token.** Get an app-only token for one of the callers and read the claims the gateway uses:

   <!-- skip-test -->
   ```bash
   export ENTRA_TENANT_ID=<tenant-id>
   export GATEWAY_CLIENT_ID=<gateway-client-id>
   export CALLER_CLIENT_ID=<caller-client-id>
   export CALLER_CLIENT_SECRET=<caller-client-secret>
   curl -s "https://login.microsoftonline.com/$ENTRA_TENANT_ID/oauth2/v2.0/token" \
     -d grant_type=client_credentials \
     -d client_id="$CALLER_CLIENT_ID" -d client_secret="$CALLER_CLIENT_SECRET" \
     -d scope="api://$GATEWAY_CLIENT_ID/.default" \
     | jq -r .access_token \
     | jq -cR 'split(".")[1] | gsub("-";"+") | gsub("_";"/") | @base64d | fromjson | {ver, iss, aud, azp, roles}'
   ```

   Check that `ver` is `2.0`, `iss` and `aud` match the `jwtAuth` values, `azp` is the caller's client ID, and `roles` holds the app role you assigned.

For MCP clients that sign users in through the gateway, see the [Microsoft Entra ID](https://docs.solo.io/agentgateway/standalone/latest/integrations/auth/entra/) guide. Its `entra` provider handles the OAuth steps that Entra does differently from the MCP specification.

### Lower the gateway pod's MTU

Use this when a provider's TLS connection from the gateway hangs. Some network paths drop packets of the standard size (1500 bytes) and don't send back the message that tells the sender to use smaller packets. The connection starts, but the provider's first large reply, its certificate, never arrives. In `curl -v` from the gateway pod, the output stops after `Client hello`.

An init container sets the pod's network interface to an MTU of 1200 before the gateway starts. The gateway then announces a smaller TCP segment size, so the provider sends smaller packets. The setting is part of the Deployment, so every gateway pod gets it, including pods that restart or are rescheduled. It covers only the gateway pods. To fix the path for every workload, lower the MTU in your cluster's network plugin instead.

The init container runs as root with the `NET_ADMIN` capability, and only while the pod starts. If the `agentgateway-system` namespace enforces the Pod Security `baseline` or `restricted` level, the pod is refused, because those levels do not allow `NET_ADMIN`.

```bash
helm upgrade enterprise-agentgateway-standalone \
  oci://us-docker.pkg.dev/solo-public/enterprise-agentgateway/charts/enterprise-agentgateway-standalone \
  --namespace agentgateway-system \
  --version v2026.12.0 \
  --reuse-values \
  -f - <<'EOF'
extraInitContainers:
- name: set-mtu
  image: busybox:1.37
  command: ["sh", "-c"]
  args:
  - |
    set -e
    dev=$(ip route show default | awk '{print $5; exit}')
    ip link set dev "$dev" mtu 1200
    echo "$dev mtu $(cat /sys/class/net/$dev/mtu)"
  securityContext:
    runAsUser: 0
    runAsNonRoot: false
    capabilities:
      add: ["NET_ADMIN"]
EOF
kubectl rollout status -n agentgateway-system deploy/enterprise-agentgateway-standalone --timeout=180s
```

For a new install, add the same `extraInitContainers` block to the Step 6 values instead.

Check that every gateway pod has the new MTU:

```bash
for p in $(kubectl get pods -n agentgateway-system -l app.kubernetes.io/name=enterprise-agentgateway-standalone -o name); do
  echo "$p: $(kubectl logs -n agentgateway-system $p -c set-mtu)"
done
```

<!-- test
last_has 'mtu 1200'
last_lacks 'mtu 1500'
-->

Expected output (pod names vary):

```text
pod/enterprise-agentgateway-standalone-6d9f8c7b5-2xkqp: eth0 mtu 1200
pod/enterprise-agentgateway-standalone-6d9f8c7b5-q8vzn: eth0 mtu 1200
```

To remove it, run the same `helm upgrade` with `extraInitContainers: []`.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `curl: (7) Failed to connect` to `$ADMIN_URL` | The admin port-forward stopped (it stops whenever the gateway pods restart) | Start it again (Step 7) |
| `curl: (7) Failed to connect` to `$GATEWAY_URL` | The LoadBalancer address is not reachable from your shell | Use the port-forwards in Step 7 |
| `ALICE_TOKEN` is `null` | Keycloak is still starting | `kubectl rollout status -n keycloak deploy/keycloak`, then get the token again |
| Gateway pod in `CrashLoopBackOff` | License key missing or invalid, or PostgreSQL not ready | `kubectl logs -n agentgateway-system deploy/enterprise-agentgateway-standalone` |
| A runtime write returns `409 ... conflicts with file-owned resource` | The resource name is already in the Helm values | Use another name, or change it with `helm upgrade` |
| A request that should pass gets `403` right after a Keycloak restart | Keycloak's in-memory realm makes new signing keys on restart; the gateway refreshes them periodically | Wait a few minutes, or `kubectl rollout restart -n agentgateway-system deploy/enterprise-agentgateway-standalone` |

## Cleanup

Run this only at the end of the workshop. It removes everything that this lab and the other labs created.

<!-- skip-test -->
```bash
kubectl delete namespace d26-mcp d26-router d26-apps --ignore-not-found
helm uninstall enterprise-agentgateway-standalone -n agentgateway-system
kubectl delete -k lib/keycloak/ --ignore-not-found
kubectl delete namespace agentgateway-system --ignore-not-found
```

To delete the local k3d cluster instead:

<!-- skip-test -->
```bash
k3d cluster delete d26-standalone
```
