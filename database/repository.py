"""Repository layer for GestureOS database operations."""

from __future__ import annotations

from typing import Any

from config.settings import load_default_gestures
from database.database import DatabaseManager
from database.models import ActivityLog, CalibrationProfile, GestureConfig, Preference


class GestureRepository:
    """Provides CRUD operations for gestures, calibration, history, and preferences."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def seed_defaults(self) -> None:
        """Seed default gestures and default calibration profile if empty."""
        with self.db.get_session() as session:
            if session.query(GestureConfig).count() == 0:
                for g in load_default_gestures():
                    session.add(
                        GestureConfig(
                            id=g["id"],
                            name=g["name"],
                            description=g.get("description", ""),
                            assigned_action=g["default_action"],
                            enabled=g.get("enabled", True),
                            sensitivity=g.get("sensitivity", 1.0),
                            cooldown_ms=g.get("cooldown_ms", 400),
                            icon=g.get("icon", "gesture"),
                        )
                    )
            if session.query(CalibrationProfile).count() == 0:
                session.add(
                    CalibrationProfile(
                        name="Default Profile",
                        roi_left=0.15,
                        roi_top=0.15,
                        roi_right=0.85,
                        roi_bottom=0.85,
                        pinch_threshold=0.045,
                        cursor_sensitivity=1.5,
                        cursor_smoothing=0.45,
                        is_active=True,
                    )
                )
            session.commit()

    def reset_gestures_to_default(self) -> None:
        """Restore all gesture configs to factory defaults."""
        with self.db.get_session() as session:
            session.query(GestureConfig).delete()
            session.commit()
        self.seed_defaults()

    def get_all_gestures(self) -> list[GestureConfig]:
        with self.db.get_session() as session:
            return session.query(GestureConfig).order_by(GestureConfig.name).all()

    def update_gesture(
        self,
        gesture_id: str,
        *,
        assigned_action: str | None = None,
        enabled: bool | None = None,
        sensitivity: float | None = None,
        cooldown_ms: int | None = None,
    ) -> bool:
        with self.db.get_session() as session:
            g = session.get(GestureConfig, gesture_id)
            if not g:
                return False
            if assigned_action is not None:
                g.assigned_action = assigned_action
            if enabled is not None:
                g.enabled = enabled
            if sensitivity is not None:
                g.sensitivity = sensitivity
            if cooldown_ms is not None:
                g.cooldown_ms = cooldown_ms
            session.commit()
            return True

    def log_activity(
        self,
        gesture_name: str,
        action_executed: str,
        confidence: float = 0.0,
        mode: str = "Mouse Mode",
        status: str = "OK",
        error_message: str = "",
    ) -> None:
        with self.db.get_session() as session:
            session.add(
                ActivityLog(
                    gesture_name=gesture_name,
                    action_executed=action_executed,
                    confidence=confidence,
                    mode=mode,
                    status=status,
                    error_message=error_message,
                )
            )
            session.commit()

    def get_recent_activity(self, limit: int = 100) -> list[ActivityLog]:
        with self.db.get_session() as session:
            return (
                session.query(ActivityLog)
                .order_by(ActivityLog.timestamp.desc())
                .limit(limit)
                .all()
            )

    def clear_activity(self) -> None:
        with self.db.get_session() as session:
            session.query(ActivityLog).delete()
            session.commit()

    def get_calibration_profiles(self) -> list[CalibrationProfile]:
        with self.db.get_session() as session:
            return session.query(CalibrationProfile).order_by(CalibrationProfile.name).all()

    def save_calibration_profile(
        self,
        name: str,
        roi_left: float,
        roi_top: float,
        roi_right: float,
        roi_bottom: float,
        pinch_threshold: float,
        cursor_sensitivity: float,
        cursor_smoothing: float,
        set_active: bool = True,
    ) -> CalibrationProfile:
        with self.db.get_session() as session:
            if set_active:
                session.query(CalibrationProfile).update({CalibrationProfile.is_active: False})
            profile = (
                session.query(CalibrationProfile)
                .filter(CalibrationProfile.name == name)
                .first()
            )
            if profile is None:
                profile = CalibrationProfile(name=name)
                session.add(profile)
            profile.roi_left = roi_left
            profile.roi_top = roi_top
            profile.roi_right = roi_right
            profile.roi_bottom = roi_bottom
            profile.pinch_threshold = pinch_threshold
            profile.cursor_sensitivity = cursor_sensitivity
            profile.cursor_smoothing = cursor_smoothing
            profile.is_active = set_active
            session.commit()
            session.refresh(profile)
            return profile

    def set_preference(self, key: str, value: Any) -> None:
        with self.db.get_session() as session:
            pref = session.get(Preference, key)
            if pref is None:
                pref = Preference(key=key, value=str(value))
                session.add(pref)
            else:
                pref.value = str(value)
            session.commit()

    def get_preference(self, key: str, default: str | None = None) -> str | None:
        with self.db.get_session() as session:
            pref = session.get(Preference, key)
            return pref.value if pref else default
