"""Windows media playback controller."""

from __future__ import annotations

import pyautogui

from utils.logger import logger


class MediaController:
    """Controls system media playback (play/pause, next, previous)."""

    def __init__(self, safe_test_mode: bool = False) -> None:
        self.safe_test_mode = safe_test_mode
        self.action_log: list[str] = []

    def play_pause(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("media_play_pause")
            return
        try:
            pyautogui.press("playpause", _pause=False)
        except Exception as exc:
            logger.error("Media play/pause failed: %s", exc)

    def next_track(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("media_next")
            return
        try:
            pyautogui.press("nexttrack", _pause=False)
        except Exception as exc:
            logger.error("Media next track failed: %s", exc)

    def prev_track(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("media_prev")
            return
        try:
            pyautogui.press("prevtrack", _pause=False)
        except Exception as exc:
            logger.error("Media previous track failed: %s", exc)
