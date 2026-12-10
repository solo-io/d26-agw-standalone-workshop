# dlp-engine

## What it is

A stub that stands in for D26's external DLP engine and speaks the agentgateway Guardrail Webhook API. It is a workshop fixture with synthetic rules only, not a real DLP product.

- `POST /request`: text with call detail ("call minutes") is refused with HTTP 403 and reason `cpni`; `ACME-` followed by 9 digits is masked to `[ACCOUNT]`, reason `account-id`; anything else passes, reason `clean`
- `GET /hits`: how many times each path was called

`dlp-engine.yaml` holds the ConfigMap with the Python server (standard library only), and the Deployment and Service `dlp-engine` in `agentgateway-system`, port 8000.

```bash
kubectl apply -f lib/dlp-engine/dlp-engine.yaml
kubectl rollout status -n agentgateway-system deploy/dlp-engine --timeout=120s
```

## Used by

- [Lab 4.2: Policies That Fail Closed](../../labs/4-platform-controls/4.2-policies-that-fail-closed.md) (the `webhook` prompt guard of the runtime `traffic.route` `fc-llm`, host `dlp-engine.agentgateway-system.svc.cluster.local:8000`, `failureMode: failClosed`)
