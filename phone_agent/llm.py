"""LLM 通信模块"""

import os
import base64
import json
from typing import Any, Optional

from openai import OpenAI
from openai.types.chat import ChatCompletionMessage


# 最大保留消息数量
MAX_MESSAGES = 7


class LLMAgent:
    """LLM Agent，管理与 OpenAI API 的通信"""
    
    def __init__(self, task: str):
        """
        初始化 LLM Agent
        
        Args:
            task: 用户任务描述
        """
        self.task = task
        self.todo = ""
        self.messages: list[dict[str, Any]] = []
        
        # 初始化 OpenAI 客户端
        api_key = os.getenv("OPENAI_API_KEY")
        api_base = os.getenv("OPENAI_API_BASE")
        
        if not api_key:
            raise ValueError("未设置 OPENAI_API_KEY 环境变量")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=api_base if api_base else None
        )
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    def get_system_prompt(self) -> str:
        """
        生成系统提示词
        
        Returns:
            包含任务和待办事项的系统提示词
        """
        base_prompt = f"""你是一个手机自动化助手，通过分析屏幕截图来帮助用户完成任务。

## 当前任务
{self.task}

## 重要：坐标必须使用百分比！
所有涉及屏幕坐标的操作（tap、swipe）**必须使用百分比坐标（0-100）**，**绝对不要使用像素坐标**。
- (0, 0) = 屏幕左上角
- (100, 100) = 屏幕右下角
- (50, 50) = 屏幕正中央
- 例如：点击屏幕中间偏右的位置，使用 tap(70, 50)，而不是 tap(756, 960)

根据截图估算 UI 元素的相对位置，转换为百分比。例如：
- 按钮在屏幕水平居中、垂直 1/4 处 → tap(50, 25)
- 从屏幕底部向上滑动 → swipe(50, 80, 50, 20)
- 从右向左滑动 → swipe(80, 50, 20, 50)

## 可用工具
你可以使用以下工具来完成任务：
- launch: 启动应用（需要提供包名）
- tap: 点击屏幕上的位置（百分比坐标 0-100）
- swipe: 滑动屏幕（百分比坐标 0-100）
- input_text: 输入文本
- back: 按下返回键
- home: 按下 Home 键
- wait: 等待指定秒数
- ask_input: 向用户询问信息
- set_todo: 设置待办事项以跟踪进度
- complete: 标记任务完成并汇报

## 操作指南
1. 仔细分析截图中的 UI 元素和布局
2. 根据当前屏幕状态决定下一步操作
3. 每次只执行一个操作
4. 使用 set_todo 来记录当前进度和计划
5. 完成任务后使用 complete 工具汇报

## 常用应用包名
- 明日方舟: com.hypergryph.arknights
- 微信: com.tencent.mm
- 设置: com.android.settings
- 相机: com.android.camera
"""
        
        if self.todo:
            base_prompt += f"\n## 当前待办事项\n{self.todo}\n"
        
        return base_prompt
    
    def set_todo(self, todo: str) -> None:
        """
        设置待办事项
        
        Args:
            todo: 待办事项内容
        """
        self.todo = todo
    
    def add_screenshot(self, image_bytes: bytes) -> None:
        """
        添加屏幕截图作为用户消息
        
        Args:
            image_bytes: PNG 格式的图片字节数据
        """
        base64_image = base64.b64encode(image_bytes).decode("utf-8")
        
        message = {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{base64_image}",
                        "detail": "high"
                    }
                },
                {
                    "type": "text",
                    "text": "这是当前屏幕截图。请分析屏幕内容，决定下一步操作以完成任务。"
                }
            ]
        }
        
        self.messages.append(message)
        self._trim_messages()
    
    def add_tool_result(self, tool_call_id: str, result: dict[str, Any]) -> None:
        """
        添加工具调用结果
        
        Args:
            tool_call_id: 工具调用 ID
            result: 工具执行结果
        """
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": json.dumps(result, ensure_ascii=False)
        })
        self._trim_messages()
    
    def add_assistant_message(self, message: ChatCompletionMessage) -> None:
        """
        添加助手消息
        
        Args:
            message: OpenAI 返回的助手消息
        """
        msg_dict: dict[str, Any] = {
            "role": "assistant",
            "content": message.content
        }
        
        if message.tool_calls:
            msg_dict["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in message.tool_calls
            ]
        
        self.messages.append(msg_dict)
        self._trim_messages()
    
    def _trim_messages(self) -> None:
        """保持消息数量不超过最大限制"""
        while len(self.messages) > MAX_MESSAGES:
            self.messages.pop(0)
    
    def get_next_action(self, tools: list[dict[str, Any]]) -> ChatCompletionMessage:
        """
        调用 LLM 获取下一步操作
        
        Args:
            tools: 可用工具列表
            
        Returns:
            LLM 返回的消息
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.get_system_prompt()},
                *self.messages
            ],
            tools=tools,
            tool_choice="required"
        )
        
        return response.choices[0].message