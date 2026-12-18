"""Windows application and window management controller."""

from __future__ import annotations

from utils.logger import logger


class WindowController:
    """Manages active Windows applications safely."""

    def __init__(self, safe_test_mode: bool = False) -> None:
        self.safe_test_mode = safe_test_mode
        self.action_log: list[str] = []

    def minimize_active_window(self) -> None:
        if self.safe_test_mode:
            self.action_log.append("minimize_window")
            return
        try:
            import win32con
            import win32gui

            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
        except Exception as exc:
            logger.error("Minimize active window failed: %s", exc)

    def get_active_window_title(self) -> str:
        if self.safe_test_mode:
            return "SafeTestWindow"
        try:
            import win32gui

            hwnd = win32gui.GetForegroundWindow()
            return win32gui.GetWindowText(hwnd) if hwnd else ""
        except Exception:
            return ""
