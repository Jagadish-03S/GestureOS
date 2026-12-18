"""Unit tests for gesture classification and state machine."""

from core.gesture_classifier import GestureClassifier
from core.gesture_state import GestureStateMachine


def _base_landmarks():
    # 21 landmarks initialized at neutral positions
    lms = [(0.5, 0.5, 0.0) for _ in range(21)]
    lms[0] = (0.5, 0.8, 0.0)  # wrist
    # Thumb
    lms[2] = (0.45, 0.7, 0.0)
    lms[3] = (0.43, 0.65, 0.0)
    lms[4] = (0.44, 0.62, 0.0)  # closed by default for Right
    # Index, Middle, Ring, Pinky curled (tip y > pip y)
    for mcp, pip, tip in [(5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20)]:
        lms[mcp] = (0.5, 0.6, 0.0)
        lms[pip] = (0.5, 0.5, 0.0)
        lms[tip] = (0.5, 0.55, 0.0)
    return lms


def test_index_pointing():
    clf = GestureClassifier()
    lms = _base_landmarks()
    lms[8] = (0.5, 0.3, 0.0)  # index extended
    res = clf.classify(lms, "Right")
    assert res.gesture_id == "index_point"


def test_pinch_detection():
    clf = GestureClassifier(pinch_threshold=0.05)
    lms = _base_landmarks()
    lms[4] = (0.5, 0.31, 0.0)
    lms[8] = (0.5, 0.30, 0.0)
    res = clf.classify(lms, "Right")
    assert res.is_pinching is True
    assert res.gesture_id == "pinch_click"


def test_open_palm_and_closed_fist():
    clf = GestureClassifier()
    lms = _base_landmarks()
    # Closed fist
    res_fist = clf.classify(lms, "Right")
    assert res_fist.gesture_id == "closed_fist"

    # Open palm
    lms[4] = (0.35, 0.6, 0.0)  # thumb open
    for tip in (8, 12, 16, 20):
        lms[tip] = (0.5, 0.3, 0.0)
    res_palm = clf.classify(lms, "Right")
    assert res_palm.gesture_id == "open_palm"


def test_state_machine_click_drag_double_click():
    sm = GestureStateMachine(drag_hold_ms=300, double_pinch_ms=400, stability_frames=2)
    # Single click
    assert sm.update_pinch(True, now=1.0) == []
    assert sm.update_pinch(False, now=1.1) == []
    assert sm.update_pinch(False, now=1.6) == ["left_click"]

    # Double click
    assert sm.update_pinch(True, now=2.0) == []
    assert sm.update_pinch(False, now=2.1) == []
    assert sm.update_pinch(True, now=2.2) == []
    assert sm.update_pinch(False, now=2.3) == ["double_click"]

    # Drag and drop
    assert sm.update_pinch(True, now=3.0) == []
    assert sm.update_pinch(True, now=3.4) == ["start_drag"]
    assert sm.update_pinch(False, now=3.5) == ["stop_drag"]


def test_state_machine_cooldown():
    sm = GestureStateMachine(default_cooldown_ms=500, stability_frames=2)
    assert sm.validate_discrete_gesture("thumb_up", now=1.0) is False
    assert sm.validate_discrete_gesture("thumb_up", now=1.05) is True
    assert sm.validate_discrete_gesture("thumb_up", now=1.2) is False
    assert sm.validate_discrete_gesture("thumb_up", now=1.7) is True
