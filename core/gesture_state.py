"""Gesture state machine for click, double-click, drag, and cooldowns."""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class StateEvent:
    """Represents a validated state transition event."""

    gesture_id: str
    action: str
    confidence: float


class GestureStateMachine:
    """Manages multi-frame validation, cooldowns, and pinch click/drag/double-click states."""

    def __init__(
        self,
        drag_hold_ms: int = 350,
        double_pinch_ms: int = 450,
        default_cooldown_ms: int = 400,
        stability_frames: int = 3,
    ) -> None:
        self.drag_hold_ms = drag_hold_ms
        self.double_pinch_ms = double_pinch_ms
        self.default_cooldown_ms = default_cooldown_ms
        self.stability_frames = stability_frames

        self._last_gesture: str = "none"
        self._stable_count: int = 0
        self._cooldowns: dict[str, float] = {}

        # Pinch state tracking
        self._pinching: bool = False
        self._pinch_start_time: float = 0.0
        self._dragging: bool = False
        self._last_pinch_release_time: float = 0.0
        self._pending_single_click: bool = False

    def reset(self) -> None:
        self._last_gesture = "none"
        self._stable_count = 0
        self._pinching = False
        self._dragging = False
        self._pending_single_click = False

    def is_on_cooldown(self, gesture_id: str, cooldown_ms: int | None = None, now: float | None = None) -> bool:
        now = now if now is not None else time.monotonic()
        cd = (cooldown_ms if cooldown_ms is not None else self.default_cooldown_ms) / 1000.0
        last = self._cooldowns.get(gesture_id, 0.0)
        return (now - last) < cd

    def mark_triggered(self, gesture_id: str, now: float | None = None) -> None:
        self._cooldowns[gesture_id] = now if now is not None else time.monotonic()

    def update_pinch(self, is_pinching: bool, now: float | None = None) -> list[str]:
        """Process pinch state transitions and return triggered mouse events."""
        now = now if now is not None else time.monotonic()
        events: list[str] = []

        if is_pinching and not self._pinching:
            self._pinching = True
            self._pinch_start_time = now
            self._dragging = False
        elif is_pinching and self._pinching:
            held_ms = (now - self._pinch_start_time) * 1000.0
            if not self._dragging and held_ms >= self.drag_hold_ms:
                self._dragging = True
                self._pending_single_click = False
                events.append("start_drag")
        elif not is_pinching and self._pinching:
            self._pinching = False
            if self._dragging:
                self._dragging = False
                events.append("stop_drag")
            else:
                since_last = (now - self._last_pinch_release_time) * 1000.0
                if self._pending_single_click and since_last <= self.double_pinch_ms:
                    self._pending_single_click = False
                    events.append("double_click")
                else:
                    self._pending_single_click = True
                    self._last_pinch_release_time = now
        elif not is_pinching and self._pending_single_click:
            since_last = (now - self._last_pinch_release_time) * 1000.0
            if since_last > self.double_pinch_ms:
                self._pending_single_click = False
                events.append("left_click")

        return events

    def validate_discrete_gesture(
        self,
        gesture_id: str,
        cooldown_ms: int | None = None,
        now: float | None = None,
    ) -> bool:
        """Require consecutive stable frames and respect cooldown before firing."""
        now = now if now is not None else time.monotonic()
        if gesture_id == "none":
            self._last_gesture = "none"
            self._stable_count = 0
            return False

        if gesture_id == self._last_gesture:
            self._stable_count += 1
        else:
            self._last_gesture = gesture_id
            self._stable_count = 1

        if self._stable_count < self.stability_frames:
            return False

        if self.is_on_cooldown(gesture_id, cooldown_ms, now=now):
            return False

        self.mark_triggered(gesture_id, now=now)
        return True
