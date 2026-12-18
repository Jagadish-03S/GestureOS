"""Input and configuration validation utilities."""

from __future__ import annotations


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a numeric value to [min_val, max_val]."""
    return max(min_val, min(max_val, value))


def validate_roi(left: float, top: float, right: float, bottom: float) -> tuple[float, float, float, float]:
    """Ensure ROI boundaries are valid and have minimum span."""
    left = clamp(left, 0.0, 0.8)
    top = clamp(top, 0.0, 0.8)
    right = clamp(right, left + 0.15, 1.0)
    bottom = clamp(bottom, top + 0.15, 1.0)
    return left, top, right, bottom
