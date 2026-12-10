# Claude Code workspace

## What it is

A small sample repository for a coding-agent session. It is a workshop fixture, not part of the product.

- `channels.py`: a D26 channel lookup with a bug (`KeyError` on input such as `"espn"`)
- `PROMPT.txt`: the task for the coding agent. It has source code and angle-bracket tags (`<task>`, `<code>`, `<requirements>`), the kind of prompt a real session sends.

The labs send these files in test requests and copy them to a temporary folder for a real Claude Code or Codex session.

## Used by

- [Lab 1.1: Claude Code Through the Gateway](../../labs/1-developer-tools/1.1-claude-code-through-the-gateway.md)
- [Lab 1.2: Claude Code Through Amazon Bedrock](../../labs/1-developer-tools/1.2-claude-code-through-bedrock.md)
- [Lab 1.3: Claude Code on a Company Claude Subscription](../../labs/1-developer-tools/1.3-claude-code-on-a-company-subscription.md)
- [Lab 1.4: OpenAI Codex](../../labs/1-developer-tools/1.4-openai-codex.md)
