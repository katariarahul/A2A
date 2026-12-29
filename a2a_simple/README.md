# A2A Simple

Two tiny A2A agents (time and capital) and a client that discovers them from their
Agent Cards, picks one by query intent and delegates the call.
Companion code for my LinkedIn series "Understanding A2A".

- Part 1: <link>
- Part 2: <link>

## Examples

| Folder | What it shows |
|---|---|
| `01_simplemessage_skeleton` | Agents reply with a single Message (no Task). No LLM, no API key needed. |
| `02_simplemessage_llm` | The agents call an LLM (Pydantic AI + OpenAI `gpt-4o-mini`). |
| `03_simplemessage_llm_requestid` | Adds a request ID, sent as an `X-Request-ID` header and in message metadata, logged by the agents, echoed back and forwarded to the LLM call. |

## Requirements

- Python 3.12 or later (author used 3.14)
- [uv](https://docs.astral.sh/uv/)
- An OpenAI API key for examples 02 and 03 (these make paid API calls)
- `a2a-sdk` is pinned to **1.4.1**. The API differs between SDK versions.

## Setup

```bash
uv sync
```

For examples 02 and 03, create your env file in this folder and add your key:

```bash
cp .env.example .env          # PowerShell: Copy-Item .env.example .env
# then edit .env and set OPENAI_API_KEY
```

## Run

Open three terminals. In each example folder:

```bash
# Terminal 1 (server folder)
uv run capital_agent.py        # port 9002

# Terminal 2 (server folder)
uv run time_agent.py           # port 9001

# Terminal 3 (client folder)
uv run client.py "What time is it in Tokyo?"
uv run client.py "What is the capital of France?"
```

For examples 02 and 03, add the env file to each command:

```bash
uv run --env-file ../../.env time_agent.py
```

Run `uv run client.py` with no arguments to try the built-in queries.

## Sample output

```
Query: What is the capital of Russia?
  Request ID: req-aafa00ba…
  -> delegating to Capital Agent
  Answer: The capital of Russia is Moscow.
  Echoed ID: req-aafa00ba… (match=True)
```

## How it works

1. The client fetches `/.well-known/agent-card.json` from each agent.
2. It scores each agent's skills against the query and picks one (the routing is
   plain client code, not part of A2A).
3. It sends the message over JSON-RPC. The SDK's FastAPI helper hosts each agent.
4. The agent's `AgentExecutor.execute()` replies with a single Message.

## Notes

- Ports: Time Agent 9001, Capital Agent 9002.
- The request ID is for tracing and audit only. It comes from the client, so never
  use it for authorisation.
- No authentication in these examples.

MIT licensed.