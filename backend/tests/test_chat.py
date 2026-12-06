from app.ai.schemas import ChatDraft, GamePlan, ProfileDraft
from tests.factories import add_done_clip, make_game


def _ready_game(client, session):
    game = make_game(session)
    add_done_clip(session, game)
    client.post(f"/api/games/{game.id}/report")
    return game


def test_chat_needs_a_dashboard(client, session):
    game = make_game(session)
    res = client.post(f"/api/games/{game.id}/chat", json={"message": "hi"})
    assert res.status_code == 400


def test_plain_answer_is_saved_in_history(client, session):
    game = _ready_game(client, session)
    msgs = client.post(f"/api/games/{game.id}/chat", json={"message": "Late clock?"}).json()
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[1]["proposal"] is None
    assert len(client.get(f"/api/games/{game.id}/chat").json()) == 2


def test_game_plan_proposal_applies_only_on_confirm(client, session, fake_ai):
    game = _ready_game(client, session)
    new_plan = GamePlan(defensive_keys=["Zone them"], offensive_keys=["Run"], matchups=[])
    fake_ai.chat_reply = ChatDraft(
        reply="Try this",
        proposal_type="game_plan",
        proposal_summary="Zone",
        game_plan=new_plan,
        team_profile=None,
    )
    msg = client.post(f"/api/games/{game.id}/chat", json={"message": "change it"}).json()[1]
    assert msg["proposal_status"] == "pending"

    def plan():
        return client.get(f"/api/games/{game.id}/dashboard").json()["report"]["data"]["game_plan"]

    assert plan()["defensive_keys"] != ["Zone them"]  # not applied yet
    res = client.post(f"/api/games/{game.id}/chat/{msg['id']}/apply")
    assert res.json()["proposal_status"] == "applied"
    assert plan()["defensive_keys"] == ["Zone them"]
    assert client.post(f"/api/games/{game.id}/chat/{msg['id']}/apply").status_code == 409


def test_team_profile_proposal_and_dismiss(client, session, fake_ai):
    game = _ready_game(client, session)
    profile = ProfileDraft(
        team_name="Eagles",
        pace="fast",
        offensive_style="",
        defensive_scheme="zone_2_3",
        strengths=[],
        weaknesses=[],
        notes="",
    )
    fake_ai.chat_reply = ChatDraft(
        reply="ok",
        proposal_type="team_profile",
        proposal_summary="Zone",
        game_plan=None,
        team_profile=profile,
    )
    first = client.post(f"/api/games/{game.id}/chat", json={"message": "zone"}).json()[1]
    second = client.post(f"/api/games/{game.id}/chat", json={"message": "zone"}).json()[1]
    client.post(f"/api/games/{game.id}/chat/{first['id']}/dismiss")
    assert client.get("/api/profile").json()["is_set"] is False
    client.post(f"/api/games/{game.id}/chat/{second['id']}/apply")
    assert client.get("/api/profile").json()["defensive_scheme"] == "zone_2_3"


def test_invalid_profile_proposal_is_dropped(client, session, fake_ai):
    game = _ready_game(client, session)
    profile = ProfileDraft(
        team_name="",
        pace="warp speed",
        offensive_style="",
        defensive_scheme="triangle",
        strengths=[],
        weaknesses=[],
        notes="",
    )
    fake_ai.chat_reply = ChatDraft(
        reply="ok",
        proposal_type="team_profile",
        proposal_summary="x",
        game_plan=None,
        team_profile=profile,
    )
    msg = client.post(f"/api/games/{game.id}/chat", json={"message": "x"}).json()[1]
    assert msg["proposal"] is None and msg["content"] == "ok"
