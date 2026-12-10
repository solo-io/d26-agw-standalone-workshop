"""Lab 4.5: one chat call from inside the D26 app's pod, through the gateway or straight to OpenAI.

    kubectl exec -i -n d26-apps deploy/assist-app -- python3 - <gateway|direct> <0|1 stream> [token] < lib/assist-app/call.py

gateway  http://enterprise-agentgateway-standalone.agentgateway-system.svc.cluster.local/bp/v1/chat/completions,
         with the caller's Keycloak token (third argument)
direct   https://api.openai.com/v1/chat/completions, with the app's own OpenAI key ($OPENAI_API_KEY in the pod)

Prints one JSON line: the URL, the address the host name resolved to, the HTTP status (0 when the connection
failed), the number of streamed chunks, the answer, the error and the time in milliseconds. A connection that gets
no answer fails after 10 seconds. Workshop sample code, standard library only.
"""
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request

mode, stream = sys.argv[1], sys.argv[2] == "1"
token = sys.argv[3] if len(sys.argv) > 3 else ""
doc = {"model": "gpt-5.4-nano", "max_completion_tokens": 40, "reasoning_effort": "none", "stream": stream,
       "messages": [{"role": "user", "content": "Greet a D26 customer in six words."}]}
if mode == "gateway":
    host = "enterprise-agentgateway-standalone.agentgateway-system.svc.cluster.local"
    url, headers = f"http://{host}/bp/v1/chat/completions", {"authorization": "Bearer " + token}
else:
    host = "api.openai.com"
    url, headers = f"https://{host}/v1/chat/completions", {"authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}
out = {"mode": mode, "stream": stream, "url": url, "resolved": socket.gethostbyname(host), "status": 0,
       "chunks": 0, "text": "", "error": None}
t0 = time.time()
try:
    req = urllib.request.Request(url, json.dumps(doc).encode(), {"content-type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=10) as r:
        out["status"] = r.status
        if stream:
            for raw in r:
                line = raw.decode().strip()
                if not line.startswith("data:") or line == "data: [DONE]":
                    continue
                out["chunks"] += 1
                delta = ((json.loads(line[5:]).get("choices") or [{}])[0].get("delta") or {})
                out["text"] += delta.get("content") or ""
        else:
            out["text"] = json.load(r)["choices"][0]["message"]["content"]
except urllib.error.HTTPError as err:
    out["status"], out["error"] = err.code, err.read().decode()[:120]
except Exception as err:  # a refused, reset or timed-out connection: the request never reached the provider
    out["error"] = f"{type(err).__name__}: {err}"[:160]
out["ms"] = round((time.time() - t0) * 1000)
print(json.dumps(out))
