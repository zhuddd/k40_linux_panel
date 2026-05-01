"""Settings page for K40 Panel."""

import curses
from app.pages.base import Page, PageType, MenuItem, draw_menu, addstr_center
from app.state import app_state


class SettingsPage(Page):
    """Settings page with screen control options."""

    def __init__(self):
        super().__init__("SETTINGS", PageType.SETTINGS)
        self.menu_items = [
            MenuItem("< Back"),
            MenuItem("Screen Off"),
            MenuItem("Screen On"),
        ]
        self.action_lines = 3

    def on_confirm(self, selected_index: int):
        if selected_index == 0:
            return (PageType.MAIN_MENU,)
        if selected_index == 1:
            from app.screen import ScreenController
            ScreenController().off()
        elif selected_index == 2:
            from app.screen import ScreenController
            ScreenController().on()
        return None


def draw(stdscr, h: int, w: int, page: SettingsPage, now: float, status_info=None, uptime=0, wifi_info=None) -> None:
    """Draw settings page.
    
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

    # Separator line after menu
    addstr_center(stdscr,menu_end_y,  "-" * (w - 4))
    menu_end_y += 1
    
    # Settings info
    info_lines = [
        "",
        "Screen Off - Turn off backlight",
        "Screen On - Turn on backlight",
    ]
    for i, line in enumerate(info_lines):
        if menu_end_y + i >= h:
            break
        addstr_center(stdscr,menu_end_y + i,  line[:w - 4])
