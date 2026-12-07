"""Shot zones shared by clip analysis, NBA shot charts and the dashboard."""

ZONES = (
    "rim",
    "paint",
    "mid_left",
    "mid_center",
    "mid_right",
    "corner3_left",
    "wing3_left",
    "top3",
    "wing3_right",
    "corner3_right",
)

_ALIASES = {
    "restricted_area": "rim",
    "at_rim": "rim",
    "layup": "rim",
    "dunk": "rim",
    "lane": "paint",
    "short_corner": "paint",
    "floater": "paint",
    "elbow_left": "mid_left",
    "elbow_right": "mid_right",
    "free_throw_line": "mid_center",
    "mid": "mid_center",
    "left_corner_3": "corner3_left",
    "right_corner_3": "corner3_right",
    "corner3": "corner3_left",
    "left_wing_3": "wing3_left",
    "right_wing_3": "wing3_right",
    "top_of_key_3": "top3",
    "top_3": "top3",
}

# NBA SHOT_ZONE_AREA -> left / center / right
_SIDES = {
    "Left Side(L)": "left",
    "Left Side Center(LC)": "left",
    "Center(C)": "center",
    "Right Side Center(RC)": "right",
    "Right Side(R)": "right",
}


def clean_zone(value: str) -> str | None:
    """Normalize a zone name from the AI; None when it isn't a zone we chart."""
    key = value.strip().lower().replace("-", "_").replace(" ", "_")
    key = _ALIASES.get(key, key)
    return key if key in ZONES else None


def nba_zone(basic: str, area: str) -> str | None:
    """Map NBA.com SHOT_ZONE_BASIC / SHOT_ZONE_AREA to our zones."""
    side = _SIDES.get(area, "center")
    if basic == "Restricted Area":
        return "rim"
    if basic == "In The Paint (Non-RA)":
        return "paint"
    if basic == "Mid-Range":
        return f"mid_{side}"
    if basic == "Left Corner 3":
        return "corner3_left"
    if basic == "Right Corner 3":
        return "corner3_right"
    if basic == "Above the Break 3":
        return "top3" if side == "center" else f"wing3_{side}"
    return None


Tally = dict[str, list[int]]  # zone -> [made, attempts]


def add_shot(tally: Tally, zone: str, made: bool) -> Tally:
    made_n, att = tally.get(zone, [0, 0])
    return {**tally, zone: [made_n + int(made), att + 1]}


def merge(a: Tally, b: Tally) -> Tally:
    out = dict(a)
    for zone, (made, att) in b.items():
        m0, a0 = out.get(zone, [0, 0])
        out[zone] = [m0 + made, a0 + att]
    return out
