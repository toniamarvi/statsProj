"""Demo AI: realistic sample output with no API key, so the whole app can be clicked through.

The text is generic sample content built from the roster. It is not real analysis of the film.
"""

from app.ai.base import ChatInput, ClipInput, ReportInput, RosterLine
from app.ai.schemas import (
    CardDraft,
    ChatDraft,
    ClipAnalysisDraft,
    GamePlan,
    Matchup,
    ObservationDraft,
    PlayerReportDraft,
    ProfileDraft,
    ReportDraft,
    RosterDraft,
    RosterEntryDraft,
    ShotDraft,
    TeamTendencies,
)

STARTER_TEMPLATES = [
    (
        "Ball screen, high",
        "Rejects the screen going left when the big sets it high; pull-up three when you drop.",
        "Ice ball screens to the sideline; big at the level, no drop. Make him finish over length.",
    ),
    (
        "Pin-down / flare",
        "Curls hard to the middle off pin-downs; catch-and-shoot when the defender trails.",
        "Top-lock him and force the backdoor; help early from the nail.",
    ),
    (
        "Short roll",
        "Sets the screen and short-rolls; looks for the weak-side corner when the help tags.",
        "Hedge and recover; low man tags the roll, X-out to the corner shooter.",
    ),
    (
        "Corner spot-up",
        "Lifts from the corner to the wing on drives and lets it fly on the kick-out.",
        "No help off this player. Short closeouts with a high hand, run him off the line.",
    ),
    (
        "Post seal / dump-off",
        "Seals deep on the weak side and finishes dump-off passes at the rim.",
        "Front the post on the strong side; weak-side big stays home, wall up at the rim.",
    ),
]


class DemoAI:
    name = "demo"

    def analyze_clip(self, clip: ClipInput) -> ClipAnalysisDraft:
        players = clip.roster or [RosterLine("", "", False)]
        length = clip.duration_sec or 30.0
        actions = [
            (
                "pick_and_roll",
                "Ball screen at the top; ball handler rejects and pulls up",
                "made 3",
            ),
            ("spot_up", "Kick-out to the weak-side wing after a paint touch", "missed 3"),
            ("transition", "Push after a defensive rebound, early drag screen", "layup"),
        ]
        observations = [
            ObservationDraft(
                timestamp_sec=round(length * (i + 1) / (len(actions) + 1), 1),
                player_jersey=players[i % len(players)].jersey,
                player_name=players[i % len(players)].name,
                action_type=kind,
                description=desc,
                outcome=outcome,
            )
            for i, (kind, desc, outcome) in enumerate(actions)
        ]
        return ClipAnalysisDraft(
            summary="Sample analysis: a ball screen, a kick-out three and a transition push.",
            possessions=3,
            observations=observations,
            team_notes=["Sample: they push pace after defensive rebounds."],
            shots=_sample_shots(players, length),
        )

    def build_report(self, report: ReportInput) -> ReportDraft:
        evidence = report.observation_ids[:2]
        sources = _sources(len(report.observation_ids), report.has_stats)
        cards = [_team_card(evidence, sources)]
        starters = [p for p in report.roster if p.is_starter]
        bench = [p for p in report.roster if not p.is_starter][:3]
        for i, player in enumerate(starters):
            cards.append(_player_card("starter", player, i, evidence, sources))
        for i, player in enumerate(bench):
            cards.append(_player_card("bench", player, i + 3, [], sources))
        cards.append(
            CardDraft(
                kind="action",
                title="Horns into Spain pick-and-roll",
                player_jersey="",
                player_name="",
                action="Horns entry, back screen on the roller's defender",
                tendency="Late-clock go-to set; ends in a lob or a pop three.",
                counter="Switch the back screen with matching size; top-side help on the lob.",
                seen=2,
                opportunities=5,
                confidence="low",
                sources=sources,
                evidence_ids=evidence[:1],
            )
        )
        reports = [_player_report(p) for p in starters + bench]
        return ReportDraft(
            summary=(
                f"Sample report for {report.opponent}. Add a Gemini API key for real analysis of "
                "your film. Their offense runs through high ball screens and spacing for kick-out "
                "threes."
            ),
            cards=cards,
            player_reports=reports,
            team_tendencies=TeamTendencies(
                sets=["High ball screen", "Horns", "Pin-downs for shooters"],
                pace="Above average; they push after defensive rebounds.",
                transition="Early drag screens and corner sprints.",
                defenses=["Switch 1-4", "Drop with the center"],
                other=["Sample data"],
            ),
            matchup_adjustments=[
                "Against strong perimeter defense they shift to more post touches and offensive "
                "rebounding.",
                "Expect them to hunt switches onto your smallest guard late in the clock.",
            ],
            game_plan=_default_plan(starters),
        )

    def chat(self, chat: ChatInput) -> ChatDraft:
        text = chat.message.lower()
        if "zone" in text:
            base = chat.profile or {"pace": "moderate", "defensive_scheme": "man_switch"}
            profile = {**base, "defensive_scheme": "zone_2_3"}
            return ChatDraft(
                reply="Got it. A 2-3 zone changes the plan: they will flash the high post and "
                "shoot over the top. I'd update your team profile so future analysis assumes zone.",
                proposal_type="team_profile",
                proposal_summary="Set your main defense to a 2-3 zone.",
                game_plan=None,
                team_profile=ProfileDraft(**_profile_fields(profile)),
            )
        if any(w in text for w in ("plan", "change", "adjust", "instead")) and chat.game_plan:
            plan = chat.game_plan.model_copy(deep=True)
            plan.defensive_keys = [
                "Switch everything 1-4 to stay attached to shooters.",
                *plan.defensive_keys,
            ][:6]
            return ChatDraft(
                reply="Here is an adjusted plan that leans on switching to stay with shooters.",
                proposal_type="game_plan",
                proposal_summary="Add 'switch 1-4' as the first defensive key.",
                game_plan=plan,
                team_profile=None,
            )
        return ChatDraft(
            reply="(Demo mode) Based on the sample report: they go to the high ball screen most "
            "late in the clock, and their bench shooters are the swing factor. Add a Gemini API "
            "key to get real answers about your film.",
            proposal_type="none",
            proposal_summary="",
            game_plan=None,
            team_profile=None,
        )

    def read_roster(self, data: bytes, mime_type: str) -> RosterDraft:
        sample = [("1", "Sample Guard", "G"), ("3", "Sample Wing", "F"), ("5", "Sample Big", "C")]
        return RosterDraft(
            players=[
                RosterEntryDraft(jersey=j, name=n, position=pos, is_starter=False)
                for j, n, pos in sample
            ]
        )


