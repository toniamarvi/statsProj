# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Basketball coaches and analysts (NBA, G League, college, high school varsity, AAU/EYBL club) scouting an
upcoming opponent in order to beat them. They work from film clips, rosters and box scores, usually
between practices and under time pressure.

## Product Purpose
stats.io (working name; repo is statsProj) automates film study: the coach uploads short clips of the
opponent, the AI finds what the opponent does and how often, and turns it into counters and game plan advice in
one dashboard per game. Success is a usable scouting report and game plan in less time than manual film study.

## Positioning
Every finding is an Action → Tendency → Counter with evidence frames, "seen in X of Y possessions" and a
confidence level, tailored to the coach's own team (My Team profile). An assistant-coach chat proposes
changes that apply only after the coach confirms.

## Capabilities and Constraints
- Games, one per matchup, each with a date. NBA opponents auto-load roster, probable starters and stats.
- Clip upload (~60s each); video deleted after analysis, still frames kept as evidence.
- Key Analysis cards (reorderable, saved per game), Detailed Analysis (bench hidden behind a prompt), Game Plan, chat.
- AI is Google Gemini; demo mode returns sample output without a key. Runs locally, single user, no auth.
- Out of scope: model training, full games, face recognition, live analysis, mobile, deployment.

## Brand Commitments
- Name on all surfaces: **stats.io**.
- Visual direction pinned by the user: Linear-style, light mode, black text, colors limited to black, very
  light gray and dark gray; a Linear-like typeface (Inter); modern, startup-like motion.

## Evidence on Hand
- Pricing (from the user): Free tier to test it out (no limits specified). Type 1, High School and Club:
  $1,000/year, 5 accounts + 30 analyses, $100 per extra analysis beyond 30. Type 2, College and
  Professional: $5,000/year, 10 accounts + unlimited analysis.
- Why it exists: coaches describing the film-study burden in interviews, confirmed through the team's own
  customer discovery and statistical analysis. No figures supplied yet; do not invent any.
- Team: Oluwatoni Amarvi, Reid Berry, Kushal Mul, Ethan Matz.
- No testimonials, customer logos, or usage metrics exist. Product demo data on the landing page is sample data.

## Product Principles
- The AI proposes, the coach decides.
- Show how often and how sure, never a bare claim.
- Built for the coach's own team, not generic stats.
