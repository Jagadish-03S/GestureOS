"""Home Dashboard page for GestureOS."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from config.settings import APP_NAME, APP_TAGLINE
from ui.widgets.cards import GlassCard, StatCard


class DashboardPage(QWidget):
    """Main overview dashboard with live status cards and quick controls."""

    toggle_engine_requested = Signal()
    mode_changed = Signal(str)
    open_settings_requested = Signal()

    def __init__(self, initial_mode: str = "Mouse Mode", parent=None) -> None:
        super().__init__(parent)
        self._engine_active = False

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(18)

        # Welcome Banner
        banner = GlassCard()
        banner_layout = QHBoxLayout(banner)
        banner_layout.setContentsMargins(22, 18, 22, 18)

        title_col = QVBoxLayout()
        title = QLabel(f"Welcome to {APP_NAME}")
        title.setObjectName("PageHeader")
        subtitle = QLabel(f"{APP_TAGLINE}  •  Touchless Windows Control System")
        subtitle.setObjectName("PageSubheader")
        title_col.addWidget(title)
        title_col.addWidget(subtitle)

        self.start_btn = QPushButton("START GESTURE CONTROL")
        self.start_btn.setObjectName("PrimaryButton")
        self.start_btn.setMinimumHeight(44)
        self.start_btn.clicked.connect(self.toggle_engine_requested.emit)

        banner_layout.addLayout(title_col, 1)
        banner_layout.addWidget(self.start_btn)
        root.addWidget(banner)

        # Status Grid
        grid = QGridLayout()
        grid.setSpacing(14)

        self.camera_card = StatCard("Camera Status", "Standby", "#9BA3B4")
        self.engine_card = StatCard("Gesture Engine", "Stopped", "#F87171")
        self.gesture_card = StatCard("Active Gesture", "None", "#00D4FF")
        self.hand_card = StatCard("Hand Detection", "Not Detected", "#9BA3B4")
        self.mode_card = StatCard("Control Mode", initial_mode, "#A78BFA")
        self.cpu_card = StatCard("CPU Usage", "0.0%", "#34D399")
        self.uptime_card = StatCard("App Uptime", "00:00:00", "#E6EDF3")
        self.fps_card = StatCard("Tracking FPS", "0.0 FPS", "#00D4FF")

        cards = [
            self.camera_card,
            self.engine_card,
            self.gesture_card,
            self.hand_card,
            self.mode_card,
            self.cpu_card,
            self.uptime_card,
            self.fps_card,
        ]
        for idx, card in enumerate(cards):
            grid.addWidget(card, idx // 4, idx % 4)
        root.addLayout(grid)

        # Quick Controls Card
        quick_card = GlassCard()
        quick_layout = QHBoxLayout(quick_card)
        quick_layout.setContentsMargins(20, 16, 20, 16)
        quick_layout.setSpacing(14)

        mode_label = QLabel("Quick Control Mode:")
        mode_label.setStyleSheet("font-weight: 600;")
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(
            ["Mouse Mode", "Presentation Mode", "Media Mode", "Scroll Mode", "Custom Mode"]
        )
        self.mode_combo.setCurrentText(initial_mode)
        self.mode_combo.currentTextChanged.connect(self.mode_changed.emit)

        quick_settings_btn = QPushButton("Quick Settings")
        quick_settings_btn.setObjectName("SecondaryButton")
        quick_settings_btn.clicked.connect(self.open_settings_requested.emit)

        quick_layout.addWidget(mode_label)
        quick_layout.addWidget(self.mode_combo)
        quick_layout.addStretch(1)
        quick_layout.addWidget(quick_settings_btn)
        root.addWidget(quick_card)
        root.addStretch(1)

    def set_engine_running(self, running: bool) -> None:
        self._engine_active = running
        if running:
            self.start_btn.setText("STOP GESTURE CONTROL")
            self.start_btn.setObjectName("DangerButton")
            self.engine_card.set_value("Running", "#34D399")
        else:
            self.start_btn.setText("START GESTURE CONTROL")
            self.start_btn.setObjectName("PrimaryButton")
            self.engine_card.set_value("Stopped", "#F87171")
            self.gesture_card.set_value("None", "#00D4FF")
            self.hand_card.set_value("Not Detected", "#9BA3B4")
            self.fps_card.set_value("0.0 FPS", "#00D4FF")
        self.start_btn.style().unpolish(self.start_btn)
        self.start_btn.style().polish(self.start_btn)

    def update_camera_status(self, connected: bool, message: str) -> None:
        color = "#34D399" if connected else "#F87171"
        self.camera_card.set_value(message, color)

    def update_telemetry(self, data: dict) -> None:
        detected = data.get("hand_detected", False)
        self.hand_card.set_value(
            f"Detected ({data.get('handedness', '-')})" if detected else "Not Detected",
            "#34D399" if detected else "#9BA3B4",
        )
        self.gesture_card.set_value(data.get("gesture", "None"), "#00D4FF")
        self.fps_card.set_value(f"{data.get('fps', 0.0)} FPS", "#00D4FF")
        self.mode_card.set_value(data.get("mode", "Mouse Mode"), "#A78BFA")

    def update_system_stats(self, cpu: float, uptime_str: str) -> None:
        self.cpu_card.set_value(f"{cpu:.1f}%", "#34D399" if cpu < 75 else "#FBBF24")
        self.uptime_card.set_value(uptime_str, "#E6EDF3")
