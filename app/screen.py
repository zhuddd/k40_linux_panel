"""Screen control module for K40 panel.

K40 面板屏幕控制模块。
负责控制屏幕背光亮度和电源状态。
"""

import os

# 屏幕背光控制文件路径
BACKLIGHT_PATH = "/sys/class/backlight/ae94000.dsi.0/brightness"
# 最大亮度值
MAX_BRIGHTNESS = 2047


class ScreenController:
    """Controls screen backlight and power state.
    
    屏幕控制器类。
    通过写入系统背光控制文件来调节屏幕亮度和开关状态。
    """

    def __init__(self, backlight_path: str = BACKLIGHT_PATH, max_brightness: int = MAX_BRIGHTNESS):
        """初始化屏幕控制器。
        
        Args:
            backlight_path: 背光控制文件路径
            max_brightness: 最大亮度值
        """
        self.backlight_path = backlight_path
        self.max_brightness = max_brightness

    @property
    def is_on(self) -> bool:
        """获取屏幕开关状态。
        
        Returns:
            True 表示屏幕开启，False 表示关闭
        """
        return self._is_on

    def on(self) -> None:
        """打开屏幕（设置背光为最大亮度）。
        
        通过向背光控制文件写入最大亮度值来点亮屏幕。
        """
        try:
            with open(self.backlight_path, "w") as f:
                f.write(str(self.max_brightness))
            from app import app_state
            app_state.screen_is_on = True
        except Exception:
            # 忽略写入错误（可能设备不支持）
            pass

    def off(self) -> None:
        """关闭屏幕（设置背光为 0）。
        
        通过向背光控制文件写入 0 来关闭屏幕背光，进入低功耗状态。
        """
        try:
            with open(self.backlight_path, "w") as f:
                f.write("0")
            from app import app_state
            app_state.screen_is_on = False
        except Exception:
            pass

    def toggle(self) -> None:
        """切换屏幕开关状态。
        
        读取当前背光亮度，如果为 0 则打开屏幕，否则关闭屏幕。
        """
        try:
            # 读取当前亮度值
            with open(self.backlight_path) as f:
                brightness = int(f.read().strip())
            # 根据当前状态切换
            if brightness == 0:
                self.on()
            else:
                self.off()
        except Exception:
            # 读取失败时默认打开屏幕
            self.on()


def poweroff() -> None:
    """关闭系统电源。
    
    先点亮屏幕（确保用户能看到关机过程），然后执行 poweroff 命令关机。
    """
    # 确保屏幕开启以便显示关机过程
    screen = ScreenController()
    screen.on()
    # 执行关机命令
    os.system("poweroff")
