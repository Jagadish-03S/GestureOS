"""Unit tests for Windows controllers in safe_test_mode."""

from controllers.brightness_controller import BrightnessController
from controllers.keyboard_controller import KeyboardController
from controllers.media_controller import MediaController
from controllers.mouse_controller import MouseController
from controllers.volume_controller import VolumeController


def test_mouse_controller_safe_mode():
    mc = MouseController(safe_test_mode=True)
    x, y = mc.map_to_screen(0.5, 0.5)
    mc.move(x, y)
    mc.left_click()
    mc.double_click()
    mc.right_click()
    mc.start_drag()
    mc.stop_drag()
    mc.scroll_vertical(100)
    assert "left_click" in mc.action_log
    assert "double_click" in mc.action_log
    assert "right_click" in mc.action_log
    assert "start_drag" in mc.action_log
    assert "stop_drag" in mc.action_log
    assert "scroll_v:100" in mc.action_log


def test_keyboard_and_media_safe_mode():
    kc = KeyboardController(safe_test_mode=True)
    kc.switch_window()
    kc.next_slide()
    assert kc.action_log == ["hotkey:alt+tab", "press:right"]

    med = MediaController(safe_test_mode=True)
    med.play_pause()
    med.next_track()
    med.prev_track()
    assert med.action_log == ["media_play_pause", "media_next", "media_prev"]


def test_volume_and_brightness_safe_mode():
    vc = VolumeController(safe_test_mode=True)
    v1 = vc.volume_up(0.1)
    assert round(v1, 2) == 0.60
    assert vc.toggle_mute() is True

    bc = BrightnessController(safe_test_mode=True)
    ok, msg = bc.change_brightness(10)
    assert ok is True
    assert "80%" in msg
