"""Windows screen brightness controller with graceful fallback."""

from __future__ import annotations

from utils.logger import logger
from utils.validators import clamp


class BrightnessController:
    """Controls display brightness where supported by hardware."""

    def __init__(self, safe_test_mode: bool = False) -> None:
        self.safe_test_mode = safe_test_mode
        self.action_log: list[str] = []
        self._virtual_brightness = 70
        self.supported = True

    def get_brightness(self) -> int | None:
        if self.safe_test_mode:
            return self._virtual_brightness
        try:
            import screen_brightness_control as sbc

            levels = sbc.get_brightness(display=0)
            if isinstance(levels, list) and levels:
                return int(levels[0])
            return int(levels)
        except Exception as exc:
            self.supported = False
            logger.info("Brightness read unavailable: %s", exc)
            return None

    def change_brightness(self, delta: int) -> tuple[bool, str]:
        if self.safe_test_mode:
            self._virtual_brightness = int(clamp(self._virtual_brightness + delta, 0, 100))
            self.action_log.append(f"brightness:{self._virtual_brightness}")
            return True, f"Brightness set to {self._virtual_brightness}%"

        try:
            import screen_brightness_control as sbc

            current = self.get_brightness()
            if current is None:
                return False, "Brightness control is not supported on this display."
            target = int(clamp(current + delta, 0, 100))
            sbc.set_brightness(target, display=0)
            return True, f"Brightness set to {target}%"
        except Exception as exc:
            self.supported = False
            logger.warning("Brightness control unavailable: %s", exc)
            return False, "Brightness control is not supported on this display."
