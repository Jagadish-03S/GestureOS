"""Live Control Studio page with webcam feed and real-time hand telemetry."""

from __future__ import annotations

import cv2
import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.cards import GlassCard, StatCard


class LiveStudioPage(QWidget):
    """Displays live webcam feed, landmark overlay, and tracking controls."""

    start_camera_requested = Signal()
    stop_camera_requested = Signal()
    pause_requested = Signal()
    resume_requested = Signal()
    recalibrate_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        header = QLabel("Live Control Studio")
        header.setObjectName("PageHeader")
        root.addWidget(header)

        content = QHBoxLayout()
        content.setSpacing(16)

        # Video Feed Card
        video_card = GlassCard()
        video_layout = QVBoxLayout(video_card)
        video_layout.setContentsMargins(12, 12, 12, 12)

        self.video_label = QLabel("Camera feed inactive.\nClick 'Start Camera' to begin.")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(640, 440)
        self.video_label.setStyleSheet(
            "background-color: #090C12; border-radius: 10px; color: #8B949E; font-size: 14px;"
        )
        video_layout.addWidget(self.video_label)
        content.addWidget(video_card, 3)

        # Telemetry Side Panel
        side_col = QVBoxLayout()
        side_col.setSpacing(12)

        self.status_card = StatCard("Tracking Status", "Idle", "#9BA3B4")
        self.hand_card = StatCard("Detected Hand", "-", "#A78BFA")
        self.gesture_card = StatCard("Current Gesture", "None", "#00D4FF")
        self.conf_card = StatCard("Confidence", "0.0%", "#34D399")
        self.cursor_card = StatCard("Cursor Position", "0, 0", "#E6EDF3")
        self.fps_card = StatCard("Tracking FPS", "0.0", "#00D4FF")

        for c in (
            self.status_card,
            self.hand_card,
            self.gesture_card,
            self.conf_card,
            self.cursor_card,
            self.fps_card,
        ):
            side_col.addWidget(c)

        side_col.addStretch(1)
        content.addLayout(side_col, 1)
        root.addLayout(content, 1)

        # Control Bar
        controls = GlassCard()
        ctrl_layout = QHBoxLayout(controls)
        ctrl_layout.setContentsMargins(16, 12, 16, 12)
        ctrl_layout.setSpacing(12)

        self.btn_start = QPushButton("Start Camera")
        self.btn_start.setObjectName("PrimaryButton")
        self.btn_start.clicked.connect(self.start_camera_requested.emit)

        self.btn_stop = QPushButton("Stop Camera")
        self.btn_stop.setObjectName("DangerButton")
        self.btn_stop.clicked.connect(self.stop_camera_requested.emit)

        self.btn_pause = QPushButton("Pause Recognition")
        self.btn_pause.setObjectName("SecondaryButton")
        self.btn_pause.clicked.connect(self.pause_requested.emit)

        self.btn_resume = QPushButton("Resume Recognition")
        self.btn_resume.setObjectName("SecondaryButton")
        self.btn_resume.clicked.connect(self.resume_requested.emit)

        self.btn_recal = QPushButton("Recalibrate")
        self.btn_recal.setObjectName("SecondaryButton")
        self.btn_recal.clicked.connect(self.recalibrate_requested.emit)

        for b in (self.btn_start, self.btn_stop, self.btn_pause, self.btn_resume, self.btn_recal):
            ctrl_layout.addWidget(b)
        ctrl_layout.addStretch(1)
        root.addWidget(controls)

    def update_frame(self, bgr_frame: np.ndarray) -> None:
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        bytes_per_line = ch * w
        qimg = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg).scaled(
            self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.video_label.setPixmap(pixmap)

    def clear_feed(self) -> None:
        self.video_label.clear()
        self.video_label.setText("Camera feed inactive.\nClick 'Start Camera' to begin.")
        self.status_card.set_value("Idle", "#9BA3B4")

    def update_telemetry(self, data: dict) -> None:
        paused = data.get("paused", False)
        self.status_card.set_value("Paused" if paused else "Active", "#FBBF24" if paused else "#34D399")
        self.hand_card.set_value(
            data.get("handedness", "-") if data.get("hand_detected") else "None", "#A78BFA"
        )
        self.gesture_card.set_value(data.get("gesture", "None"), "#00D4FF")
        self.conf_card.set_value(f"{data.get('confidence', 0.0)}%", "#34D399")
        self.cursor_card.set_value(
            f"{data.get('cursor_x', 0)}, {data.get('cursor_y', 0)}", "#E6EDF3"
        )
        self.fps_card.set_value(f"{data.get('fps', 0.0)}", "#00D4FF")
