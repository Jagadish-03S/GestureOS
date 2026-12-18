"""Calibration Center page for ROI boundaries and thresholds."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from config.settings import AppSettings
from database.repository import GestureRepository
from ui.widgets.cards import GlassCard
from utils.validators import validate_roi


class CalibrationPage(QWidget):
    """Allows configuring ROI boundaries, pinch distance, and saving profiles."""

    calibration_applied = Signal(AppSettings)

    def __init__(self, settings: AppSettings, repo: GestureRepository, parent=None) -> None:
        super().__init__(parent)
        self.settings = settings
        self.repo = repo

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        header = QLabel("Calibration Center")
        header.setObjectName("PageHeader")
        root.addWidget(header)

        card = GlassCard()
        form = QFormLayout(card)
        form.setContentsMargins(22, 18, 22, 18)
        form.setSpacing(12)

        self.profile_name = QLineEdit("Default Profile")
        self.roi_left = self._make_spin(0.0, 0.7, settings.roi_left)
        self.roi_top = self._make_spin(0.0, 0.7, settings.roi_top)
        self.roi_right = self._make_spin(0.3, 1.0, settings.roi_right)
        self.roi_bottom = self._make_spin(0.3, 1.0, settings.roi_bottom)

        self.pinch_spin = QDoubleSpinBox()
        self.pinch_spin.setRange(0.02, 0.12)
        self.pinch_spin.setSingleStep(0.005)
        self.pinch_spin.setDecimals(3)
        self.pinch_spin.setValue(settings.pinch_threshold)

        form.addRow("Profile Name:", self.profile_name)
        form.addRow("ROI Left Boundary:", self.roi_left)
        form.addRow("ROI Top Boundary:", self.roi_top)
        form.addRow("ROI Right Boundary:", self.roi_right)
        form.addRow("ROI Bottom Boundary:", self.roi_bottom)
        form.addRow("Pinch Distance Threshold:", self.pinch_spin)
        root.addWidget(card)

        btn_row = QHBoxLayout()
        apply_btn = QPushButton("Save & Apply Calibration")
        apply_btn.setObjectName("PrimaryButton")
        apply_btn.clicked.connect(self._save_profile)
        btn_row.addStretch(1)
        btn_row.addWidget(apply_btn)
        root.addLayout(btn_row)
        root.addStretch(1)

    @staticmethod
    def _make_spin(min_v: float, max_v: float, val: float) -> QDoubleSpinBox:
        s = QDoubleSpinBox()
        s.setRange(min_v, max_v)
        s.setSingleStep(0.05)
        s.setValue(val)
        return s

    def _save_profile(self) -> None:
        l, t, r, b = validate_roi(
            self.roi_left.value(),
            self.roi_top.value(),
            self.roi_right.value(),
            self.roi_bottom.value(),
        )
        self.settings.roi_left = l
        self.settings.roi_top = t
        self.settings.roi_right = r
        self.settings.roi_bottom = b
        self.settings.pinch_threshold = self.pinch_spin.value()
        self.settings.save()

        self.repo.save_calibration_profile(
            name=self.profile_name.text().strip() or "Custom Profile",
            roi_left=l,
            roi_top=t,
            roi_right=r,
            roi_bottom=b,
            pinch_threshold=self.settings.pinch_threshold,
            cursor_sensitivity=self.settings.cursor_sensitivity,
            cursor_smoothing=self.settings.cursor_smoothing,
        )
        self.calibration_applied.emit(self.settings)
        QMessageBox.information(self, "Calibration Saved", "Calibration profile saved and applied.")
