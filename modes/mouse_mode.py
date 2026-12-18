"""Base class and Mouse Mode action router."""

from __future__ import annotations

from typing import Any


class BaseControlMode:
    """Base class for smart control modes."""

    name: str = "Base Mode"

    def map_gesture(self, gesture_id: str, default_action: str) -> str:
        """Return the action name to execute for a given gesture_id."""
        return default_action


class MouseMode(BaseControlMode):
    """Full touchless mouse operation mode."""

    name = "Mouse Mode"

    def map_gesture(self, gesture_id: str, default_action: str) -> str:
        return default_action
