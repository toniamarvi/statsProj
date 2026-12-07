# ruff: noqa: E501  (sample report text reads better unwrapped)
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
    TeamTendencies,
)

# Detailed coach version + plain version ({n} = the player's last name) for each sample starter.
STARTER_TEMPLATES = [
    {
        "action": "Ball screen, high",
        "tendency": "Rejects the screen going left when the big sets it high; pull-up three when you drop.",
        "counter": "Ice ball screens to the sideline; big at the level, no drop. Make him finish over length.",
        "headline": "Scoring guard who likes to go left",
        "key_tendencies": [
            "Runs a lot of screen plays for himself",
            "Waves off the screen and goes left",
            "Shoots the three if you back off",
        ],
        "simple": "{n} waves off the screen and drives left.",
        "simple_counter": "Sit on his left hand and make him go right.",
        "decoys": ["{n} uses the screen and passes to the big.", "{n} stops and shoots a three."],
        "counter_decoys": ["Back off and give him room.", "Send a second defender at him."],
        "counter_result": "{n} can't get to his left, so he has to pass it back out.",
        "counter_decoy_results": [
            "With all that room, {n} still gets to his left and scores.",
            "{n} goes left before the second defender gets there and scores.",
        ],
    },
    {
        "action": "Pin-down / flare",
        "tendency": "Curls hard to the middle off pin-downs; catch-and-shoot when the defender trails.",
        "counter": "Top-lock him and force the backdoor; help early from the nail.",
        "headline": "Great shooter coming off screens",
        "key_tendencies": ["Runs off screens to get open", "Shoots as soon as he catches it"],
        "simple": "{n} runs off a screen, catches it and shoots right away.",
        "simple_counter": "Stay glued to him and don't let him catch it at the top.",
        "decoys": ["{n} drives all the way to the basket.", "{n} posts up near the basket."],
        "counter_decoys": [
            "Go under the screen and wait for him.",
            "Leave him to help on the ball.",
        ],
        "counter_result": "{n} can't catch it where he wants, so they have to start over.",
        "counter_decoy_results": [
            "Going under gives {n} room, and he makes the shot right away.",
            "Nobody is near {n} when he catches it, and he makes the shot.",
        ],
    },
    {
        "action": "Short roll",
        "tendency": "Sets the screen and short-rolls; looks for the weak-side corner when the help tags.",
        "counter": "Hedge and recover; low man tags the roll, X-out to the corner shooter.",
        "headline": "Big man who passes well after he sets a screen",
        "key_tendencies": [
            "Sets the screen, catches it in the middle",
            "Swings it out to the open corner",
        ],
        "simple": "{n} sets a screen, catches it in the middle and passes to the open corner.",
        "simple_counter": "Step up on him in the middle and have the corner ready to rotate.",
        "decoys": ["{n} shoots a three after the screen.", "{n} drives from the top himself."],
        "counter_decoys": ["Stay home and let him catch it.", "Switch a guard onto him."],
        "counter_result": "{n} catches it with a defender in his face and the corner is covered, so they reset.",
        "counter_decoy_results": [
            "{n} catches it in the middle with time and finds the open corner.",
            "{n} passes over the smaller guard to the open corner.",
        ],
    },
    {
        "action": "Corner spot-up",
        "tendency": "Lifts from the corner to the wing on drives and lets it fly on the kick-out.",
        "counter": "No help off this player. Short closeouts with a high hand, run him off the line.",
        "headline": "Spot-up shooter who punishes help",
        "key_tendencies": [
            "Waits in the corner, then moves up to the wing",
            "Shoots the moment the ball comes back out",
        ],
        "simple": "{n} moves up from the corner and shoots when the ball comes back out.",
        "simple_counter": "Don't leave him to help; run at him with a hand up.",
        "decoys": ["{n} cuts to the basket for a layup.", "{n} drives and passes back out."],
        "counter_decoys": [
            "Help on the drive and recover late.",
            "Give him space and guard the drive.",
        ],
        "counter_result": "{n} is covered when the ball comes out, so there's no open shot.",
        "counter_decoy_results": [
            "You're too late getting back, and {n} makes the three.",
            "With space, {n} doesn't need to drive; he just shoots and makes it.",
        ],
    },
    {
        "action": "Post seal / dump-off",
        "tendency": "Seals deep on the weak side and finishes dump-off passes at the rim.",
        "counter": "Front the post on the strong side; weak-side big stays home, wall up at the rim.",
        "headline": "Strong finisher right at the basket",
        "key_tendencies": ["Gets deep position near the basket", "Scores off quick passes inside"],
        "simple": "{n} gets deep position near the basket and scores off a quick pass.",
        "simple_counter": "Get in front of him and keep him away from the basket.",
        "decoys": ["{n} steps out and shoots a jumper.", "{n} sets a screen at the top."],
        "counter_decoys": [
            "Play behind him and let him catch it.",
            "Leave him to guard a shooter.",
        ],
        "counter_result": "{n} can't get the ball near the basket, so the pass goes back out.",
        "counter_decoy_results": [
            "{n} catches it right under the basket and scores.",
            "Nobody is near the basket, and {n} scores off a quick pass.",
        ],
    },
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
                title="Late-clock screen play",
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
                headline="Their go-to play when the shot clock runs down",
                key_tendencies=[
                    "Their big sets a screen at the top",
                    "Ends in a lob or a three for the big",
                ],
                simple="Their big sets a screen, then gets a lob or steps out for a three.",
                simple_counter="Switch the screen and keep a defender near the basket for the lob.",
                decoys=[
                    "They hold it for one player to go one-on-one.",
                    "They pass it inside early.",
                ],
                counter_decoys=["Fight over every screen.", "Back off and protect the paint."],
                counter_result="Nobody gets a lob or an open three, so they run out of time.",
                counter_decoy_results=[
                    "Fighting over the screen leaves the big wide open for the lob.",
                    "Backing off lets the big step out and make the three.",
                ],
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
        headline="Gets physical and crashes the boards against good defenses",
        key_tendencies=[
            "Stop shooting threes and attack the basket",
            "Crash the offensive boards hard",
        ],
        simple="They stop shooting threes and attack the basket and the offensive boards.",
        simple_counter="Everyone boxes out and helps on post-ups.",
        decoys=["They speed up and shoot quick threes.", "They slow down and run the clock."],
        counter_decoys=["Send everyone back on defense.", "Switch every screen."],
        counter_result="They get one shot and no second chances.",
        counter_decoy_results=[
            "Nobody boxes out, so they grab the miss and score.",
            "Switching puts a small guard on their big, and he scores inside.",
        ],
    )


