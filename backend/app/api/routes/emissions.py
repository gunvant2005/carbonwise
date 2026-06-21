from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from uuid import UUID

from app.database import get_db
from app.models.models import User, Activity, EmissionSummary, ActivityType
from app.schemas.schemas import EmissionSummaryResponse, EmissionTrend, EmissionBreakdown
from app.api.deps import get_current_user
from app.core.limiter import limiter
from app.core.config import settings

router = APIRouter(prefix="/emissions", tags=["Emissions"])


@router.get("/summary", response_model=EmissionSummaryResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_emission_summary(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's emission summary."""
    summary = db.query(EmissionSummary).filter(
        EmissionSummary.user_id == current_user.id
    ).first()

    if not summary:
        # Create default summary
        summary = EmissionSummary(user_id=current_user.id)
        db.add(summary)
        db.commit()
        db.refresh(summary)

    return EmissionSummaryResponse(
        total_emission=float(summary.total_emission),
        weekly_emission=float(summary.weekly_emission),
        monthly_emission=float(summary.monthly_emission),
        transport_emission=float(summary.transport_emission),
        food_emission=float(summary.food_emission),
        energy_emission=float(summary.energy_emission)
    )


@router.get("/trends", response_model=list[EmissionTrend])
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_emission_trends(
    request: Request,
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get emission trends over time."""
    start_date = datetime.utcnow() - timedelta(days=days)

    # Get daily emissions
    activities = db.query(
        func.date(Activity.created_at).label("date"),
        func.sum(Activity.carbon_emission).label("total")
    ).filter(
        Activity.user_id == current_user.id,
        Activity.created_at >= start_date
    ).group_by(
        func.date(Activity.created_at)
    ).order_by(
        "date"
    ).all()

    # Fill in missing dates with 0
    trends = []
    for i in range(days):
        date = (datetime.utcnow() - timedelta(days=days - i - 1)).strftime("%Y-%m-%d")
        emission = 0
        for activity in activities:
            if activity.date and activity.date.strftime("%Y-%m-%d") == date:
                emission = float(activity.total or 0)
                break
        trends.append(EmissionTrend(date=date, emission=emission))

    return trends


@router.get("/breakdown", response_model=EmissionBreakdown)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_emission_breakdown(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get emission breakdown by category."""
    summary = db.query(EmissionSummary).filter(
        EmissionSummary.user_id == current_user.id
    ).first()

    if not summary:
        return EmissionBreakdown(transport=0, food=0, energy=0)

    return EmissionBreakdown(
        transport=float(summary.transport_emission),
        food=float(summary.food_emission),
        energy=float(summary.energy_emission)
    )
