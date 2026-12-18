"""Calibration helpers for ROI boundaries and pinch thresholds."""

from __future__ import annotations

from dataclasses import dataclass

from utils.validators import clamp, validate_roi


@dataclass
class CalibrationData:
    """Active calibration parameters."""

    roi_left: float = 0.15
    roi_top: float = 0.15
    roi_right: float = 0.85
    roi_bottom: float = 0.85
    pinch_threshold: float = 0.045
    cursor_sensitivity: float = 1.5
    cursor_smoothing: float = 0.45

    def roi_tuple(self) -> tuple[float, float, float, float]:
        return validate_roi(self.roi_left, self.roi_top, self.roi_right, self.roi_bottom)

    def normalize_thresholds(self) -> None:
        self.roi_left, self.roi_top, self.roi_right, self.roi_bottom = self.roi_tuple()
        self.pinch_threshold = clamp(self.pinch_threshold, 0.02, 0.12)
        self.cursor_sensitivity = clamp(self.cursor_sensitivity, 0.5, 4.0)
        self.cursor_smoothing = clamp(self.cursor_smoothing, 0.0, 0.9)
