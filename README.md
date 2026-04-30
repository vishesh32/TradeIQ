# TradeIQ

Describe what you want to do with your money in plain English. An AI agent uses **web search**, returns a structured trade plan (confidence, flags, rationale), and can **simulate** execution against a paper portfolio. Decisions feed a small **learner** that eventually surfaces proactive tips.

## Stack

| Layer | Tech |
|--------|------|
| UI | Vite, React, TypeScript, Tailwind CSS |
| API | Python, FastAPI, SQLModel, SQLite |
| AI | Anthropic (Claude + web search tool) |
| Realtime | Server-Sent Events for streaming “thinking” |

**Secrets:** only `ANTHROPIC_API_KEY` is required. Market data for the demo is model-assisted, not a live broker feed.

## Quick start

**1. Backend** (`backend/`)

```bash
cd backend
cp .env.example .env   # set ANTHROPIC_API_KEY
uv sync                # or: pip install -e . in a venv
uv run python seed.py  # optional demo history / patterns
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**2. Frontend** (`frontend/`)

```bash
cd frontend
npm install
npm run dev
```

**3. Open** [http://localhost:5173](http://localhost:5173)

In dev, Vite **proxies** `/api` and `/health` to `http://127.0.0.1:8000` by default, so you only need the browser on port 5173.

## Configuration

| File | Purpose |
|------|---------|
| `backend/.env` | `ANTHROPIC_API_KEY` |
| `frontend/.env` | Optional `BACKEND_URL=...` if the API is not on port 8000 (e.g. Windows port conflict) |

Copy from `frontend/.env.example` when overriding the proxy target.

## Repo layout

```
TradeIQ/
├── backend/app/     # FastAPI app, agent, models, simulated portfolio
├── frontend/src/    # React UI, hooks, components
└── README.md
```

## Troubleshooting

- **“Cannot reach backend”** — Start uvicorn first; keep that process running alongside `npm run dev`.
- **Windows `WinError 10013` on port 8000** — Run uvicorn on another port (e.g. `8001`) and set `BACKEND_URL=http://127.0.0.1:8001` in `frontend/.env`, then restart the dev server.

## Example prompts

- “Buy Nvidia if it dips below 140”
- “Protect my gains but stay in the market”
- “Go defensive — something feels off about the market”
