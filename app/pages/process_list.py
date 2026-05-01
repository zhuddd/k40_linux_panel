"""Process List page for K40 Panel."""

import curses
import time
import psutil
from typing import List, Tuple
from app.pages.base import Page, PageType, MenuItem, draw_menu, addstr_center
from app.state import app_state


class ProcessListPage(Page):
    """Process list display page."""

    def __init__(self):
        super().__init__("PROCESSES", PageType.PROCESS_LIST)
        self.menu_items = [
            MenuItem("< Back"),
            MenuItem("< Prev"),
            MenuItem("Next >"),
        ]
        self.action_lines = 3
        self._cached_procs: List[Tuple[float, float, psutil.Process]] = []
        self._last_update = 0.0
        self._page_index = 0  # Current page index

    def get_total_items(self) -> int:
        """Return menu items count only (Back, Prev, Next)."""
        return len(self.menu_items)

    def get_page_size(self, h: int) -> int:
        """Calculate page size based on screen height."""
        # Reserve lines: title(1) + menu(3) + separator(1) + content starts at line 5
        return max(5, h - 14)

    def get_processes(self, force: bool = False) -> List[Tuple[float, float, psutil.Process]]:
        now = time.time()
        if force or now - self._last_update > 2.5:
            procs = []
            for p in psutil.process_iter(attrs=["pid", "name"]):
                try:
                    procs.append((p.cpu_percent(None), p.memory_percent(), p))
                except Exception:
                    pass
            procs.sort(reverse=True, key=lambda x: x[0])
            self._cached_procs = procs
            self._last_update = now
            # Note: Do NOT reset _page_index here to preserve user's scroll position
        return self._cached_procs

    def on_confirm(self, selected_index: int):
        procs = self._cached_procs
        if selected_index == 0:
            return (PageType.MAIN_MENU,)
        elif selected_index == 1:  # Prev
            self._page_index = max(0, self._page_index - 1)
        elif selected_index == 2:  # Next
            self._page_index = self._page_index + 1
        return None


def draw(stdscr, h: int, w: int, page: ProcessListPage, now: float, status_info=None, uptime=0, wifi_info=None) -> None:
    """Draw process list page.
    
    Layout: StatusBar(0-1) -> Title(3) -> ActionButtons(4-6) -> Content(7+)
    """
    # Title at line 3
    title = f"=== {page.title} ==="
    addstr_center(stdscr, 3, title, curses.A_BOLD)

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

    # Stats line after menu
    addstr_center(stdscr, menu_end_y, "-" * (w - 4))
    menu_end_y += 1

    procs = page.get_processes()
    page_size = page.get_page_size(h)
    total_procs = len(procs)
    total_pages = (total_procs + page_size - 1) // page_size if total_procs > 0 else 1

    # Stats
    if status_info:
        total_cpu = sum(p[0] for p in procs)
        total_mem = sum(p[1] for p in procs)
        addstr_center(stdscr, menu_end_y,
                      f"Procs: {total_procs}  Total CPU: {total_cpu:.1f}%  Total MEM: {total_mem:.1f}%")
        menu_end_y += 1

    # Table header
    header = "|-----|--------------------------|--------|--------|"
    addstr_center(stdscr, menu_end_y, header)
    menu_end_y += 1
    addstr_center(stdscr, menu_end_y, "| PID | Process Name             |  CPU%  |  MEM%  |")
    menu_end_y += 1
    addstr_center(stdscr, menu_end_y, header)
    menu_end_y += 1

    # Ensure page index is valid
    page._page_index = min(page._page_index, max(0, total_pages - 1))

    # Calculate current page
    start_idx = page._page_index * page_size
    end_idx = min(start_idx + page_size, len(procs))

    # Process list content
    for i in range(start_idx, end_idx):
        cpu, mem, p = procs[i]
        try:
            pid = p.pid
            name = p.name()[:24]
            cpu_str = f"{cpu:6.1f}"
            mem_str = f"{mem:6.1f}"
            line = f"|{pid:^5}| {name:<24} | {cpu_str:^} | {mem_str:^} |"
            addstr_center(stdscr, menu_end_y, line)
            menu_end_y += 1
        except Exception:
            pass

    # Page info at bottom
    addstr_center(stdscr, menu_end_y, header)
    pag_str = f"Page {page._page_index + 1}/{total_pages} ({page_size} per page)"
    addstr_center(stdscr, menu_end_y + 1, pag_str)
