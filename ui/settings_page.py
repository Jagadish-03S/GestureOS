"""Settings page for GestureOS."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from config.settings import AppSettings
from core.camera import CameraManager
from ui.widgets.cards import GlassCard


class SettingsPage(QWidget):
    """Application, camera, and tracking settings."""

    settings_saved = Signal(AppSettings)

    def __init__(self, settings: AppSettings, parent=None) -> None:
        super().__init__(parent)
        self.settings = settings

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        header = QLabel("Settings")
        header.setObjectName("PageHeader")
        root.addWidget(header)

        card = GlassCard()
        form = QFormLayout(card)
        form.setContentsMargins(22, 18, 22, 18)
        form.setSpacing(12)

        self.cam_combo = QComboBox()
        for idx in CameraManager.list_available_cameras():
            self.cam_combo.addItem(f"Camera {idx}", idx)
        self.cam_combo.setCurrentIndex(max(0, self.cam_combo.findData(settings.camera_index)))

        self.res_combo = QComboBox()
        self.res_combo.addItems(["640x480", "1280x720", "1920x1080"])
        self.res_combo.setCurrentText(f"{settings.camera_width}x{settings.camera_height}")

        self.det_conf = QDoubleSpinBox()
        self.det_conf.setRange(0.2, 0.95)
        self.det_conf.setSingleStep(0.05)
        self.det_conf.setValue(settings.detection_confidence)

        self.trk_conf = QDoubleSpinBox()
        self.trk_conf.setRange(0.2, 0.95)
        self.trk_conf.setSingleStep(0.05)
        self.trk_conf.setValue(settings.tracking_confidence)

        self.sens_spin = QDoubleSpinBox()
        self.sens_spin.setRange(0.5, 4.0)
        self.sens_spin.setSingleStep(0.1)
        self.sens_spin.setValue(settings.cursor_sensitivity)

        self.smooth_spin = QDoubleSpinBox()
        self.smooth_spin.setRange(0.0, 0.9)
        self.smooth_spin.setSingleStep(0.05)
        self.smooth_spin.setValue(settings.cursor_smoothing)

        self.pinch_spin = QDoubleSpinBox()
        self.pinch_spin.setRange(0.02, 0.12)
        self.pinch_spin.setSingleStep(0.005)
        self.pinch_spin.setDecimals(3)
        self.pinch_spin.setValue(settings.pinch_threshold)

        self.cooldown_spin = QSpinBox()
        self.cooldown_spin.setRange(100, 2000)
        self.cooldown_spin.setSingleStep(50)
        self.cooldown_spin.setSuffix(" ms")
        self.cooldown_spin.setValue(settings.gesture_cooldown_ms)

        self.hand_combo = QComboBox()
        self.hand_combo.addItems(["Right", "Left", "Both"])
        self.hand_combo.setCurrentText(settings.dominant_hand)

        self.min_chk = QCheckBox("Start minimized")
        self.min_chk.setChecked(settings.start_minimized)

        self.safe_chk = QCheckBox("Safe Test Mode (simulate mouse/keyboard actions)")
        self.safe_chk.setChecked(settings.safe_test_mode)

        form.addRow("Camera Device:", self.cam_combo)
        form.addRow("Camera Resolution:", self.res_combo)
        form.addRow("Detection Confidence:", self.det_conf)
        form.addRow("Tracking Confidence:", self.trk_conf)
        form.addRow("Cursor Sensitivity:", self.sens_spin)
        form.addRow("Cursor Smoothing:", self.smooth_spin)
        form.addRow("Pinch Threshold:", self.pinch_spin)
        form.addRow("Gesture Cooldown:", self.cooldown_spin)
        form.addRow("Dominant Hand:", self.hand_combo)
        form.addRow("", self.min_chk)
        form.addRow("", self.safe_chk)

        root.addWidget(card)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._save)
        btn_row.addStretch(1)
        btn_row.addWidget(save_btn)
        root.addLayout(btn_row)
        root.addStretch(1)

    def _save(self) -> None:
        w, h = map(int, self.res_combo.currentText().split("x"))
        self.settings.camera_index = int(self.cam_combo.currentData() or 0)
        self.settings.camera_width = w
        self.settings.camera_height = h
        self.settings.detection_confidence = self.det_conf.value()
        self.settings.tracking_confidence = self.trk_conf.value()
        self.settings.cursor_sensitivity = self.sens_spin.value()
        self.settings.cursor_smoothing = self.smooth_spin.value()
        self.settings.pinch_threshold = self.pinch_spin.value()
        self.settings.gesture_cooldown_ms = self.cooldown_spin.value()
        self.settings.dominant_hand = self.hand_combo.currentText()
        self.settings.start_minimized = self.min_chk.isChecked()
        self.settings.safe_test_mode = self.safe_chk.isChecked()
        self.settings.save()
        self.settings_saved.emit(self.settings)
