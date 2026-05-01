# K40 System Panel

基于 curses 的 TUI 系统监控面板，专为 K40 设备设计。

## 功能特性

- **系统信息监控**：实时显示 CPU、内存、网络等系统状态
- **进程管理**：查看和管理系统进程列表
- **设置页面**：配置面板参数
- **三按键交互**：支持确认、上、下三个按键操作
- **电源管理**：长时间无操作自动关闭屏幕，长按确认键关机

## 界面布局

```
┌─────────────────────────┐
│  Status Bar (WiFi/CPU)  │  ← 顶部状态栏
├─────────────────────────┤
│                         │
│     === TITLE ===       │  ← 标题行 (line 3)
│                         │
│    ▸ Menu Item 1         │  ← 菜单项 (lines 4-6)
│      Menu Item 2         │
│      Menu Item 3         │
│    ─────────────        │  ← 分隔线
│                         │
│     Page Content        │  ← 页面内容
│                         │
└─────────────────────────┘
```

## 依赖

- Python 3.12+
- psutil >= 7.2.2

## 安装运行

```bash
# 安装依赖
pip install -e .

# 运行
python main.py
```

## 按键操作

| 按键 | 功能 |
|------|------|
| 确认 (短按) | 确认选择/进入菜单 |
| 确认 (长按) | 关机 |
| 上/下 | 上下移动选择 |

## 项目结构

```
app/
├── ui.py              # 主 UI 渲染循环
├── input.py           # 按键事件处理
├── state.py           # 全局应用状态
├── screen.py          # 屏幕电源控制
├── system.py          # 系统信息采集
├── processes.py       # 进程管理
└── pages/             # 页面模块
    ├── base.py        # 基础页面类和UI组件
    ├── main_menu.py   # 主菜单
    ├── system_info.py # 系统信息页
    ├── process_list.py # 进程列表页
    └── settings.py    # 设置页
main.py                # 应用入口
```

## 许可证

MIT License
