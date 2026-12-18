"""Unit tests for calibration and configuration validation."""

from core.calibration import CalibrationData
from utils.validators import validate_roi


def test_validate_roi_bounds():
    l, t, r, b = validate_roi(-0.5, 0.2, 0.1, 1.5)
    assert l == 0.0
    assert t == 0.2
    assert r >= l + 0.15
    assert b == 1.0


def test_calibration_data_normalize():
    cal = CalibrationData(
        roi_left=0.1,
        roi_top=0.1,
        roi_right=0.9,
        roi_bottom=0.9,
        pinch_threshold=0.5,
        cursor_sensitivity=10.0,
    )
    cal.normalize_thresholds()
    assert cal.pinch_threshold == 0.12
    assert cal.cursor_sensitivity == 4.0
