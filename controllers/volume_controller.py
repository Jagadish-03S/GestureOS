"""Windows system volume controller using Pycaw with safe fallback."""

from __future__ import annotations

from utils.logger import logger
from utils.validators import clamp


class VolumeController:
    """Controls Windows master audio volume."""

    def __init__(self, safe_test_mode: bool = False) -> None:
        self.safe_test_mode = safe_test_mode
        self.action_log: list[str] = []
        self._endpoint = None
        self._virtual_volume = 0.5
        self._virtual_muted = False
        if not safe_test_mode:
            self._init_pycaw()

    def _init_pycaw(self) -> None:
        try:
            from ctypes import POINTER, cast
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self._endpoint = cast(interface, POINTER(IAudioEndpointVolume))
        except Exception as exc:
            logger.warning("Pycaw volume initialization failed (using fallback): %s", exc)
            self._endpoint = None

    def get_volume(self) -> float:
        if self.safe_test_mode or self._endpoint is None:
            return self._virtual_volume
        try:
            return float(self._endpoint.GetMasterVolumeLevelScalar())
        except Exception:
            return self._virtual_volume

    def change_volume(self, delta: float) -> float:
        current = self.get_volume()
        target = clamp(current + delta, 0.0, 1.0)
        if self.safe_test_mode:
            self._virtual_volume = target
            self.action_log.append(f"volume:{target:.2f}")
            return target
        if self._endpoint is not None:
            try:
                self._endpoint.SetMasterVolumeLevelScalar(target, None)
                return target
            except Exception as exc:
                logger.error("Failed to set volume: %s", exc)
        self._virtual_volume = target
        return target

    def volume_up(self, step: float = 0.06) -> float:
        return self.change_volume(step)

    def volume_down(self, step: float = 0.06) -> float:
        return self.change_volume(-step)

    def toggle_mute(self) -> bool:
        if self.safe_test_mode or self._endpoint is None:
            self._virtual_muted = not self._virtual_muted
            self.action_log.append(f"mute:{self._virtual_muted}")
            return self._virtual_muted
        try:
            muted = bool(self._endpoint.GetMute())
            self._endpoint.SetMute(int(not muted), None)
            return not muted
        except Exception as exc:
            logger.error("Failed to toggle mute: %s", exc)
            return False
