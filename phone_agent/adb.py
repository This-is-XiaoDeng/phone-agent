"""ADB 操作封装模块"""

import subprocess
import shutil
from typing import Optional


class ADBError(Exception):
    """ADB 操作异常"""
    pass


class ADBController:
    """ADB 控制器，封装所有 ADB 操作"""
    
    def __init__(self, device_id: Optional[str] = None):
        """
        初始化 ADB 控制器
        
        Args:
            device_id: 指定设备 ID，如果为 None 则使用默认设备
        """
        self.device_id = device_id
        self._check_adb()
    
    def _check_adb(self) -> None:
        """检查 ADB 是否可用"""
        if not shutil.which("adb"):
            raise ADBError("ADB 命令未找到，请确保 ADB 已安装并添加到 PATH")
    
    def _run_command(self, args: list[str], capture_output: bool = True) -> subprocess.CompletedProcess:
        """
        执行 ADB 命令
        
        Args:
            args: ADB 命令参数列表
            capture_output: 是否捕获输出
            
        Returns:
            命令执行结果
        """
        cmd = ["adb"]
        if self.device_id:
            cmd.extend(["-s", self.device_id])
        cmd.extend(args)
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=capture_output,
                check=True
            )
            return result
        except subprocess.CalledProcessError as e:
            raise ADBError(f"ADB 命令执行失败: {' '.join(cmd)}\n{e.stderr.decode() if e.stderr else ''}")
    
    def screenshot(self) -> bytes:
        """
        截取屏幕截图
        
        Returns:
            PNG 格式的图片字节数据
        """
        result = self._run_command(["exec-out", "screencap", "-p"])
        return result.stdout
    
    def tap(self, x: int, y: int) -> bool:
        """
        点击屏幕指定坐标
        
        Args:
            x: X 坐标
            y: Y 坐标
            
        Returns:
            是否成功
        """
        self._run_command(["shell", "input", "tap", str(x), str(y)])
        return True
    
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300) -> bool:
        """
        滑动屏幕
        
        Args:
            x1: 起始 X 坐标
            y1: 起始 Y 坐标
            x2: 结束 X 坐标
            y2: 结束 Y 坐标
            duration_ms: 滑动持续时间（毫秒）
            
        Returns:
            是否成功
        """
        self._run_command([
            "shell", "input", "swipe",
            str(x1), str(y1), str(x2), str(y2), str(duration_ms)
        ])
        return True
    
    def launch_app(self, package_name: str) -> bool:
        """
        启动指定包名的应用
        
        Args:
            package_name: 应用包名
            
        Returns:
            是否成功
        """
        self._run_command([
            "shell", "monkey",
            "-p", package_name,
            "-c", "android.intent.category.LAUNCHER",
            "1"
        ])
        return True
    
    def input_text(self, text: str) -> bool:
        """
        输入文本（仅支持 ASCII 字符）
        
        Args:
            text: 要输入的文本
            
        Returns:
            是否成功
        """
        # 转义特殊字符
        escaped_text = text.replace(" ", "%s").replace("&", "\\&").replace("<", "\\<").replace(">", "\\>")
        self._run_command(["shell", "input", "text", escaped_text])
        return True
    
    def key_event(self, key_code: int) -> bool:
        """
        发送按键事件
        
        Args:
            key_code: 按键代码（如 KEYCODE_BACK = 4, KEYCODE_HOME = 3）
            
        Returns:
            是否成功
        """
        self._run_command(["shell", "input", "keyevent", str(key_code)])
        return True
    
    def back(self) -> bool:
        """按下返回键"""
        return self.key_event(4)
    
    def home(self) -> bool:
        """按下 Home 键"""
        return self.key_event(3)
    
    def get_screen_size(self) -> tuple[int, int]:
        """
        获取屏幕分辨率
        
        Returns:
            (宽度, 高度) 元组
        """
        result = self._run_command(["shell", "wm", "size"])
        output = result.stdout.decode().strip()
        # 输出格式: "Physical size: 1080x1920"
        size_str = output.split(": ")[1]
        width, height = size_str.split("x")
        return int(width), int(height)