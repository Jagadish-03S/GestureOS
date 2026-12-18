"""Presentation Mode: slide navigation and pointer control."""

from __future__ import annotations

from modes.mouse_mode import BaseControlMode


class PresentationMode(BaseControlMode):
    """Maps swipe and pinch gestures to presentation controls."""

    name = "Presentation Mode"

    _OVERRIDES = {
        "swipe_right": "next_slide",
        "swipe_left": "prev_slide",
        "pinch_click": "next_slide",
        "three_finger_switch": "switch_window",
    }

    def map_gesture(self, gesture_id: str, default_action: str) -> str:
        return self._OVERRIDES.get(gesture_id, default_action)
