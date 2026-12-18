"""Main application window with sidebar navigation and stacked pages."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from config.settings import APP_NAME, APP_TAGLINE, AppSettings
from core.gesture_engine import GestureEngine
from database.repository import GestureRepository
from ui.about_page import AboutPage
from ui.calibration_page import CalibrationPage
from ui.dashboard import DashboardPage
from ui.gesture_library import GestureLibraryPage
from ui.history_page import HistoryPage
from ui.live_studio import LiveStudioPage
from ui.settings_page import SettingsPage
from ui.styles.theme import DARK_THEME_QSS
from utils.system_info import format_uptime, get_cpu_usage, get_uptime_seconds


class MainWindow(QMainWindow):
    """Primary GestureOS desktop window."""

    def __init__(self, settings: AppSettings, repo: GestureRepository) -> None:
        super().__init__()
        self.settings = settings
        self.repo = repo
        self.engine: GestureEngine | None = None

        self.setWindowTitle(f"{APP_NAME} — {APP_TAGLINE}")
        self.resize(1220, 780)
        self.setMinimumSize(1020, 680)
        self.setStyleSheet(DARK_THEME_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 22, 16, 20)
        side_layout.setSpacing(8)

        logo = QLabel(APP_NAME)
        logo.setObjectName("SidebarTitle")
        tagline = QLabel("Without Touch.")
        tagline.setObjectName("SidebarTagline")
        side_layout.addWidget(logo)
        side_layout.addWidget(tagline)
        side_layout.addSpacing(18)

        self.nav_buttons: list[QPushButton] = []
        nav_items = [
            "Home Dashboard",
            "Live Control Studio",
            "Gesture Library",
            "Settings",
            "Calibration Center",
            "Activity History",
            "About & Help",
        ]
        for idx, text in enumerate(nav_items):
            btn = QPushButton(text)
            btn.setObjectName("NavButton")
            btn.setProperty("active", idx == 0)
            btn.clicked.connect(lambda checked=False, i=idx: self._switch_page(i))
            side_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        side_layout.addStretch(1)

        self.emergency_btn = QPushButton("EMERGENCY STOP")
        self.emergency_btn.setObjectName("DangerButton")
        self.emergency_btn.clicked.connect(self.stop_engine)
        side_layout.addWidget(self.emergency_btn)

        main_layout.addWidget(sidebar)

        # Right area: Top status bar + Stacked pages
        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(0)

        top_bar = QWidget()
        top_bar.setFixedHeight(48)
        top_bar.setStyleSheet(
            "background-color: #111622; border-bottom: 1px solid rgba(0, 212, 255, 0.14);"
        )
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        self.mode_badge = QLabel(f"Active Mode: {settings.active_mode}")
        self.mode_badge.setStyleSheet(
            "color: #00D4FF; font-weight: 600; background: rgba(0, 212, 255, 0.12); "
            "padding: 4px 12px; border-radius: 12px;"
        )
        self.top_status = QLabel("Engine: Standby")
        self.top_status.setStyleSheet("color: #9BA3B4; font-weight: 500;")

        top_layout.addWidget(self.mode_badge)
        top_layout.addStretch(1)
        top_layout.addWidget(self.top_status)
        right_col.addWidget(top_bar)

        self.stack = QStackedWidget()
        self.dashboard = DashboardPage(settings.active_mode)
        self.live_studio = LiveStudioPage()
        self.gesture_library = GestureLibraryPage(repo)
        self.settings_page = SettingsPage(settings)
        self.calibration_page = CalibrationPage(settings, repo)
        self.history_page = HistoryPage(repo)
        self.about_page = AboutPage()

        for page in (
            self.dashboard,
            self.live_studio,
            self.gesture_library,
            self.settings_page,
            self.calibration_page,
            self.history_page,
            self.about_page,
        ):
            self.stack.addWidget(page)

        right_col.addWidget(self.stack, 1)
        main_layout.addLayout(right_col, 1)

        # Connect signals
        self.dashboard.toggle_engine_requested.connect(self.toggle_engine)
        self.dashboard.mode_changed.connect(self._on_mode_changed)
        self.dashboard.open_settings_requested.connect(lambda: self._switch_page(3))

        self.live_studio.start_camera_requested.connect(self.start_engine)
        self.live_studio.stop_camera_requested.connect(self.stop_engine)
        self.live_studio.pause_requested.connect(lambda: self._set_paused(True))
        self.live_studio.resume_requested.connect(lambda: self._set_paused(False))
        self.live_studio.recalibrate_requested.connect(lambda: self._switch_page(4))

        self.gesture_library.gestures_updated.connect(self._reload_engine_configs)
        self.settings_page.settings_saved.connect(self._apply_settings)
        self.calibration_page.calibration_applied.connect(self._apply_settings)

        # System stats timer
        self._sys_timer = QTimer(self)
        self._sys_timer.timeout.connect(self._update_system_stats)
        self._sys_timer.start(1000)

    def _switch_page(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if index == 5:
            self.history_page.refresh()

    def _on_mode_changed(self, mode: str) -> None:
        self.settings.active_mode = mode
        self.settings.save()
        self.mode_badge.setText(f"Active Mode: {mode}")
        if self.engine:
            self.engine.apply_settings(self.settings)

    def _reload_engine_configs(self) -> None:
        if self.engine:
            self.engine.reload_gesture_configs()

    def _apply_settings(self, new_settings: AppSettings) -> None:
        self.settings = new_settings
        if self.engine:
            self.engine.apply_settings(new_settings)

    def _set_paused(self, paused: bool) -> None:
        if self.engine:
            self.engine.set_paused(paused)

    def toggle_engine(self) -> None:
        if self.engine and self.engine.isRunning():
            self.stop_engine()
        else:
            self.start_engine()

    def start_engine(self) -> None:
        if self.engine and self.engine.isRunning():
            return
        self.engine = GestureEngine(self.settings, self.repo)
        self.engine.frame_ready.connect(self.live_studio.update_frame)
        self.engine.telemetry_updated.connect(self.dashboard.update_telemetry)
        self.engine.telemetry_updated.connect(self.live_studio.update_telemetry)
        self.engine.camera_status_changed.connect(self.dashboard.update_camera_status)
        self.engine.start()

        self.dashboard.set_engine_running(True)
        self.top_status.setText("Engine: Active")
        self.top_status.setStyleSheet("color: #34D399; font-weight: 600;")

    def stop_engine(self) -> None:
        if self.engine and self.engine.isRunning():
            self.engine.emergency_stop()
        self.dashboard.set_engine_running(False)
        self.live_studio.clear_feed()
        self.top_status.setText("Engine: Standby")
        self.top_status.setStyleSheet("color: #9BA3B4; font-weight: 500;")

    def _update_system_stats(self) -> None:
        cpu = get_cpu_usage()
        uptime = format_uptime(get_uptime_seconds())
        self.dashboard.update_system_stats(cpu, uptime)

    def closeEvent(self, event) -> None:
        self.stop_engine()
        self.repo.db.close()
        super().closeEvent(event)
