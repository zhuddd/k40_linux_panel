"""Base classes and shared types for K40 Panel UI."""

import curses
import psutil
import time
from typing import List, Tuple, Callable, Optional, Dict
from enum import Enum

# Config
CONFIRM_TIMEOUT = 2.0  # seconds to confirm selection
STATUS_REFRESH_INTERVAL = 0.5  # seconds between status bar updates


# ================= Page Type Enum =================
class PageType(Enum):
    MAIN_MENU = "main_menu"
    SYSTEM_INFO = "system_info"
    PROCESS_LIST = "process_list"
    SETTINGS = "settings"


# ================= Menu Item =================
class MenuItem:
    """Menu item with label and optional navigation/action."""
    
    def __init__(self, label: str, action: Optional[Callable] = None, page: Optional[PageType] = None):
        self.label = label
        self.action = action
        self.page = page


# ================= Base Page =================
class Page:
    """Base class for all pages."""
    
    # Default number of action buttons to display
    DEFAULT_ACTION_LINES = 3
    
    def __init__(self, title: str, page_type: PageType):
        self.title = title
        self.page_type = page_type
        self.menu_items: List[MenuItem] = []
        self.action_lines: int = self.DEFAULT_ACTION_LINES  # Number of visible action button lines
        self._scroll_offset: int = 0  # Scroll offset for action buttons

    def get_menu_items(self) -> List[MenuItem]:
        return self.menu_items

    def get_total_items(self) -> int:
        """Get total selectable items. Override in subclasses if needed."""
        return len(self.menu_items)

    def get_action_lines(self) -> int:
        """Get number of visible action button lines."""
        return self.action_lines

    def get_scroll_offset(self) -> int:
        """Get current scroll offset."""
        return self._scroll_offset

    def set_scroll_offset(self, offset: int) -> None:
        """Set scroll offset with bounds checking."""
        max_offset = max(0, len(self.menu_items) - self.action_lines)
        self._scroll_offset = max(0, min(offset, max_offset))

    def scroll_down(self) -> None:
        """Scroll action buttons down."""
        self.set_scroll_offset(self._scroll_offset + 1)

    def scroll_up(self) -> None:
        """Scroll action buttons up."""
        self.set_scroll_offset(self._scroll_offset - 1)

    def on_confirm(self, selected_index: int) -> Optional[Tuple[PageType, ...]]:
        """Handle menu selection. Return target page to switch, or None to stay."""
        return None


# ================= UI State =================
class UIState:
    """UI state management."""
    
    def __init__(self):
        self.selected_index = 0  # -1 = idle
        self.select_start = 0.0
        self.last_refresh = 0.0

    def reset_selection(self):
        """Reset to idle state."""
        self.selected_index = 0
        self.select_start = time.time()

    def start_selection(self, now: float):
        """Start or move selection."""
        self.select_start = now


# ================= Helper Functions =================
def addstr_left(stdscr, y: int, text: str, attr: int = 0) -> None:
    """Draw text left-aligned at position."""
    _, w = stdscr.getmaxyx()
    stdscr.addstr(y, 0, text[:w], attr)


