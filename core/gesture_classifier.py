"""Geometry-based hand gesture classifier using 21 MediaPipe landmarks."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


@dataclass
class GestureResult:
    """Classification output for a single frame."""

    gesture_id: str
    gesture_name: str
    confidence: float
    pinch_distance: float
    is_pinching: bool
    index_tip: tuple[float, float]
    scroll_delta: tuple[float, float]


class GestureClassifier:
    """Classifies hand gestures from normalized 21-landmark coordinates."""

    def __init__(self, pinch_threshold: float = 0.045) -> None:
        self.pinch_threshold = pinch_threshold
        self._prev_wrist_x: float | None = None
        self._prev_scroll_y: float | None = None
        self._prev_scroll_x: float | None = None

    @staticmethod
    def distance(p1: Sequence[float], p2: Sequence[float]) -> float:
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    @staticmethod
    def finger_states(landmarks: Sequence[Sequence[float]], handedness: str = "Right") -> list[bool]:
        """Return [thumb, index, middle, ring, pinky] extended booleans."""
        # Thumb: compare tip (4) vs IP (3) along x relative to wrist/handedness
        if handedness == "Right":
            thumb_open = landmarks[4][0] < landmarks[3][0]
        else:
            thumb_open = landmarks[4][0] > landmarks[3][0]

        # Other 4 fingers: tip y < pip y (image coordinates: y increases downward)
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        others = [landmarks[t][1] < landmarks[p][1] for t, p in zip(tips, pips)]
        return [thumb_open, *others]

    def classify(
        self,
        landmarks: Sequence[Sequence[float]],
        handedness: str = "Right",
        base_confidence: float = 0.9,
    ) -> GestureResult:
        """Classify the current hand pose."""
        if len(landmarks) < 21:
            return GestureResult("none", "None", 0.0, 1.0, False, (0.5, 0.5), (0.0, 0.0))

        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        wrist = landmarks[0]

        pinch_dist = self.distance(thumb_tip, index_tip)
        is_pinching = pinch_dist < self.pinch_threshold

        fingers = self.finger_states(landmarks, handedness)
        thumb, index, middle, ring, pinky = fingers

        # Swipe detection via wrist horizontal velocity
        swipe_dx = 0.0
        if self._prev_wrist_x is not None:
            swipe_dx = wrist[0] - self._prev_wrist_x
        self._prev_wrist_x = wrist[0]

        # Scroll delta
        scroll_dx, scroll_dy = 0.0, 0.0
        if index and middle and not ring and not pinky:
            if self._prev_scroll_y is not None:
                scroll_dy = self._prev_scroll_y - index_tip[1]
            if self._prev_scroll_x is not None:
                scroll_dx = index_tip[0] - self._prev_scroll_x
            self._prev_scroll_y = index_tip[1]
            self._prev_scroll_x = index_tip[0]
        else:
            self._prev_scroll_y = None
            self._prev_scroll_x = None

        # Priority classification
        if swipe_dx > 0.065:
            return GestureResult(
                "swipe_right", "Swipe Right", min(0.95, base_confidence),
                pinch_dist, is_pinching, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )
        if swipe_dx < -0.065:
            return GestureResult(
                "swipe_left", "Swipe Left", min(0.95, base_confidence),
                pinch_dist, is_pinching, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        if is_pinching:
            return GestureResult(
                "pinch_click", "Thumb-Index Pinch", min(0.96, base_confidence),
                pinch_dist, True, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        if all(fingers):
            return GestureResult(
                "open_palm", "Open Palm", base_confidence,
                pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        if not any(fingers):
            return GestureResult(
                "closed_fist", "Closed Fist", base_confidence,
                pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        if thumb and not index and not middle and not ring and not pinky:
            # Thumb up vs thumb down based on thumb tip vs wrist y
            if thumb_tip[1] < landmarks[2][1]:
                return GestureResult(
                    "thumb_up", "Thumb Up", base_confidence,
                    pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
                )
            return GestureResult(
                "thumb_down", "Thumb Down", base_confidence,
                pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        if index and middle and ring and not pinky:
            return GestureResult(
                "three_finger_switch", "Three-Finger Gesture", base_confidence,
                pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        if index and middle and not ring and not pinky:
            finger_spread = self.distance(landmarks[8], landmarks[12])
            if finger_spread > 0.055:
                return GestureResult(
                    "peace_right_click", "Peace / V-Sign", base_confidence,
                    pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
                )
            return GestureResult(
                "two_finger_scroll", "Two-Finger Scroll", base_confidence,
                pinch_dist, False, (index_tip[0], index_tip[1]), (scroll_dx, scroll_dy)
            )

        if index and not middle and not ring and not pinky:
            return GestureResult(
                "index_point", "Index Pointing", base_confidence,
                pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
            )

        return GestureResult(
            "none", "Unrecognized", 0.5,
            pinch_dist, False, (index_tip[0], index_tip[1]), (0.0, 0.0)
        )
