"""AI Phone Agent 主程序"""

import argparse
import json
import time
import sys

from dotenv import load_dotenv

from .adb import ADBController, ADBError
from .llm import LLMAgent
from .tools import TOOLS, ToolExecutor


def main() -> None:
    """主程序入口"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description="AI Phone Agent - 基于 AI 的手机自动化代理",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  phone-agent "帮我完成今天的明日方舟每日任务"
  phone-agent "打开微信，给张三发一条消息"
  phone-agent "截图并保存当前屏幕"
        """
    )
    parser.add_argument(
        "task",
        help="要完成的任务描述"
    )
    parser.add_argument(
        "-d", "--device",
        help="指定 ADB 设备 ID",
        default=None
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=50,
        help="最大迭代次数（默认: 50）"
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="每次操作后的延迟秒数（默认: 0.5）"
    )
    
    args = parser.parse_args()
    
    # 加载环境变量
    load_dotenv()
    
    print(f"🤖 AI Phone Agent 启动")
    print(f"📋 任务: {args.task}")
    print("-" * 50)
    
    try:
        # 初始化组件
        adb = ADBController(device_id=args.device)
        agent = LLMAgent(args.task)
        executor = ToolExecutor(adb, agent)
        
        # 获取屏幕尺寸
        width, height = adb.get_screen_size()
        print(f"📱 屏幕尺寸: {width}x{height}")
        print("-" * 50)
        
    except ADBError as e:
        print(f"❌ ADB 错误: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ 配置错误: {e}")
        sys.exit(1)
    
    # 主循环
    iteration = 0
    
    while iteration < args.max_iterations:
        iteration += 1
        print(f"\n🔄 迭代 {iteration}/{args.max_iterations}")
        
        try:
            # 1. 截取屏幕
            print("📸 截取屏幕...")
            screenshot = adb.screenshot()
            
            # 2. 发送给 LLM
            print("🧠 分析中...")
            agent.add_screenshot(screenshot)
            response = agent.get_next_action(TOOLS)
            
            # 添加助手消息到历史
            agent.add_assistant_message(response)
            
            # 3. 处理工具调用
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    tool_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    print(f"🔧 执行: {tool_name}({arguments})")
                    
                    # 执行工具
                    result = executor.execute(tool_name, arguments)
                    
                    # 添加工具结果到消息历史
                    agent.add_tool_result(tool_call.id, result)
                    
                    if result["success"]:
                        print(f"✅ {result['result']}")
                    else:
                        print(f"❌ 错误: {result['error']}")
                    
                    # 检查是否完成
                    if tool_name == "complete":
                        print("\n" + "=" * 50)
                        print("🎉 任务完成!")
                        print(f"📝 {result['result']}")
                        print("=" * 50)
                        return
            
            # 如果有文本响应，打印出来
            if response.content:
                print(f"💭 {response.content}")
            
            # 短暂等待
            time.sleep(args.delay)
            
        except ADBError as e:
            print(f"❌ ADB 错误: {e}")
            time.sleep(1)
        except Exception as e:
            print(f"❌ 错误: {e}")
            time.sleep(1)
    
    print(f"\n⚠️ 达到最大迭代次数 ({args.max_iterations})，任务未完成")


if __name__ == "__main__":
    main()