def addstr_center(stdscr, y: int, text: str, attr: int = 0) -> None:
    """Draw text centered at row."""
    _, w = stdscr.getmaxyx()
    x = max(0, (w - len(text)) // 2)
    stdscr.addstr(y, x, text[:w - x], attr)


def addstr_right(stdscr, y: int, text: str, attr: int = 0) -> None:
    """Draw text right-aligned at row."""
    _, w = stdscr.getmaxyx()
    x = max(0, w - len(text))
    stdscr.addstr(y, x, text[:w - x], attr)


def draw_menu(stdscr, menu_items: List[MenuItem], selected: int, w: int, start_y: int = 0, visible_lines: int = None, scroll_offset: int = 0) -> int:
    """Draw menu items with selection highlight (no empty lines between items).
    
    Args:
        stdscr: Curses window
        menu_items: List of menu items
        selected: Currently selected index
        w: Screen width
        start_y: Starting Y position
        visible_lines: Number of visible lines (None = all items)
        scroll_offset: Scroll offset for navigation
    
    Returns:
        The Y position after the last drawn menu item
    """
    if not menu_items:
        return start_y
    
    # Determine visible range
    if visible_lines is None:
        visible_lines = len(menu_items)
    
    total_items = len(menu_items)
    
    # Calculate max scroll offset
    max_offset = max(0, total_items - visible_lines)
    
    # Auto-scroll logic: keep selected item visible, scroll when hitting boundaries
    if total_items > visible_lines:
        if selected < scroll_offset:
            # Selected item is above visible area, scroll up
            scroll_offset = selected
        elif selected >= scroll_offset + visible_lines:
            # Selected item is below visible area, scroll down
            scroll_offset = selected - visible_lines + 1
        # Clamp scroll offset
        scroll_offset = max(0, min(scroll_offset, max_offset))
    else:
        scroll_offset = 0
    
    # Calculate which items to show
    start_idx = scroll_offset
    end_idx = min(start_idx + visible_lines, total_items)
    
    # Normalize selected index within visible range
    visible_selected = selected - scroll_offset
    
    current_y = start_y
    for i in range(start_idx, end_idx):
        item = menu_items[i]
        is_selected = (i == selected)
        marker = ">>" if is_selected else "  "
        label = f"{marker} {item.label}"

        if is_selected:
            addstr_left(stdscr, current_y, label, curses.A_REVERSE | curses.A_BOLD)
        else:
            addstr_left(stdscr, current_y, label)
        current_y += 1
    
    # Draw scroll indicator if needed
    if total_items > visible_lines:
        indicator = ""
        if scroll_offset > 0:
            indicator += "^"
        else:
            indicator += " "
        if scroll_offset < max_offset:
            indicator += "v"
        else:
            indicator += " "
        addstr_right(stdscr,start_y, indicator, curses.A_BOLD)
    
    return current_y


def draw_progress_bar(value: float, max_value: float = 100.0, width: int = 15) -> str:
    """Draw ASCII progress bar with configurable width."""
    ratio = min(value / max_value, 1.0)
    filled = int(ratio * width)
    return "#" * filled + "." * (width - filled)


def format_bytes(bytes_value: float) -> str:
    """Format bytes with adaptive unit (B, KB, MB, GB)."""
    if bytes_value < 1024:
        return f"{bytes_value:.0f}B"
    elif bytes_value < 1024 * 1024:
        return f"{bytes_value/1024:.1f}KB"
    elif bytes_value < 1024 * 1024 * 1024:
        return f"{bytes_value/1024/1024:.1f}MB"
    else:
        return f"{bytes_value/1024/1024/1024:.2f}GB"


# ================= Status Bar =================
WIFI_REFRESH_INTERVAL = 5.0  # seconds between WiFi updates


class StatusBar:
    """Status bar displaying system info at the top of every page."""
    
    def __init__(self):
        self._cached_info = {}
        self._last_update = 0.0
        self._wifi_cache = {'signal': 'N/A', 'ssid': '', 'last_update': 0.0}

    def get_info(self, force: bool = False) -> dict:
        """Get cached system info, refresh every STATUS_REFRESH_INTERVAL seconds."""
        now = time.time()
        if force or now - self._last_update > STATUS_REFRESH_INTERVAL:
            self._cached_info = {
                'cpu': psutil.cpu_percent(),
                'mem': psutil.virtual_memory().percent,
                'disk': psutil.disk_usage('/').percent,
                'ip': self._get_ip(),
                'battery': self._get_battery(),
            }
            self._last_update = now
        return self._cached_info

    def get_wifi_info(self, force: bool = False) -> dict:
        """Get cached WiFi info, refresh every WIFI_REFRESH_INTERVAL seconds."""
        now = time.time()
        if force or now - self._wifi_cache.get('last_update', 0) > WIFI_REFRESH_INTERVAL:
            wifi_signal, wifi_ssid = self._get_wifi()
            self._wifi_cache = {'signal': wifi_signal, 'ssid': wifi_ssid, 'last_update': now}
        return self._wifi_cache

    @staticmethod
    def _get_ip() -> str:
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "N/A"

    @staticmethod
    def _get_battery() -> str:
        try:
            battery = psutil.sensors_battery()
            if battery:
                # battery.percent is already an integer (0-100), display as-is
                return f"{battery.percent}%"
            return "N/A"
        except Exception:
            return "N/A"

    @staticmethod
    def _get_wifi() -> Tuple[str, str]:
        """Get WiFi signal strength and SSID."""
        try:
            # Try using iwconfig on Linux
            import subprocess
            result = subprocess.run(['iwconfig', 'wlan0'], capture_output=True, text=True, timeout=2)
            output = result.stdout
            # Parse signal level from iwconfig output
            # Typical format: "Signal level=-XX dBm"
            import re
            sig_match = re.search(r'Signal level[=\s:]+(-?\d+)\s*dBm', output)
            if sig_match:
                dbm = int(sig_match.group(1))
                # Convert dBm to percentage (rough approximation)
                # -100 dBm = 0%, -30 dBm = 100%
                signal = max(0, min(100, int((dbm + 100) * 100 / 70)))
                return f"{signal}%", ""
            # Try nmcli on Linux
            result = subprocess.run(['nmcli', '-t', '-f', 'ACTIVE,SSID,SIGNAL', 'dev', 'wifi'], 
                                   capture_output=True, text=True, timeout=2)
            for line in result.stdout.splitlines():
                parts = line.split(':')
                if len(parts) >= 3 and parts[0] == 'yes':
                    ssid = parts[1]
                    signal = parts[2]
                    return f"{signal}%", ssid
        except Exception:
            pass
        try:
            # Try NetworkManager on Linux
            import subprocess
            result = subprocess.run(['nmcli', '-t', '-f', 'SSID,SIGNAL', 'dev', 'wifi'], 
                                   capture_output=True, text=True, timeout=2)
            for line in result.stdout.splitlines():
                parts = line.split(':')
                if len(parts) >= 2:
                    return f"{parts[1]}%", parts[0] if parts[0] else ""
        except Exception:
            pass
        return "N/A", ""

    @staticmethod
    def format_uptime(seconds: float) -> str:
        """Format uptime with days, hours, minutes, and seconds."""
        total_seconds = int(seconds)
        d = total_seconds // 86400
        h = (total_seconds % 86400) // 3600
        m = (total_seconds % 3600) // 60
        s = total_seconds % 60
        if d > 0:
            return f"{d}d {h}h {m}m {s}s"
        elif h > 0:
            return f"{h}h {m}m {s}s"
        else:
            return f"{m}m {s}s"

def format_status_bar(text: list[str], width: int) -> str:
    """Fill text with spaces to reach given width."""
    str_len = len("".join(text))
    skip= round((width-str_len)/(len(text)+1))
    t=" " * int(skip)
    return t+t.join(text)+t

def draw_status_bar(stdscr, info: dict, uptime: float, idle_timeout: int, last_action: float, now: float, wifi_info: Dict = None) -> None:
    """Draw status bar at top of screen with system info and screen-off countdown.
    
    Layout:
    Line 0: CPU   MEM   OFF   IP              W    BAT
    Line 1: 10.0  5.1   180   192.168.1.100  75   80
    
    Note: Column 0 is obscured, start from column 1.
    """
    h, w = stdscr.getmaxyx()
    
    # Calculate remaining time before screen off
    remaining = idle_timeout - (now - last_action)
    countdown = f"{int(remaining)}" if remaining > 0 else "0"
    
    # Get WiFi info
    wifi = wifi_info if wifi_info else {'signal': 'N/A', 'ssid': ''}
    wifi_signal = wifi.get('signal', 'N/A')
    
    # Fixed-width format for each field (prevents jitter)
    # Column widths: CPU=5, MEM=5, OFF=4, IP=15, W=3, BAT=4
    cpu = f"{info.get('cpu', 0):^5.1f}"
    mem = f"{info.get('mem', 0):^5.1f}"
    off = f"{countdown:^3}"
    ip = f"{info.get('ip', 'N/A'):^15}"
    wifi = f"{wifi_signal:^4}"
    bat = f"{info.get('battery', 'N/A'):^3}"

    bar_len = int((w - 1)/2)
    # Title row - fixed width labels aligned with data
    title_row_l=format_status_bar([f"{'IP':^15}", f"{'W':^4}"],bar_len)
    title_row_r=format_status_bar([f"{'OFF':^3}", f"{'CPU':^5}", f"{'MEM':^5}", f"{'BAT':^3}"],bar_len)
    title_row = f"{title_row_l} {title_row_r}"
    
    # Data row - fixed width values
    data_row_l=format_status_bar([ip, wifi],bar_len)
    data_row_r=format_status_bar([off, cpu, mem, bat],bar_len)
    data_row = f"{data_row_l} {data_row_r}"
    
    # Draw title row (line 0) - dim style, start from column 1
    addstr_center(stdscr,0,  " " * w)
    addstr_center(stdscr,0,  title_row, curses.A_DIM)
    
    # Draw data row (line 1) - reverse style, start from column 1
    addstr_center(stdscr,1, " " * w, curses.A_REVERSE)
    addstr_center(stdscr,1,  data_row, curses.A_REVERSE)