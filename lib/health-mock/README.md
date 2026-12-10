# Health mock (Provider A)

## What it is

An in-cluster, OpenAI-compatible test provider that you can make fail or slow down on cue. It runs as Deployment and Service `provider-a` in namespace `agentgateway-system`. The lab points an `llm.model` resource at it (`params.baseUrl`).

| Request | Answer |
|---|---|
| `POST /v1/chat/completions` | `200` with the answer `served by provider-a` (mode `ok`), `500` (mode `fail`), or a `200` after `delay` seconds (mode `slow`, default 8) |
| `POST /admin` `{"mode": "ok" \| "fail" \| "slow", "delay": 8, "reset": true}` | switches the behaviour; `"reset": true` also sets `calls` back to 0 |
| `GET /admin` | `{"name", "mode", "delay", "calls"}`; `calls` counts requests since start or since the last reset |

This is a workshop stand-in, not product configuration. The models and policies that use it are in the lab.

```bash
kubectl apply -f lib/health-mock/health-mock.yaml
kubectl rollout status -n agentgateway-system deploy/provider-a --timeout=120s
```

## Used by

- [Lab 2.4: Provider Health and Failover](../../labs/2-model-traffic/2.4-provider-health.md)
