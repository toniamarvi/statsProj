from app.nba import parse

TEAM = 1610612744


def test_starters_come_from_box_score_positions():
    box = {
        "PlayerStats": [
            {"teamId": TEAM, "personId": 1, "position": "G"},
            {"teamId": TEAM, "personId": 2, "position": ""},
            {"teamId": 99, "personId": 3, "position": "F"},
        ]
    }
    assert parse.starter_ids(box, TEAM) == {1}


def test_roster_and_latest_game():
    roster = {
        "CommonTeamRoster": [
            {"NUM": "30", "PLAYER": "Stephen Curry", "POSITION": "G", "PLAYER_ID": 201939}
        ]
    }
    assert parse.roster_rows(roster)[0] == {
        "jersey": "30",
        "name": "Stephen Curry",
        "position": "G",
        "nba_player_id": 201939,
    }
    assert (
        parse.latest_game_id({"TeamGameLog": [{"Game_ID": "0022600100"}, {"Game_ID": "x"}]})
        == "0022600100"
    )
    assert parse.latest_game_id({"TeamGameLog": []}) is None


def test_play_types_and_context_text():
    team = {
        "SynergyPlayType": [
            {
                "TEAM_ID": TEAM,
                "PLAY_TYPE": "Spotup",
                "POSS_PCT": 0.251,
                "PPP": 1.123,
                "PERCENTILE": 0.9,
            }
        ]
    }
    row = parse.team_play_type(team, TEAM)
    assert row == {"play_type": "Spot-up", "freq": 25.1, "ppp": 1.12, "percentile": 90.0}
    players = {
        "SynergyPlayType": [
            {
                "TEAM_ID": TEAM,
                "PLAYER_NAME": "A",
                "PLAY_TYPE": "Spotup",
                "POSS_PCT": 0.4,
                "PPP": 1.2,
                "POSS": 50,
            },
            {
                "TEAM_ID": TEAM,
                "PLAYER_NAME": "B",
                "PLAY_TYPE": "Spotup",
                "POSS_PCT": 0.2,
                "PPP": 1.0,
                "POSS": 90,
            },
            {"TEAM_ID": 5, "PLAYER_NAME": "C", "PLAY_TYPE": "Spotup", "POSS": 200},
        ]
    }
    assert [p["name"] for p in parse.player_play_types(players, TEAM)] == ["B", "A"]
    stats = {
        "season": "2026-27",
        "play_types": [row],
        "players": parse.player_season_stats(
            {
                "LeagueDashPlayerStats": [
                    {"PLAYER_NAME": "A", "MIN": 30, "PTS": 20, "FGA": 10, "FG3A": 5, "FG3_PCT": 0.4}
                ]
            }
        ),
        "lineups": parse.top_lineups(
            {"Lineups": [{"GROUP_NAME": "A - B", "MIN": 100, "PLUS_MINUS": 12.0, "GP": 10}]}
        ),
    }
    text = parse.stats_as_context(stats)
    assert (
        "Spot-up: 25.1%" in text and "3PA rate 50.0%" in text and "A, B: 100.0 min, +12.0" in text
    )
