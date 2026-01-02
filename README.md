# AI Phone Agent

基于 AI 的手机自动化代理程序。通过 ADB 截取手机屏幕，使用 LLM（大语言模型）分析截图并决定操作，自动完成用户指定的任务。

## 功能特性

- 🤖 基于 OpenAI API 的智能决策
- 📱 通过 ADB 控制 Android 手机
- 📸 自动截取屏幕并分析
- 🔧 丰富的操作工具（点击、滑动、输入等）
- 📋 待办事项跟踪，记录任务进度

## 环境要求

- Python >= 3.13
- ADB (Android Debug Bridge) 已安装并添加到 PATH
- 已连接的 Android 设备，并启用 USB 调试
- OpenAI API Key（支持 Vision 的模型，如 gpt-4o）

## 安装

1. 克隆仓库：
```bash
git clone <repository-url>
cd phone-agent
```

2. 安装依赖：
```bash
poetry install
```

3. 配置环境变量：
```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API 配置：
```
OPENAI_API_KEY=your_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o
```

## 使用方法

### 基本用法

```bash
poetry run phone-agent "你的任务描述"
```

### 示例

```bash
# 完成明日方舟每日任务
poetry run phone-agent "帮我完成今天的明日方舟每日任务"

# 发送微信消息
poetry run phone-agent "打开微信，给张三发一条消息说'你好'"

# 打开设置
poetry run phone-agent "打开系统设置，查看电池状态"
```

### 命令行参数

```
usage: phone-agent [-h] [-d DEVICE] [--max-iterations MAX_ITERATIONS] [--delay DELAY] task

AI Phone Agent - 基于 AI 的手机自动化代理

positional arguments:
  task                  要完成的任务描述

options:
  -h, --help            显示帮助信息
  -d DEVICE, --device DEVICE
                        指定 ADB 设备 ID
  --max-iterations MAX_ITERATIONS
                        最大迭代次数（默认: 50）
  --delay DELAY         每次操作后的延迟秒数（默认: 0.5）
```

## 可用工具

LLM 可以使用以下工具来完成任务：

| 工具 | 参数 | 描述 |
|------|------|------|
| `launch` | `package_name` | 启动指定包名的应用 |
| `tap` | `x, y` | 点击屏幕坐标 |
| `swipe` | `x1, y1, x2, y2, duration_ms` | 滑动屏幕 |
| `input_text` | `text` | 输入文本 |
| `back` | - | 按下返回键 |
| `home` | - | 按下 Home 键 |
| `wait` | `seconds` | 等待指定秒数 |
| `ask_input` | `prompt` | 向用户询问信息 |
| `set_todo` | `todo` | 设置待办事项 |
| `complete` | `message` | 完成任务并汇报 |

## 常用应用包名

| 应用 | 包名 |
|------|------|
| 明日方舟 | com.hypergryph.arknights |
| 微信 | com.tencent.mm |
| 支付宝 | com.eg.android.AlipayGphone |
| 设置 | com.android.settings |
| 相机 | com.android.camera |

## 工作原理

1. **截图**：通过 ADB 截取手机屏幕
2. **分析**：将截图发送给 LLM，由 AI 分析当前界面
3. **决策**：LLM 通过 Function Calling 返回下一步操作
4. **执行**：执行 ADB 命令完成操作
5. **循环**：重复上述过程直到任务完成

## 注意事项

1. 确保手机已通过 USB 连接并启用 USB 调试
2. 首次连接需要在手机上确认授权
3. 建议使用支持 Vision 的模型（如 gpt-4o、gpt-4o-mini）
4. 任务描述越清晰，AI 执行效果越好
5. 复杂任务可能需要多次迭代

## 许可证

MIT License