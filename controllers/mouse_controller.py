"""Touchless mouse controller with smoothing, coordinate mapping, and drag support."""

from __future__ import annotations

import pyautogui

from utils.logger import logger
from utils.validators import clamp

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.0


class MouseController:
    """Controls Windows mouse cursor, clicks, dragging, and scrolling."""

    def __init__(self, safe_test_mode: bool = False) -> None:
        self.safe_test_mode = safe_test_mode
        self._dragging = False
        self._smooth_x: float | None = None
        self._smooth_y: float | None = None
        try:
            self.screen_width, self.screen_height = pyautogui.size()
        except Exception:
            self.screen_width, self.screen_height = 1920, 1080
        self.action_log: list[str] = []

    def reset_smoothing(self) -> None:
        """Reset exponential smoothing state."""
        self._smooth_x = None
        self._smooth_y = None

    def map_to_screen(
        self,
        norm_x: float,
        norm_y: float,
        roi: tuple[float, float, float, float] = (0.15, 0.15, 0.85, 0.85),
        sensitivity: float = 1.5,
        smoothing: float = 0.45,
    ) -> tuple[int, int]:
        """Map normalized hand coordinates in ROI to screen pixel coordinates."""
        left, top, right, bottom = roi
        span_x = max(0.05, right - left)
        span_y = max(0.05, bottom - top)

        rel_x = (norm_x - left) / span_x
        rel_y = (norm_y - top) / span_y

        # Apply sensitivity around center
        rel_x = 0.5 + (rel_x - 0.5) * sensitivity
        rel_y = 0.5 + (rel_y - 0.5) * sensitivity

        target_x = clamp(rel_x, 0.0, 1.0) * (self.screen_width - 1)
        target_y = clamp(rel_y, 0.0, 1.0) * (self.screen_height - 1)

        alpha = clamp(1.0 - smoothing, 0.05, 1.0)
        if self._smooth_x is None or self._smooth_y is None:
            self._smooth_x, self._smooth_y = target_x, target_y
        else:
            self._smooth_x += alpha * (target_x - self._smooth_x)
            self._smooth_y += alpha * (target_y - self._smooth_y)

        return int(round(self._smooth_x)), int(round(self._smooth_y))

    def move(self, x: int, y: int) -> None:
        if self.safe_test_mode:
            self.action_log.append(f"move:{x},{y}")
            return
        try:
            pyautogui.moveTo(x, y, _pause=False)
        except Exception as exc:
            logger.error("Mouse move failed: %s", exc)

    def left_click(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("left_click")
            return
        try:
            pyautogui.click(button="left", _pause=False)
        except Exception as exc:
            logger.error("Left click failed: %s", exc)

    def right_click(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("right_click")
            return
        try:
            pyautogui.click(button="right", _pause=False)
        except Exception as exc:
            logger.error("Right click failed: %s", exc)

    def double_click(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("double_click")
            return
        try:
            pyautogui.doubleClick(_pause=False)
        except Exception as exc:
            logger.error("Double click failed: %s", exc)

    def start_drag(self) -> None:
        if self._dragging:
            return
        self._dragging = True
        if self.safe_test_mode:
            self.action_log.append("start_drag")
            return
        try:
            pyautogui.mouseDown(button="left", _pause=False)
        except Exception as exc:
            logger.error("Start drag failed: %s", exc)

    def stop_drag(self) -> None:
        if not self._dragging:
            return
        self._dragging = False
        if self.safe_test_mode:
            self.action_log.append("stop_drag")
            return
        try:
            pyautogui.mouseUp(button="left", _pause=False)
        except Exception as exc:
            logger.error("Stop drag failed: %s", exc)

    def scroll_vertical(self, amount: int) -> None:
        if amount == 0:
            return
        if self.safe_test_mode:
            self.action_log.append(f"scroll_v:{amount}")
            return
        try:
            pyautogui.scroll(amount, _pause=False)
        except Exception as exc:
            logger.error("Vertical scroll failed: %s", exc)

    def scroll_horizontal(self, amount: int) -> None:
        if amount == 0:
            return
        if self.safe_test_mode:
            self.action_log.append(f"scroll_h:{amount}")
            return
        try:
            pyautogui.hscroll(amount, _pause=False)
        except Exception as exc:
            logger.error("Horizontal scroll failed: %s", exc)

    def emergency_release(self) -> None:
        """Release any held mouse buttons immediately."""
        self._dragging = False
        if not self.safe_test_mode:
            try:
                pyautogui.mouseUp(button="left", _pause=False)
            except Exception:
                pass
        else:
            self.action_log.append("emergency_release")
