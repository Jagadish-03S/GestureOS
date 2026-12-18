"""Gesture Library page for viewing and customizing gesture mappings."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from database.repository import GestureRepository
from ui.widgets.cards import GlassCard

AVAILABLE_ACTIONS = [
    "move_cursor",
    "left_click",
    "double_click",
    "drag_drop",
    "right_click",
    "scroll",
    "volume_up",
    "volume_down",
    "mute_toggle",
    "media_play_pause",
    "media_next",
    "media_prev",
    "next_slide",
    "prev_slide",
    "switch_window",
    "minimize_window",
    "pause_recognition",
    "resume_recognition",
]


class GestureLibraryPage(QWidget):
    """Displays all supported gestures with enable, action, and sensitivity controls."""

    gestures_updated = Signal()

    def __init__(self, repo: GestureRepository, parent=None) -> None:
        super().__init__(parent)
        self.repo = repo

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(14)

        header_row = QHBoxLayout()
        header = QLabel("Gesture Library")
        header.setObjectName("PageHeader")
        reset_btn = QPushButton("Reset to Defaults")
        reset_btn.setObjectName("SecondaryButton")
        reset_btn.clicked.connect(self._reset_defaults)
        header_row.addWidget(header)
        header_row.addStretch(1)
        header_row.addWidget(reset_btn)
        root.addLayout(header_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        self.container = QWidget()
        self.list_layout = QVBoxLayout(self.container)
        self.list_layout.setSpacing(10)
        scroll.setWidget(self.container)
        root.addWidget(scroll, 1)

        self.refresh()

    def refresh(self) -> None:
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for g in self.repo.get_all_gestures():
            card = GlassCard()
            row = QHBoxLayout(card)
            row.setContentsMargins(16, 12, 16, 12)
            row.setSpacing(14)

            info_col = QVBoxLayout()
            name_lbl = QLabel(g.name)
            name_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #00D4FF;")
            desc_lbl = QLabel(g.description)
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("color: #9BA3B4; font-size: 12px;")
            info_col.addWidget(name_lbl)
            info_col.addWidget(desc_lbl)

            action_combo = QComboBox()
            action_combo.addItems(AVAILABLE_ACTIONS)
            if g.assigned_action in AVAILABLE_ACTIONS:
                action_combo.setCurrentText(g.assigned_action)
            action_combo.currentTextChanged.connect(
                lambda act, gid=g.id: self._update(gid, assigned_action=act)
            )

            sens_spin = QDoubleSpinBox()
            sens_spin.setRange(0.5, 2.0)
            sens_spin.setSingleStep(0.1)
            sens_spin.setValue(g.sensitivity)
            sens_spin.setPrefix("Sens: ")
            sens_spin.valueChanged.connect(
                lambda val, gid=g.id: self._update(gid, sensitivity=val)
            )

            enabled_chk = QCheckBox("Enabled")
            enabled_chk.setChecked(g.enabled)
            enabled_chk.toggled.connect(
                lambda chk, gid=g.id: self._update(gid, enabled=chk)
            )

            row.addLayout(info_col, 3)
            row.addWidget(action_combo, 1)
            row.addWidget(sens_spin)
            row.addWidget(enabled_chk)
            self.list_layout.addWidget(card)

        self.list_layout.addStretch(1)

    def _update(self, gesture_id: str, **kwargs) -> None:
        self.repo.update_gesture(gesture_id, **kwargs)
        self.gestures_updated.emit()

    def _reset_defaults(self) -> None:
        self.repo.reset_gestures_to_default()
        self.refresh()
        self.gestures_updated.emit()
