"""Keyboard shortcut and keystroke controller."""

from __future__ import annotations

import pyautogui

from utils.logger import logger


class KeyboardController:
    """Executes safe, predefined keyboard shortcuts."""

    def __init__(self, safe_test_mode: bool = False) -> None:
        self.safe_test_mode = safe_test_mode
        self.action_log: list[str] = []

    def press_key(self, key: str) -> None:
        if self.safe_test_mode:
            self.action_log.append(f"press:{key}")
            return
        try:
            pyautogui.press(key, _pause=False)
        except Exception as exc:
            logger.error("Key press '%s' failed: %s", key, exc)

    def hotkey(self, *keys: str) -> None:
        if self.safe_test_mode:
            self.action_log.append(f"hotkey:{'+'.join(keys)}")
            return
        try:
            pyautogui.hotkey(*keys, _pause=False)
        except Exception as exc:
            logger.error("Hotkey %s failed: %s", keys, exc)

    def switch_window(self) -> None:
        self.hotkey("alt", "tab")

    def next_slide(self) -> None:
        self.press_key("right")

    def prev_slide(self) -> None:
        self.press_key("left")
