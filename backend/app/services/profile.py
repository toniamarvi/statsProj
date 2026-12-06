"""My Team profile: one row for the whole app, used as AI context."""

from datetime import UTC, datetime

from sqlmodel import Session

from app.models import TeamProfile, TeamProfileRead, TeamProfileUpdate

PROFILE_ID = 1

SCHEME_LABELS = {
    "man_drop": "man-to-man, drop coverage on ball screens",
    "man_switch": "man-to-man, switching screens",
    "man_hedge": "man-to-man, hedging ball screens",
    "pack_line": "pack-line man-to-man",
    "zone_2_3": "2-3 zone",
    "zone_1_3_1": "1-3-1 zone",
    "full_court_press": "full-court press",
    "mixed": "mixed defenses",
}


def get_profile(session: Session) -> TeamProfileRead:
    row = session.get(TeamProfile, PROFILE_ID)
    if row is None:
        return TeamProfileRead()
    return TeamProfileRead(**row.model_dump(exclude={"id"}), is_set=True)


def save_profile(session: Session, update: TeamProfileUpdate) -> TeamProfileRead:
    data = _clean(update)
    row = session.get(TeamProfile, PROFILE_ID)
    if row is None:
        row = TeamProfile(id=PROFILE_ID, **data)
    else:
        for key, value in data.items():
            setattr(row, key, value)
        row.updated_at = datetime.now(UTC)
    session.add(row)
    session.commit()
    session.refresh(row)
    return get_profile(session)


def profile_as_context(profile: TeamProfileRead) -> str:
    """Plain-text summary the AI receives with every analysis, game plan and chat."""
    if not profile.is_set:
        return "The coach has not described their own team yet."
    lines = [
        f"Coach's team: {profile.team_name or 'unnamed'}",
        f"Pace: {profile.pace.value}",
        f"Defense: {SCHEME_LABELS.get(profile.defensive_scheme.value, profile.defensive_scheme)}",
    ]
    if profile.offensive_style:
        lines.append(f"Offense: {profile.offensive_style}")
    if profile.strengths:
        lines.append("Strengths: " + "; ".join(profile.strengths))
    if profile.weaknesses:
        lines.append("Weaknesses: " + "; ".join(profile.weaknesses))
    if profile.notes:
        lines.append(f"Notes: {profile.notes}")
    return "\n".join(lines)


def _clean(update: TeamProfileUpdate) -> dict:
    data = update.model_dump()
    data["team_name"] = data["team_name"].strip()
    data["strengths"] = _clean_list(data["strengths"])
    data["weaknesses"] = _clean_list(data["weaknesses"])
    return data


def _clean_list(items: list[str]) -> list[str]:
    seen: list[str] = []
    for item in (i.strip() for i in items):
        if item and item.lower() not in (s.lower() for s in seen):
            seen.append(item[:200])
    return seen[:10]
