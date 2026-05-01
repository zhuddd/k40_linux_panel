"""K40 System Panel - A curses-based system monitoring application.

K40 系统面板 - 一个基于 curses 的系统监控应用程序。
用于实时监控 CPU、内存、磁盘、进程等系统资源。
"""

# 导入系统信息模块（IP 地址、电池电量）
from app.system import get_ip, get_battery
# 导入屏幕控制模块
from app.screen import ScreenController, poweroff
# 导入进程监控模块
from app.processes import update_processes
# 导入电源按键处理模块
from app.input import ButtonHandler
# 导入全局状态模块
from app.state import app_state, AppState
# 导入 UI 渲染模块
from app.ui import draw

# 定义模块公开接口
__all__ = [
    "get_ip",              # 获取 IP 地址
    "get_battery",         # 获取电池电量
    "ScreenController",    # 屏幕控制器类
    "poweroff",            # 关机函数
    "update_processes",    # 更新进程列表
    "ButtonHandler",       # 按键处理类
    "app_state",           # 全局应用状态
    "AppState",            # 应用状态类
    "draw",                # UI 渲染函数
]
