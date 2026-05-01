"""System information modules for K40 panel.

K40 面板系统信息模块。
负责获取系统网络 IP 地址和电池电量信息。
"""

import socket

# 可能的电池电量文件路径列表（不同设备可能使用不同路径）
BATTERY_PATHS = [
    "/sys/class/power_supply/bms/capacity",
    "/sys/class/power_supply/battery/capacity",
    "/sys/class/power_supply/BAT0/capacity",
    "/sys/class/power_supply/qcom-battery/capacity",
]


def get_ip() -> str:
    """获取当前设备的 IP 地址。
    
    通过连接到 Google DNS (8.8.8.8) 来获取本机用于外网通信的 IP 地址。
    该方法不会实际建立连接，只是获取路由后分配的本地 IP。
    
    Returns:
        IP 地址字符串，如果获取失败返回 "N/A"
    """
    # 创建 UDP socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 连接到外部地址以获取本地 IP
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "N/A"
    finally:
        s.close()


def get_battery() -> str:
    """获取电池电量百分比。
    
    尝试从多个可能的系统电源供应路径读取电池电量。
    适用于不同的硬件平台和电池管理驱动。
    
    Returns:
        电池电量字符串（如 "85%"），如果无法读取返回 "N/A"
    """
    # 遍历所有可能的电池路径
    for path in BATTERY_PATHS:
        try:
            with open(path) as f:
                # 读取电量值并添加百分号
                return f.read().strip() + "%"
        except Exception:
            continue
    return "N/A"
