from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.ai import AIClient, get_ai
from app.db import get_session
from app.schemas import ChatMessageRead, ChatSend
from app.services import chat as chat_service
from app.services import games as game_service

router = APIRouter(prefix="/api/games/{game_id}/chat", tags=["Chat"])


@router.get("", response_model=list[ChatMessageRead])
def history(game_id: int, session: Session = Depends(get_session)):
    return chat_service.list_messages(session, game_service.get_game(session, game_id).id)


@router.post("", response_model=list[ChatMessageRead])
def send(
    game_id: int,
    body: ChatSend,
    session: Session = Depends(get_session),
    ai: AIClient = Depends(get_ai),
):
    game = game_service.get_game(session, game_id)
    return chat_service.send(session, game, body.message, ai)


@router.post("/{message_id}/apply", response_model=ChatMessageRead)
def apply(game_id: int, message_id: int, session: Session = Depends(get_session)):
    game = game_service.get_game(session, game_id)
    return chat_service.resolve(session, game, message_id, apply=True)


@router.post("/{message_id}/dismiss", response_model=ChatMessageRead)
def dismiss(game_id: int, message_id: int, session: Session = Depends(get_session)):
    game = game_service.get_game(session, game_id)
    return chat_service.resolve(session, game, message_id, apply=False)
