"""Live Simulation reps built from the scouting report."""

from app.services import simulation
from tests.factories import add_done_clip, make_game


def test_not_ready_without_a_report(client, session):
    game = make_game(session)
    body = client.get(f"/api/games/{game.id}/simulation").json()
    assert body["ready"] is False and "report" in body["reason"]
    assert body["starters"] == ["30", "23", "5", "8", "15"]


def test_reps_ask_tendency_then_counter(client, session, fake_ai):
    game = make_game(session)
    add_done_clip(session, game)
    assert client.post(f"/api/games/{game.id}/report").status_code == 202
    body = client.get(f"/api/games/{game.id}/simulation").json()
    assert body["ready"] is True and body["scenarios"]
    cards = {
        c["key"]: c
        for c in client.get(f"/api/games/{game.id}/dashboard").json()["report"]["data"]["cards"]
    }
    for rep in body["scenarios"]:
        card = cards[rep["card_key"]]
        right = next(o["text"] for o in rep["options"] if o["id"] == rep["answer"])
        counter = next(
            o["text"] for o in rep["counter_options"] if o["id"] == rep["counter_answer"]
        )
        assert right == (card["tendency"] or card["action"])
        assert counter == card["counter"]
        assert len({o["text"] for o in rep["options"]}) == len(rep["options"]) >= 2
        assert rep["you_guard"] == rep["handler"]


def test_reps_are_stable_between_calls(client, session, fake_ai):
    game = make_game(session)
    add_done_clip(session, game)
    client.post(f"/api/games/{game.id}/report")
    first = client.get(f"/api/games/{game.id}/simulation").json()
    assert client.get(f"/api/games/{game.id}/simulation").json() == first


def test_play_and_outcome_from_card_text():
    text = "ball screen at the top; rejects and drives left"
    play = simulation.play_type(text)
    assert play == "pick_and_roll"
    assert simulation.outcome_of(text, play) == "drive_left"
    assert simulation.play_type("posts up on the left block") == "post_up"
    assert simulation.outcome_of("posts up and backs down", "post_up") == "post_score"
    assert simulation.play_type("attacks one-on-one from the wing") == "isolation"
