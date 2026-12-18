"""Activity History page displaying recent gestures and executed actions."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database.repository import GestureRepository


class HistoryPage(QWidget):
    """Displays recent gesture recognition and action execution history."""

    def __init__(self, repo: GestureRepository, parent=None) -> None:
        super().__init__(parent)
        self.repo = repo

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(14)

        header_row = QHBoxLayout()
        header = QLabel("Activity History")
        header.setObjectName("PageHeader")

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("SecondaryButton")
        refresh_btn.clicked.connect(self.refresh)

        clear_btn = QPushButton("Clear History")
        clear_btn.setObjectName("DangerButton")
        clear_btn.clicked.connect(self._clear)

        header_row.addWidget(header)
        header_row.addStretch(1)
        header_row.addWidget(refresh_btn)
        header_row.addWidget(clear_btn)
        root.addLayout(header_row)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Timestamp", "Gesture", "Action", "Confidence", "Mode"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table, 1)

        self.refresh()

    def refresh(self) -> None:
        logs = self.repo.get_recent_activity(100)
        self.table.setRowCount(len(logs))
        for row_idx, log in enumerate(logs):
            ts = log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if log.timestamp else "-"
            self.table.setItem(row_idx, 0, QTableWidgetItem(ts))
            self.table.setItem(row_idx, 1, QTableWidgetItem(log.gesture_name))
            self.table.setItem(row_idx, 2, QTableWidgetItem(log.action_executed))
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"{log.confidence:.1f}%"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(log.mode))

    def _clear(self) -> None:
        self.repo.clear_activity()
        self.refresh()
