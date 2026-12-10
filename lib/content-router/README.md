# Content router

## What it is

A small Python service that the `auto` model calls before the gateway picks a backend (`routing.callout` on a virtual model). It reads the last user message, asks the OpenAI Decisions API one `choice` question, and answers `{"target": "economy" | "mid" | "high"}`. It logs one JSON line per decision, with the caller's user name from the `x-d26-user` header, and does not log the prompt.

The router holds no OpenAI key. It calls the Decisions API through the gateway's own Service (`http://enterprise-agentgateway-standalone.agentgateway-system.svc.cluster.local/v1/decisions`, model `router-decisions`). The gateway does not pass the caller's token to the callout, so the router signs in to Keycloak with its own client credentials (client `d26-assist`, from Secret `router-client`) and caches the token until shortly before it expires. The gateway checks, logs and costs each classification as that client.

A failure to reach Keycloak or the Decisions API, or a refusal from the gateway, answers `502`, so the `auto` model fails closed (`503 virtual_model_callout_failed`).

This is sample code, not product configuration. Replace it with your own classifier.

| File | Contents |
|---|---|
| `namespace.yaml` | namespace `d26-router` |
| `router.yaml` | Secret `router-client` (test-realm client credentials), ConfigMap `router` (routing profile `profile.json` and the code `server.py`), Deployment and Service `router` |
| `kustomization.yaml` | applies both |

The routing profile in `router.yaml` sets the confidence gate: `minConfidence` (0.5), `minMargin` (0.2) and `fallbackTier` (`mid`). It also sets the Decisions API model (`decisionsModel`), its URL (`decisionsUrl`) and the Keycloak token URL (`tokenUrl`). The lab creates the `router-decisions` model (an `llm.model` resource) and the `auto` virtual model (an `llm.virtualModel` resource).

```bash
kubectl apply -k lib/content-router/
kubectl rollout status -n d26-router deploy/router --timeout=180s
```

## Used by

- [Lab 2.1: Content-Based Model Routing](../../labs/2-model-traffic/2.1-content-routing.md)