def _player_card(
    kind: str, player: RosterLine, index: int, evidence: list[str], sources: str
) -> CardDraft:
    t = STARTER_TEMPLATES[index % len(STARTER_TEMPLATES)]
    label = player.name or f"#{player.jersey}"
    last = player.name.split()[-1] if player.name else f"#{player.jersey}"
    return CardDraft(
        kind=kind,
        title=label,
        player_jersey=player.jersey,
        player_name=player.name,
        action=t["action"],
        tendency=t["tendency"],
        counter=t["counter"],
        seen=3 + index % 3,
        opportunities=6,
        confidence=("medium", "low", "high")[index % 3],
        sources=sources,
        evidence_ids=evidence[index % 2 :][:1] if evidence else [],
        headline=t["headline"],
        key_tendencies=[x.format(n=last) for x in t["key_tendencies"]],
        simple=t["simple"].format(n=last),
        simple_counter=t["simple_counter"],
        decoys=[d.format(n=last) for d in t["decoys"]],
        counter_decoys=list(t["counter_decoys"]),
        counter_result=t["counter_result"].format(n=last),
        counter_decoy_results=[d.format(n=last) for d in t["counter_decoy_results"]],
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
            assignment="Put your best defender on him and stay with him through screens.",
        )
        for p in starters[:2]
    ]
    return GamePlan(
        defensive_keys=[
            "When they set a screen on the side, push the ball toward the sideline, not the middle.",
            "Run at their shooters so they have to dribble instead of shoot.",
            "All five players box someone out on every shot.",
        ],
        offensive_keys=[
            "Their center stays back on screens, so shoot short jumpers over him.",
            "Run the ball up fast, even after they score; they're slow getting back.",
            "When they switch, get the ball to whoever has the smaller defender.",
        ],
        matchups=matchups,
    )


def _profile_fields(profile: dict) -> dict:
    keys = ProfileDraft.model_fields.keys()
    return {k: profile.get(k, [] if k in ("strengths", "weaknesses") else "") for k in keys}
