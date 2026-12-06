# statsProj

AI basketball scouting dashboard (MVP). A coach uploads film of an upcoming opponent, and the AI, acting as an
assistant coach, builds a scouting report and a game plan for beating that team: action cards like
*"Curry pops for a three off Draymond screens → hedge, run him off the line, tag the short roll"*, player
reports, team tendencies and a chat for follow-up questions.

Built for coaches and analysts at NBA, G League, high school varsity and AAU levels.

The full feature list, scope and build order are in [`docs/FEATURES.md`](docs/FEATURES.md).

## Status

| # | Feature | Status |
| - | ------- | ------ |
| 1 | My Team profile | Done |
| 2 | Games and rosters | Next |
| 3 | Clip upload | Planned |
| 4 | Key Analysis (action cards) | Planned |
| 5 | Detailed Analysis | Planned |
| 6 | Game Plan | Planned |
| 7 | Chat (assistant coach) | Planned |
| 8 | NBA stats layer | Planned |

## Stack

- **Backend:** Python 3.12+, FastAPI, SQLModel over SQLite, managed with [uv](https://docs.astral.sh/uv/).
- **Frontend:** React 19, TypeScript, Vite, React Router. Reusable pieces (cards, list editors and so on)
  live in `frontend/src/components/`.
- **AI:** Google Gemini (video analysis, roster reading, chat).
- **NBA data:** `nba_api` and `pbpstats`.

Runs locally for one user. No login.

## Getting started

You need Python 3.12+, [uv](https://docs.astral.sh/uv/getting-started/installation/) and Node.js 20+.

**Backend** (port 8000, API docs at http://localhost:8000/docs):

```bash
cd backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload
```

**Frontend** (port 5173), in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The frontend sends `/api` requests to the backend on port 8000.

## Checks

```bash
cd backend && uv run pytest && uv run ruff check . && uv run ruff format --check .
```

```bash
cd frontend && npm run build
```

## Project layout

```
backend/
  app/
    main.py              FastAPI app and router wiring
    config.py            settings from environment / .env
    db.py                SQLite engine and session
    models.py            tables and API schemas
    profile_service.py   My Team profile logic and AI context
    routers/             HTTP endpoints
  tests/
frontend/
  src/
    App.tsx              layout: top bar, game selector, routes
    api.ts               calls to the backend
    types.ts             mirrors backend schemas
    components/          reusable UI pieces
    pages/               one file per screen
docs/
  FEATURES.md            MVP spec
```
