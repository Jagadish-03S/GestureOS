"""SQLAlchemy ORM models for GestureOS."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base ORM class."""


class GestureConfig(Base):
    """Stored configuration for each gesture."""

    __tablename__ = "gesture_configs"

    id = Column(String(64), primary_key=True)
    name = Column(String(128), nullable=False)
    description = Column(Text, default="")
    assigned_action = Column(String(128), nullable=False)
    enabled = Column(Boolean, default=True, nullable=False)
    sensitivity = Column(Float, default=1.0, nullable=False)
    cooldown_ms = Column(Integer, default=400, nullable=False)
    icon = Column(String(64), default="gesture")


class CalibrationProfile(Base):
    """Saved calibration profiles for hand movement and thresholds."""

    __tablename__ = "calibration_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), unique=True, nullable=False)
    roi_left = Column(Float, default=0.15, nullable=False)
    roi_top = Column(Float, default=0.15, nullable=False)
    roi_right = Column(Float, default=0.85, nullable=False)
    roi_bottom = Column(Float, default=0.85, nullable=False)
    pinch_threshold = Column(Float, default=0.045, nullable=False)
    cursor_sensitivity = Column(Float, default=1.5, nullable=False)
    cursor_smoothing = Column(Float, default=0.45, nullable=False)
    is_active = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ActivityLog(Base):
    """History of detected gestures and executed actions."""

    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    gesture_name = Column(String(128), nullable=False)
    action_executed = Column(String(128), nullable=False)
    confidence = Column(Float, default=0.0, nullable=False)
    mode = Column(String(64), default="Mouse Mode", nullable=False)
    status = Column(String(32), default="OK", nullable=False)
    error_message = Column(Text, default="")


class Preference(Base):
    """Key-value store for user preferences."""

    __tablename__ = "preferences"

    key = Column(String(128), primary_key=True)
    value = Column(Text, nullable=False)
