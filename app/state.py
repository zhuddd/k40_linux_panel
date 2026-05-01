"""Global application state singleton.

Provides a centralized storage for shared application state across all modules.
"""

import time


class AppState:
    """Singleton class for global application state."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance

    def _init(self):
        """Initialize default state values."""
        self.screen_is_on = True
        self.last_action = time.time()
        self.selected_index = 0
        self.select_start = 0.0
        self.last_refresh = 0.0
        # Add more shared state as needed

    def reset(self):
        """Reset to default state."""
        self._init()


# Global instance
app_state = AppState()
