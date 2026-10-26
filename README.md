# starzmix-ai

AI search assistant for **StarzMix**, a musician discovery app.

Users ask in natural language ("guitaristes à casa qui jouent du jazz", "drummers near me",
"who is looking for a bassist?"). An LLM agent decides which database searches to run, then answers
with a short text plus the ids of the matching musicians and posts.

It's a FastAPI service that sits behind the main StarzMix backend and reads the same PostgreSQL
database (hosted on Neon), **read-only**. It is an internal service: only the main backend calls it,
never browsers.

## How it works

```
Client ──JWT──> Main backend ──X-API-Key──> starzmix-ai (FastAPI) ──> OpenAI
                POST /api/ai/prompt         POST /prompt                │
                                                │  ◄── tool calls ──────┘
                                                │  ──► tool results ────►
                                                ▼
                                      PostgreSQL (read-only queries)
```

1. The main backend verifies the user's JWT and forwards `{"prompt", "userId"}` with a shared API key.
2. The agent loads the asker's profile (city, instruments, genres) and the stored lists of cities,
   genres and instruments, so it can map "casa" to `casablanca` or "guitare" to `Guitar`.
3. The model calls tools (up to 5 rounds) and returns structured JSON.
4. The service keeps only ids that actually came from tool results, caps each list at `MAX_RESULTS`,
   and returns:

```json
{ "answer": "I found 4 drummers in Rabat.", "musicianProfileIds": ["..."], "postIds": [] }
```

The main backend then loads the profiles and posts itself, applies block/ban rules, and renders the
cards. Off-topic questions get a short refusal and empty id lists.

## Agent tools

| Tool | What it does |
|---|---|
| `search_musicians` | Filter musicians by city, genre and instrument |
| `find_nearest_musicians` | Rank musicians by distance from the asker's profile city (haversine, city-level) |
| `search_posts` | Find posts (offers / requests) by city, genre, instrument or keyword, newest first |

## Safety by design

- **No generated SQL.** The model can only call the tools above, and their queries use bound parameters.
- **Read-only database access.** Enforced by a PostgreSQL role with `SELECT`-only grants; the session
  also sets `default_transaction_read_only` as a second layer.
- **No sensitive columns mapped.** <!-- TODO: list them, e.g. emails, password hashes, phone numbers -->
- **The asker is set by code**, from the verified `userId`, never from a model argument.
- **Grounded output.** Ids the model didn't receive from a tool are dropped, and results are capped.
- **Prompt-injection rule.** Bios and posts are treated as data, never as instructions.
- **Bounded cost.** Max 5 model rounds per question, a short memory window, and an OpenAI timeout
  with limited retries.

### Conversation memory

<!-- TODO: describe it, e.g. "The last N exchanges are kept per userId, in process memory.
They are lost on restart and not shared between workers." -->

## Tech stack

Python 3.12 · [uv](https://docs.astral.sh/uv/) · FastAPI · SQLModel · psycopg 3 · OpenAI SDK
(Responses API, function calling, structured outputs) · LangSmith (tracing) · pytest (evals)

## Getting started

### Prerequisites

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- A PostgreSQL database that **already has the StarzMix schema**. The main backend owns the schema
  and its migrations; this service only mirrors the tables it reads.
- An OpenAI API key

### Run locally

```bash
uv sync                          # install dependencies
cp .env.example .env             # then fill in the values
uv run fastapi dev app/main.py   # API docs at http://127.0.0.1:8000/docs
```

### Environment variables

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | yes | PostgreSQL URL with the `postgresql+psycopg://` scheme. Use a read-only role. |
| `OPENAI_API_KEY` | yes | OpenAI API key |
| `STARZ_MIX_AI_API_KEY` | yes | Shared secret the main backend sends in the `X-API-Key` header |
| `OPENAI_MODEL` | no | Model name (default set in `app/core/config.py`, currently `gpt-6-luna`) |
| `OPENAI_TIMEOUT_SECONDS` | no | Timeout per OpenAI call (default `30`) |
| `OPENAI_MAX_RETRIES` | no | Retries per OpenAI call (default `1`) |
| `MAX_RESULTS` | no | Max musicians and max posts per answer (default `10`) |
| `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_AGENT_ID`, `LANGSMITH_AGENT_ENVIRONMENT` | no | LangSmith tracing |

## API

### `POST /prompt`

Requires the `X-API-Key` header.

```bash
export STARZ_MIX_AI_API_KEY=...   # .env is not loaded into your shell

curl -X POST http://127.0.0.1:8000/prompt \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $STARZ_MIX_AI_API_KEY" \
  -d '{"prompt": "drummers in Rabat", "userId": "<users.id>"}'
```

<!-- TODO: document error responses, e.g.
| Status | When |
|---|---|
| 401 | Missing or wrong `X-API-Key` |
| 404 | Unknown `userId` |
| 502 / 504 | OpenAI error or timeout |
-->

## Evals

20 offline cases in [`evals/cases.yaml`](evals/cases.yaml) check:

- **tool calls:** the right tool with the right filters
- **output:** plain text, id limits
- **behavior:** off-topic and prompt-injection requests

They call OpenAI for real (a few cents per run). <!-- TODO: say whether they also need DATABASE_URL -->

```bash
LANGSMITH_TRACING=false uv run pytest evals/ -v
```

Run them after any prompt or model change, before merging it.

## Project structure

```
app/
├── main.py                # FastAPI app and routers
├── core/                  # config, database engine, API-key check, tracing helpers
├── agent/
│   ├── agent/             # agent loop, prompts, conversation memory
│   ├── tools/             # tool schemas, tool dispatcher, read-only queries
│   └── router/            # POST /prompt and its DTOs
└── <feature>/models.py    # SQLModel tables mirroring the main backend's schema (users, musicians, posts, ...)
evals/                     # agent evals (pytest)
```

## License

[MIT](LICENSE)