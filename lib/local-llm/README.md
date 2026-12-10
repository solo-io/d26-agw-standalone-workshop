# local-llm

## What it is

An in-cluster, OpenAI-compatible mock that stands in for D26's approved private model (for example, a self-hosted vLLM). The gateway reaches it as an OpenAI model with `params.baseUrl` `http://local-llm.agentgateway-system.svc.cluster.local:8000/v1`; it needs no API key. It is a workshop fixture, not part of the product and not a real model. It answers by scenario:

- `POST /v1/chat/completions` with `stream: true`: a note on billing disputes, streamed one word per frame, with an example card number at a fixed offset (byte 1,519). The gateway checks a stream in windows of about 1,024 bytes, so the number is in the second window.
- `POST /v1/chat/completions` whose last message asks for a "test card number": a short answer that carries the card number
- any other `POST /v1/chat/completions`: `Received: ` followed by the last user message, exactly as the model received it
- `POST /admin` with `{"reset": true}`: zero the call counter
- `GET /admin`: `{"calls", "last"}`, the calls since the last reset and the last request body received

`local-llm.yaml` holds the ConfigMap with the Python server (standard library only), and the Deployment and Service `local-llm` in `agentgateway-system`, port 8000.

```bash
kubectl apply -f lib/local-llm/local-llm.yaml
kubectl rollout status -n agentgateway-system deploy/local-llm --timeout=120s
```

## Used by

- [Lab 4.1: Subscriber Data Protection](../../labs/4-platform-controls/4.1-subscriber-data-protection.md) (runtime `llm.model` `subscriber-local`, behind the `llm.virtualModel` `subscriber`)
