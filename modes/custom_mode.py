"""Custom Mode: user-defined gesture mappings."""

from __future__ import annotations

from modes.mouse_mode import BaseControlMode


class CustomMode(BaseControlMode):
    """Uses custom user-configured gesture-to-action mappings."""

    name = "Custom Mode"

    def __init__(self, custom_mappings: dict[str, str] | None = None) -> None:
        self.custom_mappings = custom_mappings or {}

    def map_gesture(self, gesture_id: str, default_action: str) -> str:
        return self.custom_mappings.get(gesture_id, default_action)
