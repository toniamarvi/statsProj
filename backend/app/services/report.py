"""The scouting report (features 4 to 6): built by the AI from clips, stats, roster and profile."""

import logging
import re

from sqlmodel import Session

from app import db
from app.ai.base import AIClient, AIError, ReportInput
from app.ai.schemas import CardDraft, GamePlan, ReportDraft
from app.errors import BadRequest, Conflict
from app.models import Game, JobStatus, Level, NbaStats, Player, Report, utcnow
from app.report_schema import Card, Evidence, PlayerReport, ReportData
from app.services.context import done_clips, game_context, player_label, roster, roster_lines

log = logging.getLogger(__name__)

KINDS = {"team", "starter", "bench", "action"}
MAX_EVIDENCE = 4


def get_report(session: Session, game_id: int) -> Report:
    return session.get(Report, game_id) or Report(game_id=game_id)


def stats_ready(session: Session, game: Game) -> bool:
    stats = session.get(NbaStats, game.id)
    return bool(stats and stats.status == JobStatus.ready and stats.data)


def clips_required(game: Game) -> bool:
    """Clips are optional only for NBA games, which have the stats layer."""
    return game.level != Level.nba


def can_build(session: Session, game: Game) -> bool:
    if done_clips(session, game.id):
        return True
    return not clips_required(game) and stats_ready(session, game)


def start_rebuild(session: Session, game: Game) -> None:
    """Validate and mark the report as building; the caller schedules rebuild_job."""
    if not can_build(session, game):
        if clips_required(game):
            raise BadRequest("Upload at least one clip first.")
        raise BadRequest("Upload a clip or wait for NBA stats to load first.")
    report = get_report(session, game.id)
    if report.status == JobStatus.running:
        raise Conflict("The report is already being built.")
    report.status, report.error = JobStatus.running, ""
    session.add(report)
    session.commit()


def rebuild_job(game_id: int, ai: AIClient) -> None:
    """Background job: (re)build the report. On failure the previous report is kept."""
    with db.new_session() as session:
        game = session.get(Game, game_id)
        if game is None:
            return
        report = get_report(session, game_id)
        report.status, report.error = JobStatus.running, ""
        session.add(report)
        session.commit()
        try:
            data = _build(session, game, ai)
            report.data = data.model_dump()
            report.status = JobStatus.ready
            report.updated_at = utcnow()
            game.card_order = merge_order(game.card_order, [c.key for c in data.cards])
            session.add(game)
        except AIError as exc:
            report.status, report.error = JobStatus.failed, str(exc)
        except Exception:
            log.exception("Report build crashed for game %s", game_id)
            report.status, report.error = JobStatus.failed, "Something went wrong building it."
        session.add(report)
        session.commit()


def _build(session: Session, game: Game, ai: AIClient) -> ReportData:
    players = roster(session, game.id)
    clips = done_clips(session, game.id)
    evidence = {
        o["id"]: Evidence(
            clip_id=c.id,
            timestamp_sec=o.get("timestamp_sec", 0),
            frame_url=o.get("frame_url"),
            note=o.get("description", ""),
        )
        for c in clips
        for o in c.observations
    }
    has_stats = stats_ready(session, game)
    draft = ai.build_report(
        ReportInput(
            context=game_context(session, game),
            opponent=game.opponent,
            roster=roster_lines(players),
            observation_ids=list(evidence),
            has_stats=has_stats,
        )
    )
    return to_report_data(draft, players, evidence, len(clips), has_stats)


def to_report_data(
    draft: ReportDraft,
    players: list[Player],
    evidence: dict[str, Evidence],
    clip_count: int,
    has_stats: bool,
) -> ReportData:
    """Normalize the AI draft: stable card keys, roster-checked starters, resolved evidence."""
    keys: set[str] = set()
    team, starters, actions, bench = [], [], [], []
    for d in draft.cards:
        player = _match(players, d.player_jersey, d.player_name)
        kind = d.kind.strip().lower() if d.kind.strip().lower() in KINDS else "action"
        if kind in ("starter", "bench"):
            kind = "starter" if player is not None and player.is_starter else "bench"
        if kind == "team" and team:
            kind = "action"
        card = _card(d, kind, player, evidence, keys)
        {"team": team, "starter": starters, "action": actions, "bench": bench}[kind].append(card)
    order = {p.id: i for i, p in enumerate(players)}
    starters.sort(key=lambda c: order.get(_player_id(players, c), 99))

    starter_reports, bench_reports = [], []
    for r in draft.player_reports:
        player = _match(players, r.player_jersey, r.player_name)
        is_starter = player.is_starter if player is not None else r.is_starter
        report = PlayerReport(
            player=player_label(r.player_jersey, r.player_name)
            if player is None
            else player_label(player.jersey, player.name),
            is_starter=is_starter,
            **r.model_dump(
                include={"role", "favorite_spots", "strong_hand", "shot_profile", "how_to_guard"}
            ),
        )
        (starter_reports if is_starter else bench_reports).append(report)

    return ReportData(
        summary=plain(draft.summary),
        cards=team + starters + actions,
        bench_cards=bench,
        starter_reports=starter_reports,
        bench_reports=bench_reports,
        team_tendencies=draft.team_tendencies,
        matchup_adjustments=draft.matchup_adjustments,
        game_plan=draft.game_plan,
        clip_count=clip_count,
        used_nba_stats=has_stats,
        needs_roster=not any(p.is_starter for p in players),
    )


