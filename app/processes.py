"""Process monitoring module for K40 panel.

K40 面板进程监控模块。
负责获取系统进程信息，并按 CPU 使用率排序。
"""

import psutil
from typing import List, Tuple


def update_processes(top_n: int = 50) -> List[Tuple[float, psutil.Process]]:
    """获取 CPU 使用率最高的 N 个进程。
    
    遍历所有运行中的进程，获取其 PID、名称和 CPU 使用率，
    按 CPU 使用率降序排序后返回前 N 个进程。

    Args:
        top_n: 返回的进程数量，默认 50

    Returns:
        包含 (cpu_percent, process) 元组的列表，
        按 CPU 使用率从高到低排序
    """
    procs = []
    # 遍历所有进程
    for p in psutil.process_iter(attrs=["pid", "name"]):
        try:
            # 获取进程 CPU 使用率（非阻塞）
            cpu = p.cpu_percent(None)
            procs.append((cpu, p))
        except Exception:
            # 忽略无法访问的进程（如权限问题）
            pass
    # 按 CPU 使用率降序排序
    procs.sort(reverse=True, key=lambda x: x[0])
    return procs[:top_n]
