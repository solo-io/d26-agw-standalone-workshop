# assist-app

## What it is

`call.py` makes one chat call from inside the D26 application's pod (`deploy/assist-app` in namespace `d26-apps`), either through the gateway or straight to OpenAI. It is workshop sample code (Python standard library only), not part of the product. The lab pipes it into the pod with `kubectl exec`:

```bash
kubectl exec -i -n d26-apps deploy/assist-app -- python3 - <gateway|direct> <0|1 stream> [token] < lib/assist-app/call.py
```

| Mode | Calls | Credential |
|---|---|---|
| `gateway` | `http://enterprise-agentgateway-standalone.agentgateway-system.svc.cluster.local/bp/v1/chat/completions` (the gateway's Service, port 80) | the caller's Keycloak token (third argument) |
| `direct` | `https://api.openai.com/v1/chat/completions` | the application's own OpenAI key (`OPENAI_API_KEY` in the pod) |

It prints one JSON line: the URL, the address the host name resolved to, the HTTP status (`0` when the connection failed), the number of streamed chunks, the answer, the error and the time in milliseconds. A connection that gets no answer fails after 10 seconds.

## Used by

- [Lab 4.5: Direct-Provider Bypass](../../labs/4-platform-controls/4.5-direct-provider-bypass.md)
