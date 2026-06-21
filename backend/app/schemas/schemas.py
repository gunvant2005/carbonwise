from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from enum import Enum


# Enums
class ActivityTypeEnum(str, Enum):
    TRANSPORT = "transport"
    FOOD = "food"
    ENERGY = "energy"


# Auth Schemas
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[datetime] = None
    type: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


# User Schemas
class UserResponse(BaseModel):
    id: UUID
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)


# Activity Schemas
class ActivityCreate(BaseModel):
    type: ActivityTypeEnum
    subtype: str = Field(..., min_length=1, max_length=50)
    value: float = Field(..., gt=0)
    unit: str = Field(..., min_length=1, max_length=20)


class ActivityResponse(BaseModel):
    id: UUID
    user_id: UUID
    type: ActivityTypeEnum
    subtype: str
    value: float
    unit: str
    carbon_emission: float
    created_at: datetime

    class Config:
        from_attributes = True


class ActivityListResponse(BaseModel):
    items: List[ActivityResponse]
    total: int
    page: int
    size: int


# Emission Schemas
class EmissionSummaryResponse(BaseModel):
    total_emission: float
    weekly_emission: float
    monthly_emission: float
    transport_emission: float
    food_emission: float
    energy_emission: float

    class Config:
        from_attributes = True


class EmissionTrend(BaseModel):
    date: str
    emission: float


class EmissionBreakdown(BaseModel):
    transport: float
    food: float
    energy: float


# Recommendation Schemas
class RecommendationResponse(BaseModel):
    id: str
    title: str
    description: str
    potential_savings: float
    category: str
    action_items: List[str]


# Gamification Schemas
class BadgeInfo(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    earned: bool


class UserStatsResponse(BaseModel):
    points: int
    streak_days: int
    longest_streak: int
    badges: List[BadgeInfo]

    class Config:
        from_attributes = True


# API Response
class MessageResponse(BaseModel):
    message: str