def _sources(observations: int, has_stats: bool) -> str:
    parts = [f"{observations} film observations"] if observations else []
    if has_stats:
        parts.append("season stats")
    return " + ".join(parts) or "sample data"


def _team_card(evidence: list[str], sources: str) -> CardDraft:
    return CardDraft(
        kind="team",
        title="How they play teams like yours",
        player_jersey="",
        player_name="",
        action="Offense against strong perimeter defenses",
        tendency="They stop settling for threes and attack the offensive glass and the post.",
        counter="Gang rebound with all five; dig on post touches from the ball side.",
        seen=None,
        opportunities=None,
        confidence="low",
        sources=sources,
        evidence_ids=evidence,
    )


def _player_card(
    kind: str, player: RosterLine, index: int, evidence: list[str], sources: str
) -> CardDraft:
    action, tendency, counter = STARTER_TEMPLATES[index % len(STARTER_TEMPLATES)]
    label = player.name or f"#{player.jersey}"
    return CardDraft(
        kind=kind,
        title=label,
        player_jersey=player.jersey,
        player_name=player.name,
        action=action,
        tendency=tendency,
        counter=counter,
        seen=3 + index % 3,
        opportunities=6,
        confidence=("medium", "low", "high")[index % 3],
        sources=sources,
        evidence_ids=evidence[index % 2 :][:1] if evidence else [],
    )


def _player_report(player: RosterLine) -> PlayerReportDraft:
    return PlayerReportDraft(
        player_jersey=player.jersey,
        player_name=player.name,
        is_starter=player.is_starter,
        role="Primary creator" if player.is_starter else "Rotation shooter",
        favorite_spots="Left wing, top of the key",
        strong_hand="Right",
        shot_profile="Pull-up threes off the bounce, floaters in the lane",
        how_to_guard="Crowd him early, force him left, contest without fouling.",
    )


def _default_plan(starters: list[RosterLine]) -> GamePlan:
    matchups = [
        Matchup(
            opponent_player=p.name or f"#{p.jersey}",
            assignment="Your best on-ball defender; stay attached through screens.",
        )
        for p in starters[:2]
    ]
    return GamePlan(
        defensive_keys=[
            "Ice side ball screens; no middle drives.",
            "Run shooters off the line; make them put it on the floor.",
            "Gang rebound: all five hit a body.",
        ],
        offensive_keys=[
            "Attack their drop big with pull-ups and floaters.",
            "Push after makes; they're slow getting back.",
            "Post your best mismatch when they switch.",
        ],
        matchups=matchups,
    )


def _profile_fields(profile: dict) -> dict:
    keys = ProfileDraft.model_fields.keys()
    return {k: profile.get(k, [] if k in ("strengths", "weaknesses") else "") for k in keys}


_SAMPLE_ZONES = (
    ("rim", True),
    ("wing3_left", False),
    ("mid_right", True),
    ("corner3_right", True),
    ("paint", False),
    ("top3", True),
    ("rim", True),
    ("wing3_right", False),
)


def _sample_shots(players: list[RosterLine], length: float) -> list[ShotDraft]:
    """A spread of sample shots across the roster so shot charts have something to show."""
    shooters = [p for p in players if p.is_starter] or players
    return [
        ShotDraft(
            timestamp_sec=round(length * (i + 1) / (len(_SAMPLE_ZONES) + 1), 1),
            player_jersey=shooters[(i * 3) % len(shooters)].jersey,
            zone=zone,
            made=made,
        )
        for i, (zone, made) in enumerate(_SAMPLE_ZONES)
    ]
