# provider-echo

## What it is

An in-cluster stand-in for the Anthropic API. It is a workshop fixture, not part of the product. It answers `POST /v1/messages` in the Anthropic Messages format, streamed or not. The answer text lists the request headers it received, so you can see exactly what the gateway sends to the model provider. It shows each credential value as its first 12 characters plus its length.

`provider-echo.yaml` holds:

- ConfigMap `provider-echo`: the Python server (standard library only)
- Deployment and Service `provider-echo` in `agentgateway-system`, port 8000

In a streamed answer it sends one event every 0.3 seconds, so you can see that the gateway forwards each event as it arrives.

```bash
kubectl apply -f lib/provider-echo/provider-echo.yaml
kubectl rollout status -n agentgateway-system deploy/provider-echo --timeout=120s
```

The labs point a route's AI backend at it with `hostOverride: provider-echo.agentgateway-system.svc.cluster.local:8000`. The connection is plain HTTP inside the cluster. On `/anthropic-inspect`, the gateway's "Anthropic key" is a test value set in the route itself (`sk-ant-gateway-held-TEST-not-a-real-key`), never a real key.

## Used by

- [Lab 1.1: Claude Code Through the Gateway](../../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md) (`/anthropic-inspect`)
- [Lab 1.3: Claude Code on a Company Claude Subscription](../../labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md) (`/claude-inspect`)
