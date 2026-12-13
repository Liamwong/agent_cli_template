# Agent CLI Template

A general-purpose AI agent that runs in your terminal. The model answers by calling tools in a loop.
It works with any provider that speaks the OpenAI chat completions API: OpenAI, Anthropic, Fireworks or a local Ollama.

Built from the pattern used in the Cresta (flight booking) and Fireworks (text-to-SQL) take-homes.

## Setup

Needs Python 3.11+ and [uv](https://github.com/astral-sh/uv).

```bash
uv sync
cp .env.example .env   # then set AGENT_PROVIDER and that provider's API key
uv run agent           # interactive chat
uv run agent "What day is it?"   # one message, then exit
uv run agent --provider anthropic --model claude-sonnet-5-5
```

The CLI starts without an API key. It warns at startup, and each message fails with a clear error until a key is set.

## How it works

```
You ──► cli.py ──► agent.get_agent_reply ──► model (OpenAI-compatible API)
                          │  ▲                      │ tool calls
                          ▼  │◄─────────────────────┘
                   tools.execute_function ──► tool functions
```

| File | Contents |
|---|---|
| `agent_cli/config.py` | Providers (base URL, key env var, default model) and the client |
| `agent_cli/tools.py` | Tool functions, their JSON schemas (`TOOLS`), the `FUNCTIONS` registry and `execute_function` |
| `agent_cli/agent.py` | System prompt, the `Result` of one turn, and the tool loop |
| `agent_cli/cli.py` | The terminal UI: slash commands, error handling, rendering |

Design rules carried over from the take-homes:

- **Tools never raise.** Every tool returns `{"success": ..., ...}`. Errors go back to the model as data, so it can fix its call or explain the problem.
- **The tool loop is capped** at `MAX_TOOL_ROUNDS` per message, so a confused model can't loop forever.
- **Failed turns are rolled back.** If a message fails (API error, Ctrl-C, hit the cap), it is removed from the history, so the conversation never holds a half-finished exchange.
- **The system prompt is rebuilt every turn** with today's date, because models don't know it.

## Commands

| Command | What it does |
|---|---|
| `/debug` | Toggle tool-call, timing and token output (or set `AGENT_DEBUG=1`) |
| `/help` | Show commands |
| `exit`, `quit`, Ctrl-D | Leave |

## Making it your own

1. **Give it a job:** edit `build_system_prompt` in `agent_cli/agent.py`.
2. **Add a tool:** in `agent_cli/tools.py`, write the function (return a dict with `success`), add its schema to `TOOLS`, and add it to `FUNCTIONS`. A test fails if `TOOLS` and `FUNCTIONS` drift apart.
3. **Add a provider:** add a line to `PROVIDERS` in `agent_cli/config.py`.

The only tool is `get_current_time`, a placeholder to replace with your own.

## Tests

```bash
uv run pytest           # offline: a fake client replays scripted model responses, no key needed
uv run pytest -m live   # one real model call, using the key in your .env
```
