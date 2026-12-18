"""Multithreaded real-time gesture recognition and action execution engine."""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from PySide6.QtCore import QThread, Signal

from config.settings import AppSettings
from controllers.brightness_controller import BrightnessController
from controllers.keyboard_controller import KeyboardController
from controllers.media_controller import MediaController
from controllers.mouse_controller import MouseController
from controllers.volume_controller import VolumeController
from controllers.window_controller import WindowController
from core.camera import CameraManager
from core.gesture_classifier import GestureClassifier
from core.gesture_state import GestureStateMachine
from core.hand_tracker import HandTracker
from database.repository import GestureRepository
from modes.custom_mode import CustomMode
from modes.media_mode import MediaMode
from modes.mouse_mode import BaseControlMode, MouseMode
from modes.presentation_mode import PresentationMode
from modes.scroll_mode import ScrollMode
from utils.logger import logger


class GestureEngine(QThread):
    """Background worker thread for webcam capture, hand tracking, and action execution."""

    frame_ready = Signal(np.ndarray)
    telemetry_updated = Signal(dict)
    action_executed = Signal(str, str, float)
    camera_status_changed = Signal(bool, str)
    recognition_paused_changed = Signal(bool)

    def __init__(self, settings: AppSettings, repo: GestureRepository) -> None:
        super().__init__()
        self.settings = settings
        self.repo = repo

        self._running = False
        self._paused = False

        self.camera = CameraManager(
            camera_index=settings.camera_index,
            width=settings.camera_width,
            height=settings.camera_height,
            fps=settings.camera_fps,
            flip_horizontal=settings.flip_horizontal,
        )
        self.tracker = HandTracker(
            max_num_hands=settings.max_num_hands,
            detection_confidence=settings.detection_confidence,
            tracking_confidence=settings.tracking_confidence,
        )
        self.classifier = GestureClassifier(pinch_threshold=settings.pinch_threshold)
        self.state_machine = GestureStateMachine(
            drag_hold_ms=settings.drag_hold_ms,
            double_pinch_ms=settings.double_pinch_ms,
            default_cooldown_ms=settings.gesture_cooldown_ms,
        )

        # Controllers
        safe = settings.safe_test_mode
        self.mouse = MouseController(safe_test_mode=safe)
        self.keyboard = KeyboardController(safe_test_mode=safe)
        self.volume = VolumeController(safe_test_mode=safe)
        self.brightness = BrightnessController(safe_test_mode=safe)
        self.media = MediaController(safe_test_mode=safe)
        self.window = WindowController(safe_test_mode=safe)

        self._modes: dict[str, BaseControlMode] = {
            "Mouse Mode": MouseMode(),
            "Presentation Mode": PresentationMode(),
            "Media Mode": MediaMode(),
            "Scroll Mode": ScrollMode(),
            "Custom Mode": CustomMode(),
        }
        self._gesture_configs: dict[str, dict[str, Any]] = {}
        self.reload_gesture_configs()

    def reload_gesture_configs(self) -> None:
        """Load enabled/action/cooldown settings from database."""
        configs = self.repo.get_all_gestures()
        self._gesture_configs = {
            g.id: {
                "name": g.name,
                "action": g.assigned_action,
                "enabled": g.enabled,
                "sensitivity": g.sensitivity,
                "cooldown_ms": g.cooldown_ms,
            }
            for g in configs
        }

    def apply_settings(self, settings: AppSettings) -> None:
        """Apply updated settings dynamically."""
        self.settings = settings
        self.classifier.pinch_threshold = settings.pinch_threshold
        self.state_machine.drag_hold_ms = settings.drag_hold_ms
        self.state_machine.double_pinch_ms = settings.double_pinch_ms
        self.state_machine.default_cooldown_ms = settings.gesture_cooldown_ms
        safe = settings.safe_test_mode
        for ctrl in (self.mouse, self.keyboard, self.volume, self.brightness, self.media, self.window):
            ctrl.safe_test_mode = safe

    def set_paused(self, paused: bool) -> None:
        self._paused = paused
        if paused:
            self.mouse.emergency_release()
        self.recognition_paused_changed.emit(paused)

    def emergency_stop(self) -> None:
        """Immediately release held buttons and stop engine."""
        self.mouse.emergency_release()
        self.stop_engine()

    def stop_engine(self) -> None:
        self._running = False
        self.wait(2500)

    def run(self) -> None:
        if not self.camera.open():
            self.camera_status_changed.emit(False, "Camera unavailable or disconnected.")
            return

        self.camera_status_changed.emit(True, "Connected")
        self._running = True
        prev_time = time.perf_counter()
        fps = 0.0

        try:
            while self._running:
                ok, frame = self.camera.read_frame()
                if not ok or frame is None:
                    self.camera_status_changed.emit(False, "Camera frame lost.")
                    break

                now = time.perf_counter()
                dt = max(1e-4, now - prev_time)
                fps = 0.85 * fps + 0.15 * (1.0 / dt)
                prev_time = now

                hands = self.tracker.process(frame)
                roi = (
                    self.settings.roi_left,
                    self.settings.roi_top,
                    self.settings.roi_right,
                    self.settings.roi_bottom,
                )

                telemetry: dict[str, Any] = {
                    "fps": round(fps, 1),
                    "hand_detected": False,
                    "handedness": "-",
                    "gesture": "None",
                    "confidence": 0.0,
                    "cursor_x": 0,
                    "cursor_y": 0,
                    "paused": self._paused,
                    "mode": self.settings.active_mode,
                }

                if hands:
                    hand = hands[0]
                    frame = self.tracker.draw_landmarks(frame, hand, roi=roi)
                    result = self.classifier.classify(
                        hand.landmarks, hand.handedness, hand.confidence
                    )
                    telemetry["hand_detected"] = True
                    telemetry["handedness"] = hand.handedness
                    telemetry["gesture"] = result.gesture_name
                    telemetry["confidence"] = round(result.confidence * 100, 1)

                    # Cursor mapping
                    cx, cy = self.mouse.map_to_screen(
                        result.index_tip[0],
                        result.index_tip[1],
                        roi=roi,
                        sensitivity=self.settings.cursor_sensitivity,
                        smoothing=self.settings.cursor_smoothing,
                    )
                    telemetry["cursor_x"] = cx
                    telemetry["cursor_y"] = cy

                    self._handle_gesture(result, cx, cy)
                else:
                    self.mouse.emergency_release()
                    self.state_machine.reset()

                self.frame_ready.emit(frame)
                self.telemetry_updated.emit(telemetry)
        except Exception as exc:
            logger.exception("GestureEngine error: %s", exc)
        finally:
            self.mouse.emergency_release()
            self.camera.release()
            self.camera_status_changed.emit(False, "Disconnected")

    def _handle_gesture(self, result, cx: int, cy: int) -> None:
        # Always allow Open Palm to resume when paused
        if self._paused:
            if result.gesture_id == "open_palm" and self.state_machine.validate_discrete_gesture(
                "open_palm", 800
            ):
                self.set_paused(False)
                self._record_action("Open Palm", "resume_recognition", result.confidence)
            return

        cfg = self._gesture_configs.get(result.gesture_id)
        if cfg and not cfg.get("enabled", True):
            return

        mode = self._modes.get(self.settings.active_mode, self._modes["Mouse Mode"])
        default_action = cfg["action"] if cfg else result.gesture_id
        action = mode.map_gesture(result.gesture_id, default_action)

        # Continuous cursor movement
        if result.gesture_id in ("index_point", "pinch_click") and action == "move_cursor":
            self.mouse.move(cx, cy)

        # Pinch state machine (click, double-click, drag)
        pinch_events = self.state_machine.update_pinch(result.is_pinching)
        for ev in pinch_events:
            if ev == "left_click":
                if mode.name == "Media Mode":
                    self.media.play_pause()
                    self._record_action("Pinch", "media_play_pause", result.confidence)
                elif mode.name == "Presentation Mode":
                    self.keyboard.next_slide()
                    self._record_action("Pinch", "next_slide", result.confidence)
                else:
                    self.mouse.left_click()
                    self._record_action("Thumb-Index Pinch", "left_click", result.confidence)
            elif ev == "double_click":
                self.mouse.double_click()
                self._record_action("Double Pinch", "double_click", result.confidence)
            elif ev == "start_drag":
                self.mouse.start_drag()
                self._record_action("Pinch & Hold", "start_drag", result.confidence)
            elif ev == "stop_drag":
                self.mouse.stop_drag()
                self._record_action("Pinch & Hold", "stop_drag", result.confidence)

        # Continuous scroll
        if action == "scroll" and result.gesture_id in ("two_finger_scroll", "index_point"):
            dy = int(result.scroll_delta[1] * 1200 * (self.settings.scroll_speed / 40.0))
            dx = int(result.scroll_delta[0] * 1200 * (self.settings.scroll_speed / 40.0))
            if abs(dy) > 2:
                self.mouse.scroll_vertical(dy)
            if abs(dx) > 2:
                self.mouse.scroll_horizontal(dx)
            return

        # Discrete gestures
        if result.gesture_id in ("index_point", "pinch_click", "two_finger_scroll", "none"):
            return

        cooldown = cfg["cooldown_ms"] if cfg else self.settings.gesture_cooldown_ms
        if not self.state_machine.validate_discrete_gesture(result.gesture_id, cooldown):
            return

        self._execute_discrete_action(result.gesture_name, action, result.confidence)

    def _execute_discrete_action(self, gesture_name: str, action: str, confidence: float) -> None:
        if action == "right_click":
            self.mouse.right_click()
        elif action == "volume_up":
            self.volume.volume_up()
        elif action == "volume_down":
            self.volume.volume_down()
        elif action == "mute_toggle":
            self.volume.toggle_mute()
        elif action == "media_play_pause":
            self.media.play_pause()
        elif action == "media_next":
            self.media.next_track()
        elif action == "media_prev":
            self.media.prev_track()
        elif action == "next_slide":
            self.keyboard.next_slide()
        elif action == "prev_slide":
            self.keyboard.prev_slide()
        elif action == "switch_window":
            self.keyboard.switch_window()
        elif action == "minimize_window":
            self.window.minimize_active_window()
        elif action == "pause_recognition":
            self.set_paused(True)
        elif action == "resume_recognition":
            self.set_paused(False)

        self._record_action(gesture_name, action, confidence)

    def _record_action(self, gesture_name: str, action: str, confidence: float) -> None:
        self.action_executed.emit(gesture_name, action, confidence)
        if self.settings.save_activity_history:
            self.repo.log_activity(
                gesture_name=gesture_name,
                action_executed=action,
                confidence=round(confidence * 100, 1),
                mode=self.settings.active_mode,
            )
