"""Webcam capture and enumeration utilities."""

from __future__ import annotations

from typing import Optional

import cv2
import numpy as np

from utils.logger import logger


class CameraManager:
    """Manages OpenCV VideoCapture with safe open, read, and release."""

    def __init__(
        self,
        camera_index: int = 0,
        width: int = 640,
        height: int = 480,
        fps: int = 30,
        flip_horizontal: bool = True,
    ) -> None:
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps
        self.flip_horizontal = flip_horizontal
        self._cap: Optional[cv2.VideoCapture] = None

    @property
    def is_opened(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    def open(self) -> bool:
        """Open the configured webcam."""
        self.release()
        try:
            cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(self.camera_index)
            if not cap.isOpened():
                logger.warning("Unable to open camera index %d", self.camera_index)
                return False

            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            cap.set(cv2.CAP_PROP_FPS, self.fps)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self._cap = cap
            logger.info("Camera %d opened (%dx%d)", self.camera_index, self.width, self.height)
            return True
        except Exception as exc:
            logger.error("Camera open error: %s", exc)
            return False

    def read_frame(self) -> tuple[bool, Optional[np.ndarray]]:
        """Read a single BGR frame from the webcam."""
        if not self.is_opened or self._cap is None:
            return False, None
        ret, frame = self._cap.read()
        if not ret or frame is None:
            return False, None
        if self.flip_horizontal:
            frame = cv2.flip(frame, 1)
        return True, frame

    def release(self) -> None:
        """Safely release webcam resources."""
        if self._cap is not None:
            try:
                self._cap.release()
            except Exception:
                pass
            self._cap = None

    @staticmethod
    def list_available_cameras(max_check: int = 4) -> list[int]:
        """Probe available camera indices."""
        available: list[int] = []
        for idx in range(max_check):
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if cap.isOpened():
                available.append(idx)
            cap.release()
        return available if available else [0]
