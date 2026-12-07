"""Live Simulation: quiz reps built from the scouting report's team and starter cards.

Each rep plays a possession from the defender's point of view, pauses, and asks what the opponent
is most likely to do (the card's tendency) and what the counter is (the card's counter). Wrong
answers come from other plausible outcomes and other cards' counters. No AI call is needed.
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

OUTCOME_TEXT = {
    "drive_left": "Drives left to the rim",
    "drive_right": "Drives right to the rim",
    "pull_up": "Pulls up for a jumper",
    "roll": "Hits the screener rolling to the rim",
    "pop": "Screener pops out for a jumper",
    "kick_out": "Kicks it out to an open shooter",
    "shoot": "Catches and shoots right away",
    "post_score": "Backs down and scores in the post",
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

FALLBACK_COUNTERS = [
    "Go under every screen and sag into the paint",
    "Switch everything and stay home on shooters",
    "Double-team as soon as the ball crosses half court",
]


def build(session: Session, game: Game) -> Simulation:
    report = report_service.get_report(session, game.id)
    players = roster(session, game.id)
    starters = [p for p in players if p.is_starter]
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
    counters = [c.counter for c in data.cards if c.counter]
    tendencies = [(c.tendency, _outcome_of_card(c)) for c in data.cards if c.tendency]
    reps = [_scenario(c, starters, counters, tendencies) for c in cards]
    reps = [r for r in reps if r is not None]
    if not reps:
        return base.model_copy(update={"reason": "The report has no cards to practice yet."})
    return base.model_copy(update={"ready": True, "scenarios": reps})


def _outcome_of_card(card: Card) -> str:
    text = f"{card.action} {card.tendency}".lower()
    return outcome_of(text, play_type(text))


def _scenario(
    card: Card,
    starters: list[Player],
    counters: list[str],
    tendencies: list[tuple[str, str]],
) -> SimScenario | None:
    if not card.counter:
        return None
    text = f"{card.action} {card.tendency}".lower()
    play = play_type(text)
    outcome = outcome_of(text, play)
    handler = _jersey(card) or _guard(starters) or "1"
    screener = _big(starters, exclude=handler) if play == "pick_and_roll" else None
    rng = random.Random(card.key)

    right = card.tendency or card.action
    # Wrong answers: this opponent's other tendencies first (so every option sounds real),
    # then generic outcomes that differ from what actually happens.
    real = [t for t, o in dict.fromkeys(tendencies) if t != right and o != outcome]
    rng.shuffle(real)
    generic = [OUTCOME_TEXT[o] for o in PLAY_OUTCOMES[play] if o != outcome]
    rng.shuffle(generic)
    options = _shuffle(rng, right, (real + generic)[:2])

    other = [c for c in dict.fromkeys(counters) if c != card.counter]
    rng.shuffle(other)
    decoys = (other + FALLBACK_COUNTERS)[:2]
    counter_options = _shuffle(rng, card.counter, decoys)

    return SimScenario(
        key=f"sim:{card.key}",
        card_key=card.key,
        title=card.title,
        play=play,
        outcome=outcome,
        handler=handler,
        screener=screener,
        you_guard=handler,
        question=_question(play, handler, screener),
        options=options,
        answer="a",
        counter_question="What's your counter?",
        counter_options=counter_options,
        counter_answer="a",
        why=_why(card),
        confidence=card.confidence,
    ).model_copy(update=_answers(options, right, counter_options, card.counter))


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


def _question(play: str, handler: str, screener: str | None) -> str:
    h = f"#{handler}"
    return {
        "pick_and_roll": f"#{screener or '?'} sets a ball screen for {h}. What happens next?",
        "isolation": f"{h} clears out and attacks you one-on-one. What's coming?",
        "spot_up": f"The ball swings to {h} on the wing. What does {h} do?",
        "post_up": f"{h} seals you on the block. What's the move?",
        "transition": f"{h} pushes it in transition. What's the play?",
        "off_screen": f"{h} comes off a screen. What happens?",
    }[play]


def _why(card: Card) -> str:
    if card.seen is not None and card.opportunities:
        return f"Seen in {card.seen} of {card.opportunities} possessions"
    return card.sources or "From the scouting report"


def _shuffle(rng: random.Random, right: str, wrong: list[str]) -> list[SimOption]:
    texts = [right, *[w for w in wrong if w != right]]
    rng.shuffle(texts)
    return [SimOption(id="abc"[i], text=t) for i, t in enumerate(texts)]


def _answers(options, right: str, counter_options, counter: str) -> dict:
    return {
        "answer": next(o.id for o in options if o.text == right),
        "counter_answer": next(o.id for o in counter_options if o.text == counter),
    }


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
