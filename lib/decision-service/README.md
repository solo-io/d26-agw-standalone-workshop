# decision-service

## What it is

D26's external decision service: OPA (the real open-source engine) behind a fault proxy. The fault proxy is workshop sample code that lets a lab break the service on cue. The gateway calls the service over gRPC ext_authz.

```mermaid
flowchart LR
    GW["agentgateway"] -- "gRPC ext_authz" --> FP["fault proxy :9000"]
    FP --> OPA["OPA :9191 (envoy_ext_authz_grpc)"]
```

`decision-service.yaml` holds:

- ServiceAccount, Role and RoleBinding `decision-service`: the proxy may read its two ConfigMaps
- ConfigMap `decision-service-control`, key `fault`: `none`, `sleep` (hold the call 5 s), `error` (gRPC UNAVAILABLE) or `malformed` (an answer that is not a protobuf message)
- ConfigMap `decision-service-policy`, key `policy.rego`: the Rego policy. Only the application `d26-assist` (`azp` claim) may call paths that start with `/fc`. The policy reads the claims the gateway verified from the check request's metadata (`envoy.filters.http.jwt_authn`), which the gateway fills when the route has a `jwtAuth` policy. The gateway removes the caller's `Authorization` header before the check unless that `jwtAuth` policy sets `preserveToken: true`. Lab 4.4 replaces this ConfigMap with its own Rego.
- ConfigMap `decision-service-proxy`: the Python fault proxy
- Deployment and Service `decision-service` in `agentgateway-system`, gRPC port 9000

The proxy reads both ConfigMaps through the Kubernetes API every 500 ms, so a fault change or a Rego change applies without a pod restart. `GET :8080/fault` inside the pod returns the fault the proxy is applying now.

The fault-proxy container installs `grpcio` from PyPI when it starts, so each new pod takes 30 to 60 seconds to start and needs internet access. In production, bake the dependency into an image.

```bash
kubectl apply -f lib/decision-service/decision-service.yaml
kubectl rollout status -n agentgateway-system deploy/decision-service --timeout=240s
```

## Used by

- [Lab 4.2: Policies That Fail Closed](../../labs/4-platform-controls/4.2-policies-that-fail-closed.md) (the `extAuthz` policy of the runtime `traffic.route` `fc-llm`: host `decision-service.agentgateway-system.svc.cluster.local:9000`, gRPC, `failureMode: deny`)
- [Lab 4.4: Revocation and Kill Switch](../../labs/4-platform-controls/4.4-revocation-and-kill-switch.md) (the `extAuthz` policy of the runtime `traffic.route` `ks-llm`, with a Rego policy that asks Keycloak to introspect each token)
