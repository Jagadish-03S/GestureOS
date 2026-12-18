"""Media Mode: playback, volume, and track switching."""

from __future__ import annotations

from modes.mouse_mode import BaseControlMode


class MediaMode(BaseControlMode):
    """Maps gestures to media playback and volume controls."""

    name = "Media Mode"

    _OVERRIDES = {
        "pinch_click": "media_play_pause",
        "swipe_left": "media_prev",
        "swipe_right": "media_next",
        "thumb_up": "volume_up",
        "thumb_down": "volume_down",
        "peace_right_click": "mute_toggle",
    }

    def map_gesture(self, gesture_id: str, default_action: str) -> str:
        return self._OVERRIDES.get(gesture_id, default_action)
