"""Reusable glassmorphism UI card widgets."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout


class GlassCard(QFrame):
    """Styled glassmorphism container card."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("GlassCard")


class StatCard(GlassCard):
    """Metric display card with title and dynamic value."""

    def __init__(self, title: str, initial_value: str = "-", accent: str = "#00D4FF", parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("CardTitle")

        self.value_label = QLabel(initial_value)
        self.value_label.setObjectName("CardValue")
        self.value_label.setStyleSheet(f"color: {accent}; font-size: 20px; font-weight: 700;")
        self.value_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def set_value(self, value: str, color: str | None = None) -> None:
        self.value_label.setText(value)
        if color:
            self.value_label.setStyleSheet(f"color: {color}; font-size: 20px; font-weight: 700;")
