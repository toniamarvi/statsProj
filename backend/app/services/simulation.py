"""Live Simulation: quiz reps built from the scouting report's cards, in plain words.

Each rep plays a possession from the defender's point of view, pauses, and asks what the opponent
usually does here, then how to stop it. Answers are one plain sentence that names the player.
They come from the card's plain fields (simple, decoys, simple_counter, counter_decoys); reports
made before those fields existed fall back to plain templates. No extra AI call is needed.
"""

import random
import re

from sqlmodel import Session

from app.models import Game, Player
from app.report_schema import Card, ReportData
from app.schemas import SimOption, SimScenario, Simulation
from app.services import report as report_service
from app.services.context import roster

MAX_REPS = 8

# {n}: the player with the ball, {s}: the screener.
OUTCOME_TEXT = {
    "drive_left": "{n} drives left to the basket.",
    "drive_right": "{n} drives right to the basket.",
    "pull_up": "{n} stops and shoots a jumper.",
    "roll": "{n} waits for {s} to roll to the basket, then passes to him.",
    "pop": "{n} passes to {s}, who steps out and shoots.",
    "kick_out": "{n} drives, then passes out to an open shooter.",
    "shoot": "{n} catches it and shoots right away.",
    "post_score": "{n} backs you down and scores near the basket.",
}

# What you see on the replay when your counter is right (STOP) or wrong (FAIL).
STOP_TEXT = {
    "drive_left": "{n} can't get past you, so he has to pass it back out.",
    "drive_right": "{n} can't get past you, so he has to pass it back out.",
    "pull_up": "You're right on him, so {n} can't get a clean shot and passes it out.",
    "roll": "{s} is covered rolling to the basket, so {n} has to pass it back out.",
    "pop": "{s} is covered when he steps out, so there's no open shot.",
    "kick_out": "The shooter is covered, so the ball goes back out to the top.",
    "shoot": "You're on {n} when he catches it, so he can't shoot.",
    "post_score": "{n} can't get close to the basket, so he passes it back out.",
}
FAIL_TEXT = {
    "drive_left": "{n} still gets past you and scores at the basket.",
    "drive_right": "{n} still gets past you and scores at the basket.",
    "pull_up": "{n} still has room, so he stops and makes the jumper.",
    "roll": "{s} is still open rolling to the basket and scores.",
    "pop": "{s} is still open when he steps out and makes the shot.",
    "kick_out": "The shooter is still open and makes it.",
    "shoot": "{n} still gets the shot off and makes it.",
    "post_score": "{n} still backs you down and scores near the basket.",
}

# Outcomes that make believable wrong answers for each play.
PLAY_OUTCOMES = {
    "pick_and_roll": ["pull_up", "roll", "pop", "drive_left", "drive_right", "kick_out"],
    "isolation": ["drive_left", "drive_right", "pull_up", "kick_out"],
    "spot_up": ["shoot", "drive_left", "drive_right", "kick_out"],
    "post_up": ["post_score", "kick_out", "drive_left", "drive_right"],
    "transition": ["drive_left", "drive_right", "kick_out", "pull_up"],
    "off_screen": ["shoot", "drive_left", "pull_up", "kick_out"],
}

# Card text that means the player is the one setting the screen, not using it.
SCREENER_WORDS = ("sets a screen", "sets screens", "sets the screen", "screener", "short roll")

FALLBACK_COUNTERS = [
    "Back off and give him room.",
    "Switch onto whoever has the ball.",
    "Send a second defender at the ball right away.",
]


def build(session: Session, game: Game) -> Simulation:
    report = report_service.get_report(session, game.id)
    starters = [p for p in roster(session, game.id) if p.is_starter]
    base = Simulation(
        game_id=game.id,
        opponent=game.opponent,
        ready=False,
        starters=[p.jersey for p in starters if p.jersey][:5],
    )
    if not report.data:
        return base.model_copy(update={"reason": "Build the scouting report first."})
    data = report_service.ordered(ReportData.model_validate(report.data), game.card_order)
    cards = [c for c in data.cards if c.kind in ("team", "starter", "action")][:MAX_REPS]
    counters = [c.simple_counter for c in data.cards if c.simple_counter]
    reps = [_scenario(c, starters, counters, game.opponent) for c in cards]
    reps = [r for r in reps if r is not None]
    if not reps:
        return base.model_copy(update={"reason": "The report has no cards to practice yet."})
    return base.model_copy(update={"ready": True, "scenarios": reps})


