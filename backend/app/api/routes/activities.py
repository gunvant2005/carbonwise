from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc
from uuid import UUID
from datetime import datetime, timedelta
from decimal import Decimal

from app.database import get_db
from app.models.models import User, Activity, EmissionSummary, UserStats, ActivityType
from app.schemas.schemas import ActivityCreate, ActivityResponse, ActivityListResponse, MessageResponse
from app.api.deps import get_current_user
from app.services.carbon_calculator import calculate_carbon_emission
from app.core.limiter import limiter
from app.core.config import settings

router = APIRouter(prefix="/activities", tags=["Activities"])


def update_emission_summary(db: Session, user_id: UUID, activity: Activity):
    """Update emission summary after adding activity."""
    summary = db.query(EmissionSummary).filter(EmissionSummary.user_id == user_id).first()

    if not summary:
        summary = EmissionSummary(user_id=user_id)
        db.add(summary)

    # Update total emissions
    summary.total_emission += activity.carbon_emission

    # Update category-specific emissions
    if activity.type == ActivityType.TRANSPORT:
        summary.transport_emission += activity.carbon_emission
    elif activity.type == ActivityType.FOOD:
        summary.food_emission += activity.carbon_emission
    elif activity.type == ActivityType.ENERGY:
        summary.energy_emission += activity.carbon_emission

    # Update weekly and monthly
    summary.weekly_emission = summary.transport_emission + summary.food_emission + summary.energy_emission
    summary.monthly_emission = summary.weekly_emission

    summary.updated_at = datetime.utcnow()

    return summary


def add_gamification_points(db: Session, user_id: UUID, points: int):
    """Add points to user stats."""
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
    if stats:
        stats.points += points
    return stats


@router.post("", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def create_activity(
    request: Request,
    activity_data: ActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Log a new activity and calculate carbon emission."""
    # Calculate carbon emission
    emission, _ = calculate_carbon_emission(
        activity_type=activity_data.type.value,
        subtype=activity_data.subtype,
        value=activity_data.value,
        unit=activity_data.unit
    )

    # Create activity record
    activity = Activity(
        user_id=current_user.id,
        type=ActivityType(activity_data.type.value),
        subtype=activity_data.subtype,
        value=Decimal(str(activity_data.value)),
        unit=activity_data.unit,
        carbon_emission=emission
    )

    db.add(activity)

    # Update emission summary
    update_emission_summary(db, current_user.id, activity)

    # Add gamification points
    add_gamification_points(db, current_user.id, 10)

    db.commit()
    db.refresh(activity)

    return activity


@router.get("", response_model=ActivityListResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_activities(
    request: Request,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    activity_type: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get activity history with pagination."""
    query = db.query(Activity).filter(Activity.user_id == current_user.id)

    if activity_type:
        query = query.filter(Activity.type == ActivityType(activity_type))

    total = query.count()
    activities = query.order_by(desc(Activity.created_at)).offset((page - 1) * size).limit(size).all()

    return ActivityListResponse(
        items=activities,
        total=total,
        page=page,
        size=size
    )


@router.get("/{activity_id}", response_model=ActivityResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_activity(
    request: Request,
    activity_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a single activity by ID."""
    activity = db.query(Activity).filter(
        Activity.id == str(activity_id),
        Activity.user_id == current_user.id
    ).first()

    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )

    return activity


@router.delete("/{activity_id}", response_model=MessageResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def delete_activity(
    request: Request,
    activity_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an activity."""
    activity = db.query(Activity).filter(
        Activity.id == str(activity_id),
        Activity.user_id == current_user.id
    ).first()

    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )

    # Update emission summary before deletion
    summary = db.query(EmissionSummary).filter(EmissionSummary.user_id == current_user.id).first()
    if summary:
        summary.total_emission -= activity.carbon_emission
        if activity.type == ActivityType.TRANSPORT:
            summary.transport_emission -= activity.carbon_emission
        elif activity.type == ActivityType.FOOD:
            summary.food_emission -= activity.carbon_emission
        elif activity.type == ActivityType.ENERGY:
            summary.energy_emission -= activity.carbon_emission

    db.delete(activity)
    db.commit()

    return MessageResponse(message="Activity deleted successfully")
