"""Shot zones, NBA zone mapping, starter shot charts and the column migration."""

from sqlalchemy import create_engine, inspect, text

from app import db
from app.ai.schemas import ShotDraft
from app.models import Level
from app.nba import parse
from app.services import shot_charts
from app.services.clips import _shots
from app.services.context import roster
from app.shots import clean_zone, nba_zone
from tests.factories import add_done_clip, add_stats, make_game


def test_zone_names_are_normalized_and_unknown_ones_dropped():
    assert clean_zone("Left Corner 3") == "corner3_left"
    assert clean_zone("restricted area") == "rim"
    assert clean_zone("TOP3") == "top3"
    assert clean_zone("half court heave") is None


def test_nba_zones():
    assert nba_zone("Restricted Area", "Center(C)") == "rim"
    assert nba_zone("Mid-Range", "Left Side Center(LC)") == "mid_left"
    assert nba_zone("Above the Break 3", "Center(C)") == "top3"
    assert nba_zone("Above the Break 3", "Right Side Center(RC)") == "wing3_right"
    assert nba_zone("Backcourt", "Back Court(BC)") is None


def test_nba_shot_chart_is_tallied_per_player():
    rows = [
        {
            "PLAYER_ID": 7,
            "SHOT_ZONE_BASIC": "Restricted Area",
            "SHOT_ZONE_AREA": "Center(C)",
            "SHOT_MADE_FLAG": 1,
        },
        {
            "PLAYER_ID": 7,
            "SHOT_ZONE_BASIC": "Restricted Area",
            "SHOT_ZONE_AREA": "Center(C)",
            "SHOT_MADE_FLAG": 0,
        },
        {
            "PLAYER_ID": 9,
            "SHOT_ZONE_BASIC": "Left Corner 3",
            "SHOT_ZONE_AREA": "Left Side(L)",
            "SHOT_MADE_FLAG": 1,
        },
    ]
    assert parse.shot_zones({"Shot_Chart_Detail": rows}) == {
        "7": {"rim": [1, 2]},
        "9": {"corner3_left": [1, 1]},
    }


def test_clip_shots_keep_known_zones_only():
    shots = _shots(
        [
            ShotDraft(timestamp_sec=1, player_jersey="#30", zone="top 3", made=True),
            ShotDraft(timestamp_sec=2, player_jersey="30", zone="logo", made=True),
        ]
    )
    assert shots == [{"jersey": "30", "zone": "top3", "made": True, "timestamp_sec": 1}]


def test_starter_charts_merge_nba_season_and_clips(session):
    game = make_game(session, level=Level.nba)
    add_stats(session, game)
    players = roster(session, game.id)
    curry = next(p for p in players if p.jersey == "30")
    curry.nba_player_id = 201939
    session.add(curry)
    clip = add_done_clip(session, game)
    clip.shots = [{"jersey": "30", "zone": "top3", "made": True, "timestamp_sec": 1.0}]
    session.add(clip)
    from app.models import NbaStats

    stats = session.get(NbaStats, game.id)
    stats.data = {**stats.data, "shot_zones": {"201939": {"top3": [2, 5], "rim": [3, 4]}}}
    session.add(stats)
    session.commit()

    charts = shot_charts.for_starters(roster(session, game.id), [clip], stats)
    assert len(charts) == 5
    chart = next(c for c in charts if c.jersey == "30")
    assert chart.sources == ["NBA season", "Clips"]
    assert {z.zone: (z.made, z.attempts) for z in chart.zones} == {"rim": (3, 4), "top3": (3, 6)}
    assert (chart.made, chart.attempts) == (6, 10)


def test_dashboard_includes_shot_charts(client, session):
    game = make_game(session)
    body = client.get(f"/api/games/{game.id}/dashboard").json()
    assert [c["jersey"] for c in body["shot_charts"]] == ["30", "23", "5", "8", "15"]


def test_old_database_gets_new_columns(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE clip (id INTEGER PRIMARY KEY, game_id INTEGER)"))
    db.init_db(engine)
    assert "shots" in {c["name"] for c in inspect(engine).get_columns("clip")}
