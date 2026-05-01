"""K40 Panel UI - Main module.

Three-button input system:
- Confirm (event0): Short press = select, Long press = power off
- Down (event1): Move selection down
- Up (event2): Move selection up
"""

import curses
import locale
import psutil
import time

# Set UTF-8 encoding
locale.setlocale(locale.LC_ALL, '')

from app.pages import (
    PageType, Page, UIState,
    MainMenuPage, SystemInfoPage, ProcessListPage, SettingsPage,
)
from app.pages.base import  StatusBar, draw_status_bar
from app.state import app_state

# Config
IDLE_TIMEOUT = 180  # seconds to auto screen off
FAST_REFRESH_INTERVAL = 0.1  # seconds for main menu, system info (faster)
NORMAL_REFRESH_INTERVAL = 0.3  # seconds for process list (normal speed)


def draw(stdscr) -> None:
    """Main UI rendering loop."""
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    # Warm up CPU
    psutil.cpu_percent(percpu=True)

    # Pages
    pages = {
        PageType.MAIN_MENU: MainMenuPage(),
        PageType.SYSTEM_INFO: SystemInfoPage(),
        PageType.PROCESS_LIST: ProcessListPage(),
        PageType.SETTINGS: SettingsPage(),
    }
    page_stack = [PageType.MAIN_MENU]

    def get_current_page() -> Page:
        return pages[page_stack[-1]]

    def switch_page(target: PageType):
        page_stack.append(target)
        app_state.selected_index = 0

    status_bar = StatusBar()
    app_state.reset()  # Initialize global state

    # Handlers
    from app.input import ButtonHandler
    button_handler = ButtonHandler()
    from app.screen import ScreenController, poweroff
    screen = ScreenController()

    while True:
        now = time.time()
        h, w = stdscr.getmaxyx()

        # Input handling for three buttons
        action = button_handler.poll(timeout=0.1)

        if action == "long_press":
            poweroff()
            return
        elif action == "short_press":
            app_state.last_action = now
            if not app_state.screen_is_on:
                screen.on()
                app_state.screen_is_on = True
                stdscr.clear()
                stdscr.refresh()
                continue
            # Confirm current selection immediately
            if app_state.selected_index >= 0:
                result = get_current_page().on_confirm(app_state.selected_index)
                if result:
                    switch_page(result[0])
        elif action == "down":
            app_state.last_action = now
            if not app_state.screen_is_on:
                screen.on()
                app_state.screen_is_on = True
                stdscr.clear()
                stdscr.refresh()
                continue
            current_page = get_current_page()
            total_items = current_page.get_total_items()
            if total_items > 0:
                if app_state.selected_index < 0:
                    app_state.selected_index = 0
                else:
                    app_state.selected_index = (app_state.selected_index + 1) % total_items
                app_state.select_start = now
        elif action == "up":
            app_state.last_action = now
            if not app_state.screen_is_on:
                screen.on()
                app_state.screen_is_on = True
                stdscr.clear()
                stdscr.refresh()
                continue
            current_page = get_current_page()
            total_items = current_page.get_total_items()
            if total_items > 0:
                if app_state.selected_index < 0:
                    app_state.selected_index = total_items - 1
                else:
                    app_state.selected_index = (app_state.selected_index - 1) % total_items
                app_state.select_start = now

        # Screen off - pause rendering to save resources
        if not app_state.screen_is_on:
            time.sleep(0.2)
            continue

        # Render - dynamic refresh rate based on page type
        current_page = get_current_page()
        if current_page.page_type == PageType.PROCESS_LIST:
            refresh_interval = NORMAL_REFRESH_INTERVAL
        else:
            refresh_interval = FAST_REFRESH_INTERVAL

        if now - app_state.last_refresh > refresh_interval:
            status_info = status_bar.get_info()
            wifi_info = status_bar.get_wifi_info()
            boot_time = psutil.boot_time()
            uptime = now - boot_time

            stdscr.erase()
            draw_status_bar(stdscr, status_info, uptime, IDLE_TIMEOUT, app_state.last_action, now, wifi_info)
            _draw_page(stdscr, h, w, current_page, now, status_info, uptime, wifi_info)
            stdscr.refresh()
            app_state.last_refresh = now

        # Auto off
        if app_state.screen_is_on and (time.time() - app_state.last_action > IDLE_TIMEOUT):
            screen.off()
            app_state.screen_is_on = False


def _draw_page(stdscr, h: int, w: int, page: Page, now: float, status_info: dict = None, uptime: float = 0, wifi_info: dict = None) -> None:
    """Draw page based on type."""
    from app.pages.main_menu import draw as draw_main_menu
    from app.pages.system_info import draw as draw_system_info
    from app.pages.process_list import draw as draw_process_list
    from app.pages.settings import draw as draw_settings

    dispatch = {
        PageType.MAIN_MENU: draw_main_menu,
        PageType.SYSTEM_INFO: draw_system_info,
        PageType.PROCESS_LIST: draw_process_list,
        PageType.SETTINGS: draw_settings,
    }
    dispatch.get(page.page_type, lambda *_: None)(stdscr, h, w, page, now, status_info, uptime, wifi_info)
