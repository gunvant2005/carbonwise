from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.models import User, EmissionSummary
from app.schemas.schemas import RecommendationResponse
from app.api.deps import get_current_user
from app.services.carbon_calculator import get_recommendation
from app.core.limiter import limiter
from app.core.config import settings

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

AVAILABLE_BADGES = [
    {
        "id": "first_step",
        "name": "First Step",
        "description": "Log your first activity",
        "icon": "🌱"
    },
    {
        "id": "week_warrior",
        "name": "Week Warrior",
        "description": "Maintain a 7-day streak",
        "icon": "🔥"
    },
    {
        "id": "month_master",
        "name": "Month Master",
        "description": "Maintain a 30-day streak",
        "icon": "👑"
    },
    {
        "id": "green_traveler",
        "name": "Green Traveler",
        "description": "Travel 100km by public transport",
        "icon": "🚌"
    },
    {
        "id": "plant_powered",
        "name": "Plant Powered",
        "description": "7 days vegetarian",
        "icon": "🥗"
    },
    {
        "id": "energy_saver",
        "name": "Energy Saver",
        "description": "Reduce energy by 20% in a week",
        "icon": "💡"
    }
]


@router.get("", response_model=List[RecommendationResponse])
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_recommendations(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get personalized recommendations based on emission patterns."""
    summary = db.query(EmissionSummary).filter(
        EmissionSummary.user_id == current_user.id
    ).first()

    if not summary:
        return _build_recommendations("transport", 0, 0)

    total = float(summary.total_emission)
    if total == 0:
        # Return all recommendations for new users
        return _build_recommendations("transport", 0, 0) + \
               _build_recommendations("food", 0, 0) + \
               _build_recommendations("energy", 0, 0)

    # Determine which category has the highest emissions
    transport_pct = float(summary.transport_emission) / total if total > 0 else 0
    food_pct = float(summary.food_emission) / total if total > 0 else 0
    energy_pct = float(summary.energy_emission) / total if total > 0 else 0

    recommendations = []

    if transport_pct >= food_pct and transport_pct >= energy_pct:
        recommendations.extend(_build_recommendations("transport", float(summary.transport_emission), total))
        if food_pct > 0:
            recommendations.extend(_build_recommendations("food", float(summary.food_emission), total))
        if energy_pct > 0:
            recommendations.extend(_build_recommendations("energy", float(summary.energy_emission), total))
    elif food_pct >= transport_pct and food_pct >= energy_pct:
        recommendations.extend(_build_recommendations("food", float(summary.food_emission), total))
        if transport_pct > 0:
            recommendations.extend(_build_recommendations("transport", float(summary.transport_emission), total))
        if energy_pct > 0:
            recommendations.extend(_build_recommendations("energy", float(summary.energy_emission), total))
    else:
        recommendations.extend(_build_recommendations("energy", float(summary.energy_emission), total))
        if transport_pct > 0:
            recommendations.extend(_build_recommendations("transport", float(summary.transport_emission), total))
        if food_pct > 0:
            recommendations.extend(_build_recommendations("food", float(summary.food_emission), total))

    return recommendations[:5]  # Return top 5 recommendations


def _build_recommendations(category: str, current_value: float, total: float) -> List[RecommendationResponse]:
    """Build recommendation objects for a category."""
    recs = get_recommendation(category, current_value, total)
    return [RecommendationResponse(**rec) for rec in recs]


@router.get("/badges", response_model=List[dict])
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
def get_badges(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all available badges with earned status."""
    from app.models.models import UserStats

    stats = db.query(UserStats).filter(UserStats.user_id == current_user.id).first()
    earned_badges = stats.badges if stats and stats.badges else []

    result = []
    for badge in AVAILABLE_BADGES:
        result.append({
            **badge,
            "earned": badge["id"] in earned_badges
        })

    return result