def _scenario(
    card: Card, starters: list[Player], counters: list[str], opponent: str
) -> SimScenario | None:
    if not (card.simple_counter or card.counter):
        return None
    text = f"{card.action} {card.tendency}".lower()
    play = play_type(text)
    outcome = outcome_of(text, play)
    jersey = _jersey(card)
    sets_screen = play == "pick_and_roll" and any(w in text for w in SCREENER_WORDS)
    if sets_screen and jersey:
        # The card is about the screener: you guard him while he screens for a guard.
        screener = jersey
        handler = _guard([p for p in starters if p.jersey != jersey]) or "1"
        outcome = "pop" if "pop" in text else "roll"
    else:
        handler = jersey or _guard(starters) or "1"
        screener = _big(starters, exclude=handler) if play == "pick_and_roll" else None
    you_guard = screener if sets_screen and jersey else handler
    names = {p.jersey: _last(p) for p in starters}
    team_play = card.kind not in ("starter", "bench")
    n = names.get(handler) or f"#{handler}"
    s = (names.get(screener) or f"#{screener}") if screener else "the big"
    rng = random.Random(card.key)

    right = card.simple or OUTCOME_TEXT[outcome].format(n=n, s=s)
    if you_guard != handler:
        question = (
            f"You're guarding {_tag(s, screener)}. He goes up to set a screen for "
            f"{_tag(n, handler)}. What happens next?"
        )
    else:
        question = _question(play, _tag(n, handler), _tag(s, screener), opponent, team_play)
    wrong = card.decoys[:2]
    if len(wrong) < 2:
        others = [o for o in PLAY_OUTCOMES[play] if o != outcome]
        rng.shuffle(others)
        wrong = (wrong + [OUTCOME_TEXT[o].format(n=n, s=s) for o in others])[:2]
    options = _shuffle(rng, right, wrong)

    counter = card.simple_counter or card.counter
    decoys = card.counter_decoys[:2]
    if len(decoys) < 2:
        other = [c for c in dict.fromkeys(counters) if c != counter]
        rng.shuffle(other)
        decoys = (decoys + other + FALLBACK_COUNTERS)[:2]
    results = dict(zip(card.counter_decoys, card.counter_decoy_results))
    results = {d: results.get(d) or FAIL_TEXT[outcome].format(n=n, s=s) for d in decoys}
    results[counter] = card.counter_result or STOP_TEXT[outcome].format(n=n, s=s)
    counter_options = _shuffle(rng, counter, decoys, results)

    return SimScenario(
        key=f"sim:{card.key}",
        card_key=card.key,
        title=card.player if card.kind in ("starter", "bench") and card.player else card.title,
        play=play,
        outcome=outcome,
        handler=handler,
        screener=screener,
        you_guard=you_guard,
        question=question,
        options=options,
        answer=_id_of(options, right),
        counter_question="How do you stop it?",
        counter_options=counter_options,
        counter_answer=_id_of(counter_options, counter),
        why=_why(card),
        confidence=card.confidence,
    )


def play_type(text: str) -> str:
    rules = [
        ("pick_and_roll", ("pick and roll", "pick-and-roll", "ball screen", "screen and", "p&r")),
        ("post_up", ("post",)),
        ("transition", ("transition", "fast break", "push")),
        ("off_screen", ("off screen", "off a screen", "curl", "stagger", "pin-down", "pin down")),
        ("spot_up", ("spot", "catch and shoot", "catch-and-shoot", "kick-out", "three", "3-point")),
        ("pick_and_roll", ("screen",)),
    ]
    for play, words in rules:
        if any(w in text for w in words):
            return play
    return "isolation"


def outcome_of(text: str, play: str) -> str:
    rules = [
        ("pop", ("pop",)),
        ("roll", ("roll",)),
        ("pull_up", ("pull-up", "pull up", "pulls up", "jumper", "mid-range")),
        ("post_score", ("back down", "backs down", "hook", "post")),
        ("drive_left", ("left",)),
        ("drive_right", ("right",)),
        ("kick_out", ("kick", "corner", "swing")),
        ("shoot", ("three", "shoot", "3-point")),
    ]
    # The first action the card describes wins ("rejects going left, then pulls up" = drive left).
    found = [
        (min(text.index(w) for w in words if w in text), i, outcome)
        for i, (outcome, words) in enumerate(rules)
        if outcome in PLAY_OUTCOMES[play] and any(w in text for w in words)
    ]
    return min(found)[2] if found else PLAY_OUTCOMES[play][0]


def _question(play: str, n: str, s: str, opponent: str, team_play: bool) -> str:
    if team_play:
        return f"Watch {opponent} run this. What do they usually do?"
    return {
        "pick_and_roll": f"{s} comes up to set a screen on you for {n}. What happens next?",
        "isolation": f"{n} has the ball and wants to take you one-on-one. What does he do?",
        "spot_up": f"The ball gets passed to {n}. What does he do?",
        "post_up": f"{n} gets the ball near the basket with his back to you. What does he do?",
        "transition": f"{n} is racing the ball up the court. What does he do?",
        "off_screen": f"{n} runs off a teammate's screen to get open. What does he do?",
    }[play]


def _tag(name: str, jersey: str | None) -> str:
    """'Ward (#3)': the name to read, the number to find on the court."""
    if not jersey or name.startswith("#") or name == "the big":
        return name
    return f"{name} (#{jersey})"


def _last(p: Player) -> str:
    return p.name.split()[-1] if p.name.strip() else f"#{p.jersey}"


def _why(card: Card) -> str:
    if card.seen is not None and card.opportunities:
        return f"Seen in {card.seen} of {card.opportunities} possessions"
    return card.sources or "From the scouting report"


def _shuffle(
    rng: random.Random, right: str, wrong: list[str], results: dict[str, str] | None = None
) -> list[SimOption]:
    texts = [right, *[w for w in dict.fromkeys(wrong) if w != right]]
    rng.shuffle(texts)
    results = results or {}
    return [SimOption(id="abc"[i], text=t, result=results.get(t, "")) for i, t in enumerate(texts)]


def _id_of(options: list[SimOption], text: str) -> str:
    return next(o.id for o in options if o.text == text)


def _jersey(card: Card) -> str | None:
    match = re.search(r"#(\w+)", f"{card.player or ''} {card.title}")
    return match.group(1) if match else None


def _guard(starters: list[Player]) -> str | None:
    guards = [p for p in starters if "G" in p.position.upper() and p.jersey]
    pick = guards or [p for p in starters if p.jersey]
    return pick[0].jersey if pick else None


def _big(starters: list[Player], exclude: str) -> str:
    bigs = [
        p
        for p in starters
        if p.jersey and p.jersey != exclude and p.position[:1].upper() in ("C", "F")
    ]
    rest = [p for p in starters if p.jersey and p.jersey != exclude]
    pick = bigs or rest
    return pick[0].jersey if pick else "5"
