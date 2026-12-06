"""Chat with the AI assistant coach (feature 7). Proposed changes apply only when confirmed."""

import logging

from pydantic import ValidationError
from sqlmodel import Session, select

from app.ai.base import AIClient, AIError, ChatInput, ChatTurn
from app.ai.schemas import ChatDraft, GamePlan
from app.errors import BadRequest, Conflict, NotFound
from app.models import ChatMessage, Game, TeamProfileUpdate
from app.services import profile as profile_service
from app.services import report as report_service
from app.services.context import game_context

log = logging.getLogger(__name__)
HISTORY_TURNS = 12


def list_messages(session: Session, game_id: int) -> list[ChatMessage]:
    stmt = select(ChatMessage).where(ChatMessage.game_id == game_id).order_by(ChatMessage.id)
    return list(session.exec(stmt))


def send(session: Session, game: Game, message: str, ai: AIClient) -> list[ChatMessage]:
    """Ask the assistant coach. Returns the new user and assistant messages."""
    report = report_service.get_report(session, game.id)
    if not report.data:
        raise BadRequest("The chat opens once the dashboard has been built.")
    history = [ChatTurn(m.role, m.content) for m in list_messages(session, game.id)]
    plan = GamePlan.model_validate(report.data["game_plan"])
    profile = profile_service.get_profile(session)
    try:
        draft = ai.chat(
            ChatInput(
                context=game_context(session, game, with_report=True),
                message=message.strip(),
                history=history[-HISTORY_TURNS:],
                game_plan=plan,
                profile=profile.model_dump(mode="json") if profile.is_set else None,
            )
        )
    except AIError as exc:
        raise BadRequest(str(exc)) from exc
    user = ChatMessage(game_id=game.id, role="user", content=message.strip())
    reply = ChatMessage(game_id=game.id, role="assistant", content=draft.reply.strip())
    reply.proposal = _proposal(draft)
    reply.proposal_status = "pending" if reply.proposal else None
    session.add(user)
    session.add(reply)
    session.commit()
    session.refresh(user)
    session.refresh(reply)
    return [user, reply]


def resolve(session: Session, game: Game, message_id: int, apply: bool) -> ChatMessage:
    msg = session.get(ChatMessage, message_id)
    if msg is None or msg.game_id != game.id or not msg.proposal:
        raise NotFound("No such proposal")
    if msg.proposal_status != "pending":
        raise Conflict("This proposal was already handled.")
    if apply:
        _apply(session, game, msg.proposal)
    msg.proposal_status = "applied" if apply else "dismissed"
    session.add(msg)
    session.commit()
    session.refresh(msg)
    return msg


def _proposal(draft: ChatDraft) -> dict | None:
    kind = draft.proposal_type.strip().lower()
    try:
        if kind == "game_plan" and draft.game_plan is not None:
            return {
                "type": "game_plan",
                "summary": draft.proposal_summary,
                "game_plan": draft.game_plan.model_dump(),
            }
        if kind == "team_profile" and draft.team_profile is not None:
            update = TeamProfileUpdate.model_validate(draft.team_profile.model_dump())
            return {
                "type": "team_profile",
                "summary": draft.proposal_summary,
                "team_profile": update.model_dump(mode="json"),
            }
    except ValidationError:
        log.warning("Dropped an invalid %s proposal from the AI", kind)
    return None


def _apply(session: Session, game: Game, proposal: dict) -> None:
    if proposal["type"] == "game_plan":
        report_service.update_game_plan(
            session, game.id, GamePlan.model_validate(proposal["game_plan"])
        )
    elif proposal["type"] == "team_profile":
        profile_service.save_profile(
            session, TeamProfileUpdate.model_validate(proposal["team_profile"])
        )
