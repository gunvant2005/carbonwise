from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.models import User
from app.schemas.schemas import UserResponse, UserUpdate
from app.api.deps import get_current_user
from app.core.limiter import limiter
from app.core.config import settings

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/profile", response_model=UserResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_profile(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """Get user profile."""
    return current_user


@router.put("/profile", response_model=UserResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def update_profile(
    request: Request,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update user profile."""
    if user_update.name:
        current_user.name = user_update.name

    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)

    return current_user