def _card(d: CardDraft, kind: str, player: Player | None, evidence: dict, keys: set[str]) -> Card:
    label = (
        player_label(player.jersey, player.name)
        if player is not None
        else (
            player_label(d.player_jersey, d.player_name) if kind in ("starter", "bench") else None
        )
    )
    if kind == "team":
        base = "team"
    elif kind in ("starter", "bench"):
        base = "player:" + (player.jersey or _slug(player.name) if player else _slug(label or ""))
    else:
        base = "action:" + _slug(d.title or d.action)
    key, n = base, 2
    while key in keys:
        key, n = f"{base}-{n}", n + 1
    keys.add(key)
    seen, opps = d.seen, d.opportunities
    if seen is None or opps is None or seen < 0 or opps <= 0 or seen > opps:
        seen = opps = None
    confidence = d.confidence.strip().lower()
    return Card(
        key=key,
        kind=kind,
        title=d.title.strip() or (label or "Action"),
        player=label,
        action=d.action,
        tendency=d.tendency,
        counter=d.counter,
        seen=seen,
        opportunities=opps,
        confidence=confidence if confidence in ("high", "medium", "low") else "low",
        sources=d.sources,
        evidence=[evidence[i] for i in d.evidence_ids if i in evidence][:MAX_EVIDENCE],
        headline=plain(d.headline),
        key_tendencies=[t for t in (plain(x) for x in d.key_tendencies) if t][:3],
        simple=d.simple.strip(),
        simple_counter=d.simple_counter.strip(),
        decoys=[x.strip() for x in d.decoys if x.strip()][:2],
        counter_decoys=[x.strip() for x in d.counter_decoys if x.strip()][:2],
        counter_result=d.counter_result.strip(),
        counter_decoy_results=[x.strip() for x in d.counter_decoy_results][:2],
    )


def _match(players: list[Player], jersey: str, name: str) -> Player | None:
    jersey = "".join(ch for ch in jersey if ch.isdigit())
    if jersey:
        for p in players:
            if p.jersey == jersey:
                return p
    name = name.strip().lower()
    if name:
        for p in players:
            if p.name.lower() == name or (p.name and p.name.lower().split()[-1] == name):
                return p
    return None


def _player_id(players: list[Player], card: Card) -> int | None:
    for p in players:
        if card.player == player_label(p.jersey, p.name):
            return p.id
    return None


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "card"


# --- card order and game plan edits ----------------------------------------------------------


def merge_order(saved: list[str], current: list[str]) -> list[str]:
    """Keep the coach's order for cards that still exist; new cards go at the end."""
    kept = [k for k in saved if k in current]
    return kept + [k for k in current if k not in kept]


def ordered(data: ReportData, order: list[str]) -> ReportData:
    position = {k: i for i, k in enumerate(merge_order(order, [c.key for c in data.cards]))}
    cards = sorted(data.cards, key=lambda c: position[c.key])
    return data.model_copy(update={"cards": cards})


def set_card_order(session: Session, game: Game, keys: list[str]) -> list[str]:
    report = get_report(session, game.id)
    if not report.data:
        raise BadRequest("There are no cards to arrange yet.")
    current = [c["key"] for c in report.data.get("cards", [])]
    if set(keys) - set(current):
        raise BadRequest("Unknown card in the new order. Reload and try again.")
    game.card_order = merge_order(keys, current)
    session.add(game)
    session.commit()
    return game.card_order


def update_game_plan(session: Session, game_id: int, plan: GamePlan) -> None:
    report = get_report(session, game_id)
    if not report.data:
        raise BadRequest("There is no game plan yet.")
    report.data = {**report.data, "game_plan": plan.model_dump()}
    report.updated_at = utcnow()
    session.add(report)
    session.commit()


_STAT_ASIDE = re.compile(r"\s*\([^)]*\d[^)]*\)")


def plain(text: str) -> str:
    """Card-face text: drop stat asides like "(13.1 APG)" the model slips in despite the prompt."""
    return _STAT_ASIDE.sub("", text).strip()
