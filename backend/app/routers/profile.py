from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.db import get_session
from app.models import TeamProfileRead, TeamProfileUpdate
from app.services import profile as profile_service

router = APIRouter(prefix="/api/profile", tags=["My Team profile"])


@router.get("", response_model=TeamProfileRead)
def read_profile(session: Session = Depends(get_session)) -> TeamProfileRead:
    return profile_service.get_profile(session)


@router.put("", response_model=TeamProfileRead)
def update_profile(
    update: TeamProfileUpdate, session: Session = Depends(get_session)
) -> TeamProfileRead:
    return profile_service.save_profile(session, update)
