"""Application configuration and default settings for GestureOS."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


APP_NAME = "GestureOS"
APP_TAGLINE = "Control Your World. Without Touch."
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(BASE_DIR))) / "GestureOS"
LOGS_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"
DEFAULT_GESTURES_PATH = CONFIG_DIR / "default_gestures.json"
USER_SETTINGS_PATH = DATA_DIR / "user_settings.json"
DATABASE_PATH = DATA_DIR / "gestureos.db"


@dataclass
class AppSettings:
    """Persistent application settings."""

    # Camera
    camera_index: int = 0
    camera_width: int = 640
    camera_height: int = 480
    camera_fps: int = 30
    flip_horizontal: bool = True

    # Hand Tracking
    max_num_hands: int = 1
    detection_confidence: float = 0.65
    tracking_confidence: float = 0.60
    dominant_hand: str = "Right"  # "Right", "Left", "Both"

    # Cursor & Control
    cursor_sensitivity: float = 1.5
    cursor_smoothing: float = 0.45  # 0.0 (raw) to 0.9 (heavy)
    cursor_acceleration: float = 1.2
    pinch_threshold: float = 0.045
    drag_hold_ms: int = 350
    double_pinch_ms: int = 450
    gesture_cooldown_ms: int = 400
    scroll_speed: int = 40

    # Calibration Boundaries (normalized 0.0 - 1.0)
    roi_left: float = 0.15
    roi_top: float = 0.15
    roi_right: float = 0.85
    roi_bottom: float = 0.85

    # Application Behavior
    active_mode: str = "Mouse Mode"
    start_minimized: bool = False
    run_on_startup: bool = False
    safe_test_mode: bool = False
    theme: str = "Cyber Dark"

    # Privacy
    save_activity_history: bool = True
    record_video: bool = False  # Always False by default

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppSettings":
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)

    def save(self, path: Path | None = None) -> None:
        target = path or USER_SETTINGS_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: Path | None = None) -> "AppSettings":
        target = path or USER_SETTINGS_PATH
        if target.exists():
            try:
                with open(target, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return cls.from_dict(data)
            except Exception:
                pass
        settings = cls()
        settings.save(target)
        return settings


def load_default_gestures() -> list[dict[str, Any]]:
    """Load default gesture definitions from JSON."""
    if DEFAULT_GESTURES_PATH.exists():
        with open(DEFAULT_GESTURES_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []
