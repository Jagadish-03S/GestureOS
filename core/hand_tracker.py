"""MediaPipe hand landmark tracking and visualization."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

from utils.logger import logger


@dataclass
class HandData:
    """Processed 21-landmark hand data."""

    landmarks: list[tuple[float, float, float]]  # Normalized (x, y, z)
    handedness: str  # "Left" or "Right"
    confidence: float


class HandTracker:
    """Real-time 21-landmark hand tracker using MediaPipe."""

    # MediaPipe hand connection pairs for drawing
    CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),
        (0, 5), (5, 6), (6, 7), (7, 8),
        (5, 9), (9, 10), (10, 11), (11, 12),
        (9, 13), (13, 14), (14, 15), (15, 16),
        (13, 17), (17, 18), (18, 19), (19, 20),
        (0, 17),
    ]

    def __init__(
        self,
        max_num_hands: int = 1,
        detection_confidence: float = 0.65,
        tracking_confidence: float = 0.60,
        smoothing: float = 0.35,
    ) -> None:
        self.max_num_hands = max_num_hands
        self.detection_confidence = detection_confidence
        self.tracking_confidence = tracking_confidence
        self.smoothing = smoothing
        self._prev_landmarks: Optional[list[tuple[float, float, float]]] = None
        self._hands = None
        self._init_mediapipe()

    def _init_mediapipe(self) -> None:
        try:
            import mediapipe as mp

            if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
                self._hands = mp.solutions.hands.Hands(
                    static_image_mode=False,
                    max_num_hands=self.max_num_hands,
                    min_detection_confidence=self.detection_confidence,
                    min_tracking_confidence=self.tracking_confidence,
                )
                logger.info("MediaPipe Hands initialized.")
            else:
                logger.error("MediaPipe solutions.hands not available in installed version.")
        except Exception as exc:
            logger.error("Failed to initialize MediaPipe Hands: %s", exc)
            self._hands = None

    def process(self, bgr_frame: np.ndarray) -> list[HandData]:
        """Detect hands and return smoothed 21-landmark data."""
        if self._hands is None or bgr_frame is None:
            return []

        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._hands.process(rgb)

        hands_out: list[HandData] = []
        if not results.multi_hand_landmarks:
            self._prev_landmarks = None
            return hands_out

        for idx, hand_lm in enumerate(results.multi_hand_landmarks):
            raw = [(lm.x, lm.y, lm.z) for lm in hand_lm.landmark]
            smoothed = self._smooth_landmarks(raw)

            label = "Right"
            score = 0.9
            if results.multi_handedness and idx < len(results.multi_handedness):
                cls = results.multi_handedness[idx].classification[0]
                label = cls.label
                score = float(cls.score)

            hands_out.append(HandData(landmarks=smoothed, handedness=label, confidence=score))
        return hands_out

    def _smooth_landmarks(
        self, raw: list[tuple[float, float, float]]
    ) -> list[tuple[float, float, float]]:
        if self._prev_landmarks is None or len(self._prev_landmarks) != len(raw):
            self._prev_landmarks = raw
            return raw

        alpha = max(0.1, min(1.0, 1.0 - self.smoothing))
        smoothed: list[tuple[float, float, float]] = []
        for (px, py, pz), (rx, ry, rz) in zip(self._prev_landmarks, raw):
            smoothed.append(
                (
                    px + alpha * (rx - px),
                    py + alpha * (ry - py),
                    pz + alpha * (rz - pz),
                )
            )
        self._prev_landmarks = smoothed
        return smoothed

    def draw_landmarks(
        self,
        frame: np.ndarray,
        hand: HandData,
        roi: tuple[float, float, float, float] | None = None,
    ) -> np.ndarray:
        """Draw futuristic neon hand skeleton and optional ROI box on frame."""
        h, w, _ = frame.shape
        if roi is not None:
            l, t, r, b = roi
            cv2.rectangle(
                frame,
                (int(l * w), int(t * h)),
                (int(r * w), int(b * h)),
                (255, 140, 0),
                1,
            )

        pts = [(int(lm[0] * w), int(lm[1] * h)) for lm in hand.landmarks]
        for a, b in self.CONNECTIONS:
            cv2.line(frame, pts[a], pts[b], (255, 180, 0), 2, cv2.LINE_AA)

        for i, (px, py) in enumerate(pts):
            color = (180, 80, 255) if i in (4, 8, 12, 16, 20) else (0, 230, 255)
            radius = 5 if i in (4, 8, 12, 16, 20) else 3
            cv2.circle(frame, (px, py), radius, color, -1, cv2.LINE_AA)

        return frame

    def close(self) -> None:
        if self._hands is not None:
            try:
                self._hands.close()
            except Exception:
                pass
            self._hands = None
