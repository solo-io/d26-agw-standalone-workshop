#!/usr/bin/env python3
"""Lab 4.3: a three-step D26 care-agent run through the gateway, all in one W3C trace.

    python3 lib/care-agent-run/agent.py <trace-id> <care-agent token>

GATEWAY_URL comes from the environment (001, Step 7). Every request carries
`traceparent: 00-<trace-id>-<new span id>-01`, as an OpenTelemetry-instrumented agent sends it, so the
gateway records every step under the same trace ID.

  step 1  model  d26-triage classifies a customer ticket
  step 2  tools  MCP on /trace-mcp: initialize, tools/list, ticket_create (allowed), then
                 customer_export, which the gateway refuses (the blocked action)
  step 3  model  d26-triage drafts the reply to the customer

Prints one line per request: the step, what it did, the HTTP status, and the answer, tool result or
refusal. Workshop sample code, Python standard library only. It sends no customer data.
"""
import json
import os
import secrets
import sys
import urllib.error
import urllib.request

GW = os.environ.get("GATEWAY_URL", "").rstrip("/")
if len(sys.argv) != 3 or not GW:
    sys.exit(__doc__)
TRACE, TOKEN = sys.argv[1], sys.argv[2]
TICKET = "The receiver in my bedroom shows 'searching for signal' since yesterday. Account A-1042."


def post(path, doc, session=None):
    headers = {"content-type": "application/json", "accept": "application/json, text/event-stream",
               "authorization": "Bearer " + TOKEN, "traceparent": f"00-{TRACE}-{secrets.token_hex(8)}-01"}
    if session:
        headers["mcp-session-id"] = session
    req = urllib.request.Request(GW + path, data=json.dumps(doc).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers.get("mcp-session-id"), r.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, None, err.read().decode()


def parse(raw):
    """The JSON body of a plain JSON or a server-sent-events response."""
    for line in raw.splitlines():
        line = line[5:].strip() if line.startswith("data:") else line.strip()
        if line.startswith("{"):
            return json.loads(line)
    return raw.strip()[:200]


def show(step, what, code, text):
    print(f"step {step}  {what:<26} HTTP {code}  {text}", flush=True)


def model(step, what, prompt):
    code, _, raw = post("/v1/chat/completions", {
        "model": "d26-triage", "max_completion_tokens": 60, "reasoning_effort": "none",
        "messages": [{"role": "user", "content": prompt}]})
    body = parse(raw)
    if isinstance(body, dict) and body.get("choices"):
        text = (body["choices"][0]["message"].get("content") or "").strip()
    else:
        text = json.dumps(body)[:200] if isinstance(body, dict) else body
    show(step, what, code, text)
    return text


def rpc(session, mid, method, params):
    code, sid, raw = post("/trace-mcp", {"jsonrpc": "2.0", "id": mid, "method": method, "params": params}, session)
    return code, sid, parse(raw)


def tool_text(body):
    if not isinstance(body, dict):
        return str(body)
    if "error" in body:
        return "ERROR " + json.dumps(body["error"])
    res = body.get("result", {})
    text = " ".join(c.get("text", "") for c in res.get("content", []) if isinstance(c, dict))
    return ("TOOL ERROR " if res.get("isError") else "") + (text or json.dumps(res))


# step 1: the model classifies the ticket
queue = model(1, "model: classify ticket",
              f"Classify this D26 ticket as technical or billing. Answer with one word.\n\n{TICKET}")

# step 2: the agent opens a ticket, then tries a tool it was not granted
code, session, body = rpc(None, 1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                                   "clientInfo": {"name": "d26-care-agent", "version": "1"}})
show(2, "tools: initialize", code, "session opened" if session else tool_text(body))
post("/trace-mcp", {"jsonrpc": "2.0", "method": "notifications/initialized"}, session)
code, _, body = rpc(session, 2, "tools/list", {})
names = [t["name"] for t in body.get("result", {}).get("tools", [])] if isinstance(body, dict) else []
show(2, "tools: list", code, "offered: " + ", ".join(names))
# the gateway may prefix tool names with the system they come from; reuse whatever prefix it offers
create = next((n for n in names if n.endswith("ticket_create")), "ticket_create")
prefix = create[: -len("ticket_create")]
code, _, body = rpc(session, 3, "tools/call", {"name": create, "arguments": {
    "customer": "A-1042", "summary": "No signal on receiver 2", "queue": (queue or "technical").split()[0].lower()}})
show(2, "tools: ticket_create", code, tool_text(body))
code, _, body = rpc(session, 4, "tools/call", {"name": prefix + "customer_export", "arguments": {}})
show(2, "tools: customer_export", code, tool_text(body))

# step 3: the model drafts the reply
model(3, "model: draft reply",
      "Write one sentence to a D26 customer: we opened a ticket for the receiver that shows "
      "'searching for signal', and a technician will contact them.")
