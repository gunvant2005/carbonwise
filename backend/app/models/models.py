import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Numeric, Integer, JSON
from sqlalchemy.orm import relationship, declarative_base
import enum

Base = declarative_base()


class ActivityType(str, enum.Enum):
    TRANSPORT = "transport"
    FOOD = "food"
    ENERGY = "energy"


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    activities = relationship("Activity", back_populates="user", cascade="all, delete-orphan")
    emission_summary = relationship("EmissionSummary", back_populates="user", uselist=False, cascade="all, delete-orphan")
    user_stats = relationship("UserStats", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(Enum(ActivityType), nullable=False)
    subtype = Column(String(50), nullable=False)
    value = Column(Numeric(10, 2), nullable=False)
    unit = Column(String(20), nullable=False)
    carbon_emission = Column(Numeric(10, 4), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="activities")


class EmissionSummary(Base):
    __tablename__ = "emission_summaries"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    total_emission = Column(Numeric(12, 4), default=0)
    weekly_emission = Column(Numeric(12, 4), default=0)
    monthly_emission = Column(Numeric(12, 4), default=0)
    transport_emission = Column(Numeric(12, 4), default=0)
    food_emission = Column(Numeric(12, 4), default=0)
    energy_emission = Column(Numeric(12, 4), default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="emission_summary")


class UserStats(Base):
    __tablename__ = "user_stats"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    points = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    last_check_in = Column(DateTime, nullable=True)
    badges = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="user_stats")
