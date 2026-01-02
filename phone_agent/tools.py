"""LLM 工具定义和执行模块"""

import time
import json
from typing import Any, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from .adb import ADBController
    from .llm import LLMAgent


# OpenAI Function Calling 工具定义
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "launch",
            "description": "启动指定包名的 Android 应用。常用包名：明日方舟=com.hypergryph.arknights, 微信=com.tencent.mm, 设置=com.android.settings",
            "parameters": {
                "type": "object",
                "properties": {
                    "package_name": {
                        "type": "string",
                        "description": "应用的包名，如 com.hypergryph.arknights"
                    }
                },
                "required": ["package_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "tap",
            "description": "点击屏幕上的指定坐标位置。请根据截图分析 UI 元素位置，给出准确的坐标。",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {
                        "type": "integer",
                        "description": "X 坐标（像素）"
                    },
                    "y": {
                        "type": "integer",
                        "description": "Y 坐标（像素）"
                    }
                },
                "required": ["x", "y"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "swipe",
            "description": "在屏幕上滑动，从起始坐标滑动到结束坐标",
            "parameters": {
                "type": "object",
                "properties": {
                    "x1": {
                        "type": "integer",
                        "description": "起始 X 坐标"
                    },
                    "y1": {
                        "type": "integer",
                        "description": "起始 Y 坐标"
                    },
                    "x2": {
                        "type": "integer",
                        "description": "结束 X 坐标"
                    },
                    "y2": {
                        "type": "integer",
                        "description": "结束 Y 坐标"
                    },
                    "duration_ms": {
                        "type": "integer",
                        "description": "滑动持续时间（毫秒），默认 300",
                        "default": 300
                    }
                },
                "required": ["x1", "y1", "x2", "y2"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "input_text",
            "description": "在当前焦点位置输入文本（仅支持 ASCII 字符）",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "要输入的文本"
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "back",
            "description": "按下返回键",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "home",
            "description": "按下 Home 键返回主屏幕",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "wait",
            "description": "等待指定的秒数，用于等待页面加载或动画完成",
            "parameters": {
                "type": "object",
                "properties": {
                    "seconds": {
                        "type": "number",
                        "description": "等待的秒数"
                    }
                },
                "required": ["seconds"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "ask_input",
            "description": "向用户询问输入信息，当需要用户提供额外信息时使用",
            "parameters": {
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "向用户显示的提示信息"
                    }
                },
                "required": ["prompt"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_todo",
            "description": "设置或更新待办事项提示，用于跟踪当前任务进度和下一步计划",
            "parameters": {
                "type": "object",
                "properties": {
                    "todo": {
                        "type": "string",
                        "description": "待办事项内容，描述当前进度和接下来要做的事情"
                    }
                },
                "required": ["todo"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete",
            "description": "标记任务完成并向用户汇报结果。只有在确认任务已完全完成时才调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "向用户汇报的完成消息，描述完成了什么"
                    }
                },
                "required": ["message"]
            }
        }
    }
]


class ToolExecutor:
    """工具执行器"""
    
    def __init__(self, adb: "ADBController", agent: "LLMAgent"):
        """
        初始化工具执行器
        
        Args:
            adb: ADB 控制器实例
            agent: LLM Agent 实例
        """
        self.adb = adb
        self.agent = agent
        self._handlers: dict[str, Callable[..., Any]] = {
            "launch": self._handle_launch,
            "tap": self._handle_tap,
            "swipe": self._handle_swipe,
            "input_text": self._handle_input_text,
            "back": self._handle_back,
            "home": self._handle_home,
            "wait": self._handle_wait,
            "ask_input": self._handle_ask_input,
            "set_todo": self._handle_set_todo,
            "complete": self._handle_complete,
        }
    
    def execute(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """
        执行工具调用
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数
            
        Returns:
            执行结果字典
        """
        handler = self._handlers.get(tool_name)
        if not handler:
            return {"success": False, "error": f"未知工具: {tool_name}"}
        
        try:
            result = handler(**arguments)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _handle_launch(self, package_name: str) -> str:
        """启动应用"""
        self.adb.launch_app(package_name)
        return f"已启动应用: {package_name}"
    
    def _handle_tap(self, x: int, y: int) -> str:
        """点击屏幕"""
        self.adb.tap(x, y)
        return f"已点击坐标: ({x}, {y})"
    
    def _handle_swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300) -> str:
        """滑动屏幕"""
        self.adb.swipe(x1, y1, x2, y2, duration_ms)
        return f"已滑动: ({x1}, {y1}) -> ({x2}, {y2})"
    
    def _handle_input_text(self, text: str) -> str:
        """输入文本"""
        self.adb.input_text(text)
        return f"已输入文本: {text}"
    
    def _handle_back(self) -> str:
        """返回键"""
        self.adb.back()
        return "已按下返回键"
    
    def _handle_home(self) -> str:
        """Home 键"""
        self.adb.home()
        return "已按下 Home 键"
    
    def _handle_wait(self, seconds: float) -> str:
        """等待"""
        time.sleep(seconds)
        return f"已等待 {seconds} 秒"
    
    def _handle_ask_input(self, prompt: str) -> str:
        """询问用户输入"""
        print(f"\n[Agent 询问]: {prompt}")
        user_input = input("请输入: ")
        return f"用户输入: {user_input}"
    
    def _handle_set_todo(self, todo: str) -> str:
        """设置待办事项"""
        self.agent.set_todo(todo)
        return f"已设置待办事项: {todo}"
    
    def _handle_complete(self, message: str) -> str:
        """完成任务"""
        return message