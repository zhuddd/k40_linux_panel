"""System Info page for K40 Panel."""

import curses
import time
import psutil
from app.pages.base import Page, PageType, MenuItem, draw_progress_bar, StatusBar, draw_menu, addstr_left
from app.state import app_state
from app.system import get_ip, get_battery

STATUS_REFRESH_INTERVAL = 0.5  # seconds between status bar updates


class SystemInfoPage(Page):
    """System information display page."""

    def __init__(self):
        super().__init__("SYSTEM INFO", PageType.SYSTEM_INFO)
        self.menu_items = [MenuItem("< Back")]
        self._cached_info = {}
        self._last_update = 0.0
        self.action_lines = 1  # Only < Back button

    def get_system_info(self, force: bool = False) -> dict:
        now = time.time()
        if force or now - self._last_update > STATUS_REFRESH_INTERVAL:
            boot_time = psutil.boot_time()
            self._cached_info = {
                'cpu_per': psutil.cpu_percent(percpu=True),
                'cpu_freq': psutil.cpu_freq(),
                'cpu_count': psutil.cpu_count(),
                'mem': psutil.virtual_memory(),
                'disk': psutil.disk_usage("/"),
                'disk_io': psutil.disk_io_counters(),
                'net_io': psutil.net_io_counters(),
                'uptime': now - boot_time,
                'ip': get_ip(),
                'battery': get_battery(),
            }
            self._last_update = now
        return self._cached_info

    def on_confirm(self, selected_index: int):
        if selected_index == 0:
            return (PageType.MAIN_MENU,)
        return None


def draw(stdscr, h: int, w: int, page: SystemInfoPage, now: float, status_info=None, uptime=0, wifi_info=None) -> None:
    """Draw system info page.
    
    Layout: StatusBar(0-1) -> Title(3) -> ActionButtons(4-6) -> Content(7+)
    """
    info = page.get_system_info()

    # Title at line 3
    title = f"=== {page.title} ==="
    addstr_left(stdscr, 3, title, curses.A_BOLD)

    # Action buttons at lines 4-6
    action_lines = page.get_action_lines()
    scroll_offset = page.get_scroll_offset()
    menu_end_y = draw_menu(
        stdscr,
        page.get_menu_items(),
        app_state.selected_index,
        w,
        start_y=4,
        visible_lines=action_lines,
        scroll_offset=scroll_offset
    )

    # Separator line after menu
    addstr_left(stdscr, menu_end_y, "-" * (w - 4))

    # Layout: Content starts after menu
    current_y = menu_end_y + 1

    # Uptime display
    uptime_str = StatusBar.format_uptime(info.get('uptime', 0) or uptime)
    addstr_left(stdscr, current_y, f"UPTIME: {uptime_str}")
    current_y += 1

    # CPU section
    cpu_freq = info.get('cpu_freq')
    addstr_left(stdscr, current_y, "[CPU]", curses.A_BOLD)
    current_y += 1
    addstr_left(stdscr, current_y, f"Freq: {cpu_freq.current:.0f}MHz" if cpu_freq else "Freq: N/A")
    current_y += 1

    # CPU cores (vertical layout - one per line)
    cpu_per = info.get('cpu_per', [])
    if cpu_per:
        for idx, cpu in enumerate(cpu_per[:12]):  # Limit to 12 cores to prevent overlap
            if current_y >= h - 10:
                break
            addstr_left(stdscr, current_y, f"Core {idx:2d}: {draw_progress_bar(cpu, width=15)} {cpu:5.1f}%")
            current_y += 1

    # Skip line between sections
    current_y += 1

    # Memory
    mem = info.get('mem')
    if mem:
        if current_y >= h - 8:
            current_y = h - 8
        addstr_left(stdscr, current_y, "[MEMORY]", curses.A_BOLD)
        current_y += 1
        addstr_left(stdscr, current_y, f"[{draw_progress_bar(mem.percent, width=15)}] {mem.percent:.1f}%")
        current_y += 1

    # Disk
    disk = info.get('disk')
    if disk:
        if current_y >= h - 6:
            current_y = h - 6
        addstr_left(stdscr, current_y, "[DISK]", curses.A_BOLD)
        current_y += 1
        addstr_left(stdscr, current_y, f"[{draw_progress_bar(disk.percent, width=15)}] {disk.percent:.1f}%")
        current_y += 1

    # Network
    net = info.get('net_io')
    if net:
        if current_y >= h - 4:
            current_y = h - 4
        from app.pages.base import format_bytes
        addstr_left(stdscr, current_y, "[NETWORK]", curses.A_BOLD)
        current_y += 1
        addstr_left(stdscr, current_y,
                      f"TX: {format_bytes(net.bytes_sent):>8s}  RX: {format_bytes(net.bytes_recv):>8s}")
