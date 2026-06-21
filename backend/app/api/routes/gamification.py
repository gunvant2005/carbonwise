from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from app.database import get_db
from app.models.models import User, UserStats, Activity
from app.schemas.schemas import UserStatsResponse, BadgeInfo, MessageResponse
from app.api.deps import get_current_user
from app.api.routes.recommendations import AVAILABLE_BADGES
from app.core.limiter import limiter
from app.core.config import settings

router = APIRouter(prefix="/gamification", tags=["Gamification"])


@router.get("/stats", response_model=UserStatsResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_user_stats(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user gamification stats."""
    stats = db.query(UserStats).filter(UserStats.user_id == current_user.id).first()

    if not stats:
        stats = UserStats(user_id=current_user.id)
        db.add(stats)
        db.commit()
        db.refresh(stats)

    # Get earned badges
    earned_badges = stats.badges if stats.badges else []
    badges = []
    for badge in AVAILABLE_BADGES:
        badges.append(BadgeInfo(
            id=badge["id"],
            name=badge["name"],
            description=badge["description"],
            icon=badge["icon"],
            earned=badge["id"] in earned_badges
        ))

    return UserStatsResponse(
        points=stats.points,
        streak_days=stats.streak_days,
        longest_streak=stats.longest_streak,
        badges=badges
    )


@router.post("/check-in", response_model=MessageResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def daily_check_in(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Daily check-in to maintain streak and earn points."""
    stats = db.query(UserStats).filter(UserStats.user_id == current_user.id).first()

    if not stats:
        stats = UserStats(user_id=current_user.id)
        db.add(stats)
        db.commit()
        db.refresh(stats)

    today = datetime.utcnow().date()
    last_check = stats.last_check_in.date() if stats.last_check_in else None

    if last_check == today:
        raise HTTPException(
            status_code=400,
            detail="Already checked in today"
        )

    # Check if streak continues
    if last_check == today - timedelta(days=1):
        # Streak continues
        stats.streak_days += 1
        if stats.streak_days > stats.longest_streak:
            stats.longest_streak = stats.streak_days
    elif last_check is None or last_check < today - timedelta(days=1):
        # Streak broken, start new
        stats.streak_days = 1

    stats.last_check_in = datetime.utcnow()
    stats.points += 5  # 5 points for daily check-in

    # Check for badges
    _check_and_award_badges(db, stats)

    db.commit()

    return MessageResponse(message=f"Check-in successful! Streak: {stats.streak_days} days, Points: {stats.points}")


def _check_and_award_badges(db: Session, stats: UserStats):
    """Check and award badges based on achievements."""
    from app.models.models import Activity, ActivityType

    earned = stats.badges if stats.badges else []

    # First Step badge
    if "first_step" not in earned:
        activity_count = db.query(Activity).filter(Activity.user_id == stats.user_id).count()
        if activity_count >= 1:
            earned.append("first_step")

    # Week Warrior badge
    if "week_warrior" not in earned and stats.streak_days >= 7:
        earned.append("week_warrior")

    # Month Master badge
    if "month_master" not in earned and stats.streak_days >= 30:
        earned.append("month_master")

    stats.badges = earned
