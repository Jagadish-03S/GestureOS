"""About and Help page for GestureOS."""

from __future__ import annotations

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from config.settings import APP_NAME, APP_TAGLINE, APP_VERSION
from ui.widgets.cards import GlassCard
from utils.system_info import get_system_summary


class AboutPage(QWidget):
    """Displays version, system requirements, shortcuts, and troubleshooting."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        header = QLabel(f"About {APP_NAME}")
        header.setObjectName("PageHeader")
        root.addWidget(header)

        sys_info = get_system_summary()

        info_card = GlassCard()
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(20, 18, 20, 18)
        info_layout.setSpacing(8)
        info_layout.addWidget(
            QLabel(
                f"<b>{APP_NAME} v{APP_VERSION}</b> — {APP_TAGLINE}<br><br>"
                f"<b>OS:</b> {sys_info['os']} ({sys_info['machine']})<br>"
                f"<b>Python:</b> {sys_info['python']} | <b>CPU Cores:</b> {sys_info['cpu_count']}<br><br>"
                "<b>Privacy Guarantee:</b> All webcam frames are processed 100% locally. "
                "No video or personal data is recorded or uploaded."
            )
        )
        root.addWidget(info_card)

        help_card = GlassCard()
        help_layout = QVBoxLayout(help_card)
        help_layout.setContentsMargins(20, 18, 20, 18)
        help_layout.setSpacing(8)
        help_layout.addWidget(
            QLabel(
                "<b>Quick Troubleshooting & Tips</b><br>"
                "• Ensure your webcam is not in use by another application.<br>"
                "• Use even front lighting for best 21-landmark detection.<br>"
                "• Show <b>Closed Fist</b> to pause recognition, or <b>Open Palm</b> to resume.<br>"
                "• Use the red <b>Emergency Stop</b> button in the top bar to immediately release mouse buttons and stop tracking."
            )
        )
        root.addWidget(help_card)
        root.addStretch(1)
