from datetime import date

import pytest

from app.errors import BadRequest
from app.models import Level
from app.nba import client as nba
from app.schemas import GameCreate, PlayerIn
from app.services import games as game_service
from tests.fakes import FakeAI

D = date(2027, 1, 15)


def test_nba_game_takes_team_name_and_starts_stats_fetch(client, monkeypatch):
    monkeypatch.setattr(
        nba,
        "fetch_stats",
        lambda team_id: {
            "season": "2026-27",
            "players": [{"name": "Donovan Mitchell"}],
            "play_types": [],
            "player_play_types": [],
            "lineups": [],
        },
    )
    res = client.post(
        "/api/games", json={"level": "nba", "nba_team_id": 1610612739, "game_date": "2027-01-15"}
    )
    assert res.status_code == 201
    game = res.json()
    assert game["opponent"] == "Cleveland Cavaliers"
    dash = client.get(f"/api/games/{game['id']}/dashboard").json()
    assert dash["nba_stats"]["status"] == "ready"
    assert dash["clips_required"] is False
    assert dash["can_build_report"] is True  # NBA: stats alone are enough


def test_nba_stats_failure_is_reported_not_raised(client, monkeypatch):
    def boom(team_id):
        raise nba.NBAError("blocked")

    monkeypatch.setattr(nba, "fetch_stats", boom)
    game = client.post(
        "/api/games", json={"level": "nba", "nba_team_id": 1610612739, "game_date": "2027-01-15"}
    ).json()
    dash = client.get(f"/api/games/{game['id']}/dashboard").json()
    assert dash["nba_stats"]["status"] == "failed"
    assert "blocked" in dash["nba_stats"]["error"]
    assert dash["can_build_report"] is False


def test_non_nba_game_requires_opponent_and_clips(client):
    assert client.post("/api/games", json={"level": "aau"}).status_code == 400
    game = client.post(
        "/api/games", json={"opponent": "Team Elite", "level": "aau", "game_date": "2027-01-15"}
    ).json()
    dash = client.get(f"/api/games/{game['id']}/dashboard").json()
    assert dash["clips_required"] is True
    assert dash["can_build_report"] is False
    assert dash["needs_roster"] is True
    assert client.post(f"/api/games/{game['id']}/report").status_code == 400


def test_nba_game_needs_known_team(session):
    with pytest.raises(BadRequest):
        game_service.create_game(session, GameCreate(level=Level.nba, game_date=D))
    with pytest.raises(BadRequest):
        game_service.create_game(session, GameCreate(level=Level.nba, nba_team_id=1, game_date=D))


def test_games_list_and_unknown_game(client):
    client.post("/api/games", json={"opponent": "B", "level": "other", "game_date": "2027-01-10"})
    client.post("/api/games", json={"opponent": "A", "level": "other", "game_date": "2027-01-03"})
    assert [g["opponent"] for g in client.get("/api/games").json()] == ["A", "B"]
    assert client.get("/api/games/999/dashboard").status_code == 404


def test_roster_is_cleaned_and_replaced(session):
    game = game_service.create_game(session, GameCreate(opponent="X", game_date=D))
    saved = game_service.set_roster(
        session,
        game,
        [
            PlayerIn(jersey="#30", name="  Stephen   Curry ", is_starter=True),
            PlayerIn(jersey="30", name="stephen curry"),  # duplicate
            PlayerIn(jersey="", name=""),  # empty
            PlayerIn(jersey="23", name="Draymond Green"),
        ],
    )
    assert [(p.jersey, p.name, p.is_starter) for p in saved] == [
        ("30", "Stephen Curry", True),
        ("23", "Draymond Green", False),
    ]
    assert len(game_service.set_roster(session, game, [PlayerIn(name="Solo")])) == 1


def test_csv_roster_with_and_without_header():
    with_header = b"Name,No,Pos,Starter\nJalen Smith,3,G,yes\nChris Lee,22,F,\n"
    res = game_service.parse_roster_file(with_header, "text/csv", "r.csv", FakeAI())
    assert [(p.jersey, p.name, p.position, p.is_starter) for p in res.players] == [
        ("3", "Jalen Smith", "G", True),
        ("22", "Chris Lee", "F", False),
    ]
    no_header = b"12,Ava Brown,C,x\n"
    res = game_service.parse_roster_file(no_header, "text/csv", "r.csv", FakeAI())
    assert res.players[0].name == "Ava Brown" and res.players[0].is_starter


def test_roster_photo_goes_to_ai_and_bad_type_is_rejected():
    ai = FakeAI()
    res = game_service.parse_roster_file(b"img", "image/png", "r.png", ai)
    assert ai.calls == ["roster"] and res.players
    with pytest.raises(BadRequest):
        game_service.parse_roster_file(b"x", "application/zip", "r.zip", ai)


def test_nba_roster_suggestion(client, monkeypatch):
    monkeypatch.setattr(nba, "fetch_stats", lambda team_id: {})
    monkeypatch.setattr(
        nba,
        "fetch_roster",
        lambda team_id: [
            {
                "jersey": "45",
                "name": "Donovan Mitchell",
                "position": "G",
                "nba_player_id": 1,
                "is_starter": True,
            }
        ],
    )
    game = client.post(
        "/api/games", json={"level": "nba", "nba_team_id": 1610612739, "game_date": "2027-01-15"}
    ).json()
    res = client.get(f"/api/games/{game['id']}/roster/nba").json()
    assert res["source"] == "nba" and res["players"][0]["is_starter"] is True
    assert "latest game" in res["message"]


def test_nba_roster_failure_suggests_manual(client, monkeypatch):
    def boom(team_id):
        raise nba.NBAError("timeout")

    monkeypatch.setattr(nba, "fetch_stats", lambda team_id: {})
    monkeypatch.setattr(nba, "fetch_roster", boom)
    game = client.post(
        "/api/games", json={"level": "nba", "nba_team_id": 1610612739, "game_date": "2027-01-15"}
    ).json()
    res = client.get(f"/api/games/{game['id']}/roster/nba")
    assert res.status_code == 400 and "by hand" in res.json()["detail"]


def test_team_search_is_offline(client):
    teams = client.get("/api/nba/teams", params={"q": "warr"}).json()
    assert [t["full_name"] for t in teams] == ["Golden State Warriors"]


def test_roster_allows_at_most_five_starters(client):
    game = client.post(
        "/api/games", json={"opponent": "X", "level": "aau", "game_date": "2027-01-15"}
    ).json()
    six = [{"jersey": str(i), "name": f"P{i}", "is_starter": True} for i in range(6)]
    res = client.put(f"/api/games/{game['id']}/roster", json=six)
    assert res.status_code == 400 and "at most 5" in res.json()["detail"]
    five = six[:5] + [{"jersey": "9", "name": "Bench"}]
    assert client.put(f"/api/games/{game['id']}/roster", json=five).status_code == 200


def test_game_date_is_required(client):
    res = client.post("/api/games", json={"opponent": "No Date", "level": "aau"})
    assert res.status_code == 400 and "date" in res.json()["detail"]
    game = client.post(
        "/api/games", json={"opponent": "A", "level": "aau", "game_date": "2027-01-15"}
    ).json()
    moved = client.put(
        f"/api/games/{game['id']}",
        json={"opponent": "A", "level": "aau", "game_date": "2027-02-01"},
    )
    assert moved.json()["game_date"] == "2027-02-01"
    cleared = client.put(f"/api/games/{game['id']}", json={"opponent": "A", "level": "aau"})
    assert cleared.status_code == 400
