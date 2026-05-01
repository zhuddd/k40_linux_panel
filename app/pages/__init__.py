"""K40 Panel UI - Pages package."""

from app.pages.base import PageType, Page, MenuItem, UIState
from app.pages.main_menu import MainMenuPage
from app.pages.system_info import SystemInfoPage
from app.pages.process_list import ProcessListPage
from app.pages.settings import SettingsPage

__all__ = [
    'PageType', 'Page', 'MenuItem', 'UIState',
    'MainMenuPage', 'SystemInfoPage', 'ProcessListPage', 'SettingsPage',
]