# Week 1 — `/ask` Demo (5 stages)

Build a typed LLM endpoint step by step. Each stage is a standalone FastAPI app you can run and compare.

The full system is `main.py`. It returns `answer`, `tokens_used`, `model`, `latency_ms`, and `cost_usd`. Token counts come from the OpenAI response. Cost is calculated from that usage and the selected model's input and output prices.

## Local setup

From this `week-1` directory, on macOS:

```bash
cd ai-engineering-bootcamp-v2/week-1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and set your own key. The file is gitignored. Do not commit it.

```bash
OPENAI_API_KEY=sk-...
```

## Run the API

Start the full backend (stages 1–5 combined). Leave this process running.

```bash
source .venv/bin/activate
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Check that the process is up without spending tokens:

```bash
curl -s http://127.0.0.1:8000/health
```

Open the generated docs at http://127.0.0.1:8000/docs.

## Call `/ask`

```bash
curl -s -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Retrieval-Augmented Generation in one sentence?", "model": "gpt-4o-mini"}'
```

A successful response is JSON with this shape:

```json
{
  "answer": {
    "answer": "...",
    "confidence": 0.9,
    "sources_needed": false
  },
  "tokens_used": 151,
  "model": "gpt-4o-mini",
  "latency_ms": 1872,
  "cost_usd": 0.000047
}
```

`tokens_used` is the provider's total token count. `cost_usd` is computed from the prompt and completion token counts using the prices for the requested model.

## Demo stages

| Stage | File | What you learn |
|-------|------|----------------|
| 1 | `serve_stage1.py` | Bare `/ask` — string answer + `tokens_used` |
| 2 | `serve_stage2.py` | Structured output via Pydantic + `completions.parse` |
| 3 | `serve_stage3.py` | Validation guardrail + retry (`force_bad` demo knob) |
| 4 | `serve_stage4.py` | Per-request `model` override + `latency_ms` |
| 5 | `serve_stage5.py` / `main.py` | Full system + `cost_usd` readout |

Run one stage at a time (only one server on port 8000):

```bash
uvicorn serve_stage1:app --host 127.0.0.1 --port 8000 --reload
```

## Streamlit demo runner

Interactive UI for all five stages:

```bash
streamlit run demo_page.py
```

Open http://localhost:8501. Set **API base URL** to `http://127.0.0.1:8000` and start the matching stage server in another terminal.

## Smoke-test all stages

Requires `.venv` and a valid `OPENAI_API_KEY`:

```bash
python test_all_stages.py
```

## Project layout

```
week-1/
├── main.py              # Full system (stages 1–5 combined)
├── serve_stage1.py … serve_stage5.py
├── demo_page.py         # Streamlit test UI
├── test_all_stages.py   # Automated stage smoke tests
├── requirements.txt
├── .env.example
└── .gitignore
```

## Render

This repo is a monorepo. The Blueprint file is `render.yaml` at the repository root, and its `rootDir` limits the service to this app. Render prompts for `OPENAI_API_KEY` at setup. Do not put the key in the file.

| Setting | Value |
|---------|--------|
| Root Directory | `ai-engineering-bootcamp-v2/week-1` |
| Runtime | Python 3.12 |
| Build Command | `pip install --upgrade pip && pip install -r requirements.txt` |
| Start Command | `python -m uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |
| Environment | `OPENAI_API_KEY` |

Render assigns `$PORT`. The process must listen on `0.0.0.0` and that port. After deploy, `GET /health` returns `{"status": "ok"}` without calling OpenAI. `POST /ask` uses the same JSON body as the local curl example.
