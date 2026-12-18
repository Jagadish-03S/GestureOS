"""Unit tests for SQLite database and repository."""

from database.database import DatabaseManager
from database.repository import GestureRepository


def test_database_seed_and_crud():
    db = DatabaseManager(":memory:")
    db.init_db()
    repo = GestureRepository(db)
    repo.seed_defaults()

    gestures = repo.get_all_gestures()
    assert len(gestures) >= 10

    assert repo.update_gesture("thumb_up", enabled=False) is True
    updated = [g for g in repo.get_all_gestures() if g.id == "thumb_up"][0]
    assert updated.enabled is False

    repo.log_activity("Thumb Up", "volume_up", confidence=95.0, mode="Media Mode")
    logs = repo.get_recent_activity(10)
    assert len(logs) == 1
    assert logs[0].action_executed == "volume_up"

    repo.clear_activity()
    assert len(repo.get_recent_activity(10)) == 0
    db.close()
