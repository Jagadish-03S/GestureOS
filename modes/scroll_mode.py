"""Scroll Mode: document and webpage navigation."""

from __future__ import annotations

from modes.mouse_mode import BaseControlMode


class ScrollMode(BaseControlMode):
    """Prioritizes smooth vertical and horizontal scrolling."""

    name = "Scroll Mode"

    _OVERRIDES = {
        "index_point": "scroll",
        "two_finger_scroll": "scroll",
    }

    def map_gesture(self, gesture_id: str, default_action: str) -> str:
        return self._OVERRIDES.get(gesture_id, default_action)
