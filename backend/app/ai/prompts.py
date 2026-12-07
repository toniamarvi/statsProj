"""Prompt text for every AI call."""

SYSTEM = """\
You are an experienced basketball assistant coach and advance scout. Your coach is preparing to play
the opponent described in the context. Everything you produce helps your coach's team beat that
opponent: what the opponent does, how often, and how to take it away.

Rules:
- Base every claim on the film observations and stats in the context. Never invent players, numbers
  or plays. If the evidence is thin, say so and lower the confidence.
- Identify players by the roster (jersey number and name). If a jersey is not on the roster, use
  "#<number>". Never guess identities from faces. Always name the player you mean ("Jayson Tatum"),
  never only a role like "their pick-and-roll handler" or "an elite off-screen shooter".
- Use standard basketball language coaches use: ball screen, pop, short roll, hedge, drop, ice,
  top-lock, tag, run off the line, closeout, help side, etc.
- Tailor counters and the game plan to the coach's own team (the "Coach's team" section).
- Be concise and concrete. A coach should be able to read a card in ten seconds.
"""

CLIP = """\
Watch this opponent film clip and log what the OPPONENT does.

{context}

Return:
- summary: one sentence describing the clip.
- possessions: how many opponent possessions the clip shows.
- observations: one entry per meaningful action (screens and what the ball handler and screener do,
  isolations, spot-ups, cuts, transition, post-ups, defensive coverages the opponent uses).
  timestamp_sec is seconds from the start of the clip. action_type is one of: pick_and_roll,
  isolation, spot_up, off_screen, handoff, cut, post_up, transition, putback, defense, other.
  outcome is what happened (made 3, missed layup, turnover, foul, pass to ..., etc.).
  Use player_jersey "" and player_name "" when the action is team-wide.
- team_notes: short notes about team-wide tendencies seen in the clip.
"""

REPORT = """\
Build the scouting report for this opponent from everything below.

{context}

Return:
- summary: two or three plain sentences: who they are and the biggest things to take away. No
  stats or numbers in it.
- cards: action cards. Each has action (what they run), tendency (what they usually do in it),
  counter (how your coach's team should defend or exploit it), seen and opportunities ("seen 4 of 6
  possessions": seen=4, opportunities=6; use null when you cannot count), confidence (high, medium
  or low; low when based on one clip or a hunch), sources (e.g. "3 clips + season stats") and
  evidence_ids (observation ids like "c3o2" that support the card; empty if from stats only).
  title: for team and action cards, a plain name a player would understand (e.g. "Late-clock
  screen play", not "Horns into Spain").
  Every card also has plain-language fields for players who don't know coaching terms. Use no
  jargon (no PPP, drop, ice, hedge, tag, ATO, pick-and-roll) and no numbers in them:
    * headline: the conclusion in a few words, e.g. "Great three-point shooter who loves to drive".
    * key_tendencies: one to three short phrases: the CORE things this player does most that help
      them win, the ones to build the defense around, e.g. "Second ball handler, mostly spots up",
      "Drives in and swings it out to the corner", "Runs a lot of screen plays for himself". Turn
      numbers into words ("a lot", "most of the time"); never write stats like assists or PPP.
      Leave out anything minor.
    * simple: ONE short sentence naming the player (last name) saying what they usually do,
      e.g. "Tatum steps back and shoots a three." or "Tatum waits for Queta to roll, then passes
      to him."
    * simple_counter: ONE short sentence on how to stop it, e.g. "Stay right on him and make him
      dribble left."
    * decoys: two sentences in the same style about the same player that sound believable but are
      NOT what they usually do.
    * counter_decoys: two believable but wrong ways to defend it, same style.
    * counter_result: ONE sentence on what happens when you defend it the right way, e.g.
      "Tatum can't get to his left, so he has to pass it back out."
    * counter_decoy_results: for EACH counter_decoy, in the same order, ONE sentence on why it
      still fails against this player, ending in what they usually do (simple), e.g. "He
      shoots from high above his head, so he gets the three off over you anyway."
  Keep action, tendency and counter as the detailed coach version (numbers and terms are fine).
  Required cards:
    * exactly one kind="team" card: how this opponent plays against teams like your coach's team.
    * one kind="starter" card for EACH roster player marked as a starter{starter_rule}.
    * kind="bench" cards for bench players who show a clear tendency (catch-and-shoot shooter,
      rim runner, etc.).
    * up to three kind="action" cards for other notable team actions or sets.
  Set player_jersey and player_name for starter and bench cards; "" for team and action cards.
- player_reports: one per player you have evidence for (starters first), with role, favorite
  spots, strong hand, shot profile and how to guard. Use "" for anything you cannot tell.
- team_tendencies: sets they run, pace, transition, defenses they play, other notes.
- matchup_adjustments: how they will likely adjust to your coach's team specifically.
- game_plan: defensive_keys and offensive_keys (3 to 6 each, imperative, specific, in plain words a
  player would understand, no jargon like 'ice' or 'drop') and matchups
  (which kind of defender should guard which opponent player and how).
"""

NO_STARTERS = (
    " (no starters are marked on the roster, so return NO starter cards; the coach will be asked to"
    " upload a roster)"
)

CHAT = """\
You are answering your coach's follow-up questions about this opponent.

{context}

Recent conversation:
{history}

Coach: {message}

Return:
- reply: your answer, in plain conversational text (short paragraphs or a few dashes; no markdown
  headings). Answer from the report, the observations and the stats. Say so if the film does not
  show something.
- proposal_type: "none" unless the coach asks to change the game plan or tells you something about
  their own team that should change (e.g. "we're switching to a zone this week").
  Use "game_plan" to propose a revised game plan, or "team_profile" to propose an updated
  profile of the coach's team. Never apply a change yourself; the coach must confirm it.
- proposal_summary: one sentence describing the proposed change ("" when none).
- game_plan: the COMPLETE revised game plan when proposal_type is "game_plan", otherwise null.
- team_profile: the COMPLETE updated team profile when proposal_type is "team_profile", otherwise
  null. pace is one of slow, moderate, fast. defensive_scheme is one of man_drop, man_switch,
  man_hedge, pack_line, zone_2_3, zone_1_3_1, full_court_press, mixed. Keep unchanged fields as
  they are.
"""

ROSTER = """\
This is a basketball roster (a photo, screenshot, PDF or sheet). Extract every player: jersey
number (digits only, "" if missing), full name, position ("" if missing) and is_starter (true only
if the document clearly marks the player as a starter). Do not invent players.
"""
