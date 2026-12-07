from app.ai.schemas import CardDraft, GamePlan, ReportDraft, TeamTendencies
from app.models import Level
from app.report_schema import Evidence
from app.services import report as report_service
from app.services.context import roster
from tests.factories import add_done_clip, add_stats, make_game


def card(kind, jersey="", name="", title="t", seen=None, opps=None, ev=(), conf="medium"):
    return CardDraft(
        kind=kind,
        title=title,
        player_jersey=jersey,
        player_name=name,
        action="a",
        tendency="t",
        counter="c",
        headline="h",
        key_tendencies=["Swings it to the corner (18 APG)", "Drives a lot"],
        simple="plain",
        simple_counter="stop it",
        decoys=["d1", "d2"],
        counter_decoys=["c1", "c2"],
        counter_result="stopped",
        counter_decoy_results=["r1", "r2"],
        seen=seen,
        opportunities=opps,
        confidence=conf,
        sources="s",
        evidence_ids=list(ev),
    )


def draft(cards):
    return ReportDraft(
        summary="s",
        cards=cards,
        player_reports=[],
        team_tendencies=TeamTendencies(sets=[], pace="", transition="", defenses=[], other=[]),
        matchup_adjustments=[],
        game_plan=GamePlan(defensive_keys=["d"], offensive_keys=["o"], matchups=[]),
    )


def test_cards_are_normalized_against_the_roster(session):
    game = make_game(session)
    players = roster(session, game.id)
    evidence = {"c1o1": Evidence(clip_id=1, timestamp_sec=2.0, frame_url="/f.jpg")}
    data = report_service.to_report_data(
        draft(
            [
                card("action", title="Horns Twist"),
                card(
                    "bench", jersey="30", name="Stephen Curry", seen=4, opps=6, ev=["c1o1", "nope"]
                ),
                card("starter", jersey="11"),  # bench player called a starter
                card("team"),
                card("team"),  # a second team card becomes an action card
                card("STARTER", name="Green", seen=7, opps=3, conf="certain"),  # last-name match
            ]
        ),
        players,
        evidence,
        clip_count=1,
        has_stats=False,
    )

    assert [c.key for c in data.cards] == [
        "team",
        "player:30",
        "player:23",
        "action:horns-twist",
        "action:t",
    ]
    curry = data.cards[1]
    assert curry.kind == "starter" and curry.player == "#30 Stephen Curry"
    assert (curry.seen, curry.opportunities) == (4, 6)
    assert [e.frame_url for e in curry.evidence] == ["/f.jpg"]
    green = data.cards[2]
    assert (green.seen, green.opportunities, green.confidence) == (None, None, "low")
    assert [c.key for c in data.bench_cards] == ["player:11"]
    assert data.needs_roster is False


def test_no_starters_means_no_starter_cards_and_needs_roster(session):
    game = make_game(session, starters=False)
    data = report_service.to_report_data(
        draft([card("starter", jersey="30")]), roster(session, game.id), {}, 1, False
    )
    assert data.needs_roster is True
    assert data.cards == [] and data.bench_cards[0].key == "player:30"


def test_card_order_is_saved_per_game_and_survives_rebuilds(client, session, fake_ai):
    g1, g2 = make_game(session), make_game(session)
    for g in (g1, g2):
        add_done_clip(session, g)
        assert client.post(f"/api/games/{g.id}/report").status_code == 202

    keys1 = [
        c["key"]
        for c in client.get(f"/api/games/{g1.id}/dashboard").json()["report"]["data"]["cards"]
    ]
    reordered = list(reversed(keys1))
    assert client.put(f"/api/games/{g1.id}/card-order", json={"keys": reordered}).status_code == 200

    def keys(g):
        return [
            c["key"]
            for c in client.get(f"/api/games/{g.id}/dashboard").json()["report"]["data"]["cards"]
        ]

    assert keys(g1) == reordered
    assert keys(g2) == keys1  # the other game keeps its own order
    client.post(f"/api/games/{g1.id}/report")  # rebuild
    assert keys(g1) == reordered
    bad = client.put(f"/api/games/{g1.id}/card-order", json={"keys": ["player:999"]})
    assert bad.status_code == 400


def test_report_failure_keeps_previous_report(client, session, fake_ai):
    game = make_game(session)
    add_done_clip(session, game)
    client.post(f"/api/games/{game.id}/report")
    fake_ai.fail_report = True
    client.post(f"/api/games/{game.id}/report")
    report = client.get(f"/api/games/{game.id}/dashboard").json()["report"]
    assert report["status"] == "failed" and report["error"] == "fake report failure"
    assert report["data"]["cards"], "previous report is still shown"


def test_nba_report_from_stats_only(client, session, fake_ai):
    game = make_game(session, level=Level.nba)
    add_stats(session, game)
    assert client.post(f"/api/games/{game.id}/report").status_code == 202
    data = client.get(f"/api/games/{game.id}/dashboard").json()["report"]["data"]
    assert data["used_nba_stats"] is True and data["clip_count"] == 0
    assert "NBA season stats" in fake_ai.last_report_input.context


def test_context_includes_profile_roster_and_observations(client, session, fake_ai):
    client.put("/api/profile", json={"team_name": "Eagles", "strengths": ["Perimeter D"]})
    game = make_game(session)
    add_done_clip(session, game)
    client.post(f"/api/games/{game.id}/report")
    ctx = fake_ai.last_report_input.context
    assert "Coach's team: Eagles" in ctx and "Perimeter D" in ctx
    assert "Starters: #30 Stephen Curry" in ctx
    assert "[c1o1]" in ctx


def test_card_face_drops_stat_asides():
    from app.services.report import plain

    assert plain("Swings it to the corner (18 APG)") == "Swings it to the corner"
    assert plain("Secondary handler (30% of possessions, 1.1 PPP) who spots up") == (
        "Secondary handler who spots up"
    )
    assert plain("Plays hard (always)") == "Plays hard (always)"
