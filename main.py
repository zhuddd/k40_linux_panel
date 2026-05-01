#!/usr/bin/env python3
"""K40 System Panel - Main entry point."""

import curses
import locale
from app.ui import draw


def main():
    """Application entry point.

    应用程序入口函数，使用 curses.wrapper 管理终端界面，
    自动处理终端的初始化和恢复。
    """
    # 设置UTF-8编码
    locale.setlocale(locale.LC_ALL, '')
    # 使用 curses.wrapper 安全地启动 UI 循环
    curses.wrapper(draw)


if __name__ == "__main__":
    main()
