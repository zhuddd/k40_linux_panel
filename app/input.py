"""Input handling module for K40 panel.

Three-button input system:
- event0: Confirm (short press = confirm, long press = power off)
- event1: Down (move selection down)
- event2: Up (move selection up)
"""

import time
import select
from typing import Optional, List
from evdev import InputDevice, ecodes


class ButtonHandler:
    """Handles multi-button input events for K40 panel."""

    LONG_PRESS_THRESHOLD = 2.0  # seconds for long press (power off)

    def __init__(self):
        """Initialize button handlers for three input devices."""
        self.devices: dict = {}
        self.press_times: dict = {}

        # Map device paths to actions
        self.device_actions = {
            "/dev/input/event0": "confirm",  # Confirm button
            "/dev/input/event1": "down",      # Down button
            "/dev/input/event2": "up",         # Up button
        }

        # Try to open devices
        for path in self.device_actions.keys():
            try:
                self.devices[path] = InputDevice(path)
                self.press_times[path] = 0.0
            except Exception:
                pass  # Device not available

    def poll(self, timeout: float = 0.1) -> Optional[str]:
        """Poll for button events.

        Returns:
            "short_press" - Confirm button short press
            "long_press"  - Confirm button long press (power off)
            "down"        - Down button pressed
            "up"          - Up button pressed
            None          - No events
        """
        if not self.devices:
            return None

        # Monitor all devices
        r, _, _ = select.select(list(self.devices.values()), [], [], timeout)

        for device in r:
            path = None
            for p, d in self.devices.items():
                if d == device:
                    path = p
                    break

            if path is None:
                continue

            try:
                for event in device.read():
                    if event.type == ecodes.EV_KEY:
                        action = self.device_actions.get(path)

                        if event.value == 1:  # Key press
                            self.press_times[path] = time.time()

                        elif event.value == 0:  # Key release
                            duration = time.time() - self.press_times.get(path, 0)
                            self.press_times[path] = 0.0

                            if action == "confirm":
                                if duration >= self.LONG_PRESS_THRESHOLD:
                                    return "long_press"
                                return "short_press"
                            elif action == "down":
                                return "down"
                            elif action == "up":
                                return "up"

            except Exception:
                pass

        return None


# Backward compatibility alias
class PowerButtonHandler(ButtonHandler):
    """Legacy class for backward compatibility. Use ButtonHandler instead."""

    def __init__(self, device_path: str = "/dev/input/event0"):
        super().__init__()

    def set_last_action(self, timestamp: float) -> None:
        pass

    def get_idle_time(self) -> float:
        return 0.0