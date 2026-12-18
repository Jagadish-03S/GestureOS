"""SQLite database initialization and session management."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config.settings import DATABASE_PATH
from database.models import Base


class DatabaseManager:
    """Manages SQLAlchemy engine and sessions."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        if db_path is None:
            db_path = DATABASE_PATH
        if str(db_path) == ":memory:":
            url = "sqlite:///:memory:"
        else:
            path = Path(db_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            url = f"sqlite:///{path}"

        self.engine = create_engine(url, echo=False, future=True)
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, expire_on_commit=False)

    def init_db(self) -> None:
        """Create all tables if they do not exist."""
        Base.metadata.create_all(bind=self.engine)

    def get_session(self) -> Session:
        """Return a new SQLAlchemy session."""
        return self.SessionLocal()

    def close(self) -> None:
        """Dispose engine connections."""
        self.engine.dispose()
