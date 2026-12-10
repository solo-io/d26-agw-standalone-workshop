# care-mini

## What it is

An in-cluster, OpenAI-compatible test model with a context window of 4,000 tokens (counted as 4 characters per token). It never truncates a request:

- A request that fits gets one line back: how many characters it received and their SHA-256. The hash proves that the gateway delivered the prompt unchanged.
- A request that does not fit gets the provider-style error `400 context_length_exceeded`.

This is a workshop stand-in, not product configuration. The lab adds the `llm.model` resource that serves it (`params.baseUrl` `http://care-mini.agentgateway-system.svc.cluster.local:8000/v1`).

`care-mini.yaml` has the ConfigMap with the code, the Deployment and the Service `care-mini`, in namespace `agentgateway-system`.

```bash
kubectl apply -f lib/care-mini/care-mini.yaml
kubectl rollout status -n agentgateway-system deploy/care-mini --timeout=120s
```

## Used by

- [Lab 2.3: One API Across Providers](../../labs/2-model-traffic/2.3-one-api-across-providers.md)
