# statsProj: AI Basketball Scouting Dashboard (MVP spec)

**Purpose:** a coach uploads opponent film, and the AI, acting as an assistant coach, produces a scouting
report and game plan advice for beating that team.
**Users:** coaches and analysts at NBA and high school varsity levels (more levels later).
**AI:** Google Gemini, for video analysis, roster reading and chat.
**Stack:** Python backend (FastAPI) and a web frontend (React + Vite), running locally for one user.

Build order: features 1 to 8, one at a time.

## In scope

### 1. My Team profile (a setting, not on the dashboard)
- Set once in Settings: pace, offensive style, defensive scheme, strengths and weaknesses.
- Never shown on the dashboard. The AI uses it as context for every analysis and game plan.
- Can be updated through the chat ("We're switching to a zone this week"): the AI proposes the change, the
  coach confirms, and later analysis uses it.

### 2. Games (one per matchup)
- Create a game: opponent, date (required), notes. The selector lists games as "date · opponent (level)", soonest first; the date can be set or changed from the dashboard header.
- **NBA opponent:** search for the team. The roster and probable starters (from their latest game) fill in
  automatically, and the coach confirms or edits them before saving.
- **High school varsity:** manual roster upload (form, CSV, or a photo or PDF of a
  roster sheet that Gemini reads), with jersey numbers as the fallback.
- **No starters marked:** the AI asks the coach for a roster before building starter cards.
- A game selector at the top switches games. Everything (analysis, card order, chat) is saved per game.

### 3. Clip upload
- "Upload clips" box for one or more clips, up to about 60 seconds each.
- **NBA games:** optional, with the note *"Highly recommended for the most accurate analysis."* Without clips,
  the dashboard is built from the NBA stats layer alone.
- **Other levels:** required, since there is no stats source. No dashboard until at least one clip is analyzed.
- Status for each clip: Uploading → Analyzing → Done. New clips add to the existing report.
- Video is deleted after analysis, keeping the analysis and a few still frames as evidence.
- Clip log with a one-line summary per clip.

### 4. Key Analysis (top of the dashboard)
Action cards formatted as **Action → Tendency → Counter → Evidence**, each with "seen in X of Y possessions"
and a high/medium/low confidence label.
- **Team vs. your style (1 card):** how this opponent plays against teams like yours.
- **Starters (1 card each, 5 total).**
- **Other notable actions** the AI finds.
- Drag to reorder. Order is saved per game. No deleting.
- Plain words, no numbers on the face: each card names the player ("#3 Jalen Ward"), gives a one-line
  conclusion ("Scoring guard who likes to go left") and how to stop it in plain words, plus confidence
  and evidence frames. "Details" holds every number (seen X of Y), the coach's detailed play, tendency
  and counter, and the sources; the full text lives in Detailed Analysis.
- **Shot charts** for the five starters: shots by zone (10 zones), darker = more shots, with % made. NBA
  opponents use NBA.com season shot data; every level adds shots Gemini logs from the clips.
- The chat and the Film section (add clips, clip log) sit in the right column once the report exists.

### 5. Detailed Analysis (on request)
- **Starter reports:** role, favorite spots, strong hand, shot profile, how to guard.
- **Bench and rotation players:** hidden by default, with a prompt like "The AI found tendencies for 4 bench
  players. Show them?"
- **Team tendencies:** sets, pace, transition, the defenses they play.
- **Matchup adjustments:** how they'll likely adapt to your team.
- The chat uses all of it, including hidden bench players.

### 6. Game Plan
- Defensive keys, offensive keys and suggested matchups, built from the analysis and the My Team profile.
- Updatable through the chat, with the coach confirming first.

### 7. Chat (assistant coach)
- Follow-up questions once a dashboard exists.
- Can propose changes to the game plan or My Team profile, saved only after the coach confirms.
- History is saved per game.

### 8. NBA stats layer (NBA opponents only)
- Fetched automatically via `nba_api` (NBA.com): roster, probable starters, player season averages
  (including three-point rate), play-type frequencies, top lineups. `pbpstats` turned out not to be
  needed for these; it can be added later for possession-level detail.
- Sent to Gemini with any clip analysis, so cards combine season numbers with film.

### 9. Live Simulation (top bar tab, per game)
- A first-person 3D rep from the defender's view: the opponent runs a play from a Key Analysis card
  (ball screen, isolation, spot-up, post-up, transition, off a screen), the play freezes, and the player
  picks what happens next. Questions and answers are one plain sentence that names the player ("Cole (#11)
  comes up to set a screen on you for Ward (#3). What happens next?" / "Ward waves off the screen and
  drives left.").
- The flow: (1) guess the read and see right or wrong; (2) the play breaks and you watch what they
  really do; (3) pick how to stop it and the play runs again with your defense. A right counter cuts the
  play off and the ball goes back out; a wrong one gets scored on, with one sentence on why (e.g. "With
  all that room, Ward still gets to his left and scores."), plus what works instead.
- You stand where a real defender stands, between your man and the basket. A ball screen comes up at
  your shoulder, from your side, the way it does in a game. Cards about a screener put you on the screener.
- Score shows reads and counters; a run ends with an accuracy percentage. Switch games with the game
  selector to drill a different opponent.
- Built from the report without an extra AI call. Runs in the browser (three.js); a headset (WebXR) mode
  is a possible next step.

## Out of scope
- Training or fine-tuning models, and accuracy guarantees
- Full-game uploads (clips only)
- Face recognition and player tracking (players are identified by jersey number and roster)
- Live, in-game analysis
- Logins, teams, sharing
- Paid data (Sportradar, Second Spectrum) and Hudl/Synergy integrations
- Automatic rosters for G League, EYBL, high school and AAU
- Auto-downloading NBA.com video clips
- Clip cutting or video editing
- Mobile app and deployment
- Deleting action cards

## Possible extras (only if time allows)
- Printable one-page game plan
- "Regenerate this section"
- My Team profile per game

## Implementation notes

- **AI modes:** with `GEMINI_API_KEY` set, Gemini does the work. Without a key the app runs in
  **demo mode**: the AI returns sample analysis built from the roster, so every screen can be tried.
  A "Demo mode" badge shows in the top bar.
- **Clip analysis:** the clip is uploaded to Gemini's Files API, analyzed, then deleted from Gemini and
  from disk. Up to 8 evidence stills per clip are saved with ffmpeg first.
- **Report:** rebuilt after each upload batch, or with "Rebuild report" (e.g. after changing My Team or
  the roster). If a rebuild fails, the previous report stays on screen.
- **Card order:** cards have stable keys (`team`, `player:<jersey>`, `action:<name>`), so the order the
  coach sets is kept per game, across rebuilds and reloads.
- **Chat proposals:** the AI can propose a new game plan or My Team profile; nothing changes until the
  coach clicks Apply.
