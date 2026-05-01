"""Main Menu page for K40 Panel."""

import curses
from app.pages.base import Page, PageType, MenuItem, draw_menu, addstr_center
from app.state import app_state


class MainMenuPage(Page):
    """Main menu page with navigation options."""

    def __init__(self):
        super().__init__("K40 PANEL", PageType.MAIN_MENU)
        self.menu_items = [
            MenuItem("System Info", page=PageType.SYSTEM_INFO),
            MenuItem("Processes", page=PageType.PROCESS_LIST),
            MenuItem("Settings", page=PageType.SETTINGS),
        ]
        self.action_lines = 3

    def on_confirm(self, selected_index: int):
        if 0 <= selected_index < len(self.menu_items):
            item = self.menu_items[selected_index]
            if item.page:
                return (item.page,)
        return None


def draw(stdscr, h: int, w: int, page: MainMenuPage, now: float, status_info=None, uptime=0, wifi_info=None) -> None:
    """Draw main menu page.
    
    Layout: StatusBar(0-1) -> Title(3) -> ActionButtons(4-6) -> Content(7+)
    """
    # Title at line 3
    title = f"=== {page.title} ==="
    addstr_center(stdscr, 3, title, curses.A_BOLD)
    
    # Action buttons at lines 4-6 (3 lines default)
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
    addstr_center(stdscr,menu_end_y, "-" * (w - 4))
