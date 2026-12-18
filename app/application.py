"""Application bootstrap, splash screen, and lifecycle management."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QSplashScreen

from config.settings import APP_NAME, APP_TAGLINE, APP_VERSION, AppSettings
from database.database import DatabaseManager
from database.repository import GestureRepository
from ui.main_window import MainWindow
from utils.logger import logger


def create_splash_pixmap() -> QPixmap:
    """Generate a sleek futuristic splash screen pixmap."""
    pixmap = QPixmap(520, 300)
    pixmap.fill(QColor("#0D1017"))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    painter.setPen(QColor("#00D4FF"))
    font = painter.font()
    font.setPointSize(28)
    font.setBold(True)
    painter.setFont(font)
    painter.drawText(pixmap.rect().adjusted(0, -30, 0, 0), Qt.AlignCenter, APP_NAME)

    painter.setPen(QColor("#A78BFA"))
    font.setPointSize(11)
    font.setBold(False)
    painter.setFont(font)
    painter.drawText(
        pixmap.rect().adjusted(0, 45, 0, 0),
        Qt.AlignCenter,
        f"{APP_TAGLINE}  •  v{APP_VERSION}",
    )
    painter.end()
    return pixmap


def run_app() -> int:
    """Initialize GestureOS and start the Qt event loop."""
    logger.info("Starting %s v%s", APP_NAME, APP_VERSION)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    splash = QSplashScreen(create_splash_pixmap())
    splash.show()
    app.processEvents()

    settings = AppSettings.load()
    db = DatabaseManager()
    db.init_db()
    repo = GestureRepository(db)
    repo.seed_defaults()

    window = MainWindow(settings, repo)

    def show_main() -> None:
        splash.finish(window)
        if settings.start_minimized:
            window.showMinimized()
        else:
            window.show()

    QTimer.singleShot(900, show_main)
    return app.exec()
