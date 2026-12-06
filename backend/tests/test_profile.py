from app.models import TeamProfileUpdate
from app.services import profile as profile_service


def test_profile_is_unset_by_default(session):
    profile = profile_service.get_profile(session)
    assert profile.is_set is False
    assert "has not described" in profile_service.profile_as_context(profile)


def test_save_cleans_lists_and_is_a_single_row(session):
    profile_service.save_profile(
        session,
        TeamProfileUpdate(team_name="  Eagles ", strengths=["Perimeter D", " perimeter d", ""]),
    )
    saved = profile_service.save_profile(
        session, TeamProfileUpdate(team_name="Eagles", defensive_scheme="zone_2_3")
    )
    assert saved.is_set is True
    assert saved.team_name == "Eagles"
    assert saved.strengths == []  # second save replaces the whole profile
    assert saved.defensive_scheme == "zone_2_3"


def test_context_mentions_scheme_strengths_and_weaknesses(session):
    saved = profile_service.save_profile(
        session,
        TeamProfileUpdate(
            team_name="Eagles",
            pace="fast",
            defensive_scheme="pack_line",
            strengths=["Perimeter defense", "Points off turnovers"],
            weaknesses=["Rim protection"],
        ),
    )
    context = profile_service.profile_as_context(saved)
    assert "pack-line" in context
    assert "Perimeter defense; Points off turnovers" in context
    assert "Rim protection" in context


def test_http_round_trip(client):
    assert client.get("/api/profile").json()["is_set"] is False

    body = {"team_name": "Eagles", "pace": "slow", "strengths": ["Rebounding"]}
    put = client.put("/api/profile", json=body)
    assert put.status_code == 200

    got = client.get("/api/profile").json()
    assert got["is_set"] is True
    assert got["pace"] == "slow"
    assert got["strengths"] == ["Rebounding"]


def test_rejects_unknown_scheme(client):
    res = client.put("/api/profile", json={"defensive_scheme": "triangle"})
    assert res.status_code == 422
