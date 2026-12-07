# statsProj

AI basketball scouting dashboard (MVP). A coach uploads film of an upcoming opponent, and the AI, acting as an
assistant coach, builds a scouting report and game plan advice for beating that team: action cards like
*"Curry pops for a three off Draymond screens → hedge, run him off the line, tag the short roll"*, player
reports, team tendencies and a chat for follow-up questions.

Built for coaches and analysts at NBA, G League, high school varsity and AAU levels.

The full feature list, scope and build order are in [`docs/FEATURES.md`](docs/FEATURES.md).

## Status

| # | Feature | Status |
| - | ------- | ------ |
| 1 | My Team profile | Done |
| 2 | Games, game selector and rosters (NBA auto-load, CSV, photo/PDF) | Done |
| 3 | Clip upload and analysis (videos deleted after) | Done |
| 4 | Key Analysis: action cards, drag to reorder, order saved per game | Done |
| 5 | Detailed Analysis, bench players on request | Done |
| 6 | Game Plan | Done |
| 7 | Chat (assistant coach) with confirm-before-apply changes | Done |
| 8 | NBA stats layer | Done |
| 9 | Shot charts for starters (NBA season data + clips) | Done |
| 10 | Live Simulation: first-person 3D reps from the report | Done |

![stats.io landing page](docs/screenshots/landing.png)

![Dashboard](docs/screenshots/dashboard.png)

## Stack

- **Backend:** Python 3.12+, FastAPI, SQLModel over SQLite, managed with [uv](https://docs.astral.sh/uv/).
- **Frontend:** React 19, TypeScript, Vite, React Router. Reusable pieces (cards, list editors and so on)
  live in `frontend/src/components/`.
- **AI:** Google Gemini (video analysis, roster reading, chat).
- **NBA data:** `nba_api` (NBA.com).
- **Video:** ffmpeg for clip length and evidence stills (uses a system `ffmpeg` if installed, otherwise
  the copy bundled with `imageio-ffmpeg`).
- **Drag and drop:** `@dnd-kit` (mouse, touch and keyboard).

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

Open http://localhost:5173 for the stats.io landing page, or http://localhost:5173/app for the product. The frontend sends `/api` and `/media` requests to the backend on port 8000.

### Gemini key and demo mode

Without a key, the app runs in **demo mode**: everything works, but the AI returns sample analysis
(a "Demo mode" badge shows in the top bar). For real analysis, get a key from Google AI Studio and
put it in `backend/.env`:

```
GEMINI_API_KEY=your-key
GEMINI_MODEL=gemini-4-hydrogen
```

Check Google's model list for the current model names and set `GEMINI_MODEL` to the one you want.
Restart the backend after changing `.env`.

### Try it

1. **My Team:** describe your team (pace, defense, strengths, weaknesses).
2. **New game:** pick NBA and search for a team (roster, probable starters and season stats load from
   NBA.com), or pick another level and type the opponent.
3. **Roster:** check the starters, or upload a CSV (`jersey,name,position,starter`), photo or PDF.
4. **Upload clips** (about 60 seconds each). The report builds when they're analyzed. NBA games can
   also build from stats alone.
5. Drag cards to reorder, open the detailed analysis, and ask the assistant coach follow-ups.

Data lives in `backend/statsproj.db` and evidence stills in `backend/media/`. Delete both to start
over.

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
    main.py              FastAPI app, routers, error mapping
    config.py            settings from environment / .env
    db.py                SQLite engine and sessions
    models.py            database tables
    schemas.py           API request/response bodies
    report_schema.py     the stored scouting report shape
    ai/                  AI client: Gemini, demo mode, prompts, output schemas
    nba/                 NBA.com client (nba_api) and parsing
    services/            games, roster, clips, report, chat, NBA stats, AI context
    routers/             HTTP endpoints
  tests/                 pytest suite (fake AI, sample video made with ffmpeg)
frontend/
  src/
    App.tsx              layout and routes
    api.ts               calls to the backend
    types.ts             mirrors backend schemas
    hooks/               game list state, dashboard polling
    components/          reusable UI: ActionCard, CardGrid, UploadBox, ChatPanel, …
    pages/               Home, NewGame, RosterPage, GameDashboard, MyTeam
docs/
  FEATURES.md            MVP spec
```
