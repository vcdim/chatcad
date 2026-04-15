# ChatCAD

> [English](README.md)

一个 FreeCAD 插件，用自然语言描述即可创建和修改 3D 模型。支持 Claude、GPT、DeepSeek、Qwen 及任何 OpenAI 兼容 API。

## 功能

- **自然语言建模** — 描述你想要的效果（"创建一个 10×20×30 的长方体"），ChatCAD 自动生成并执行 FreeCAD Python 代码
- **中英双语** — 支持中文和英文输入
- **多模型支持** — 支持 Anthropic (Claude) 和任何 OpenAI 兼容 API（DeepSeek、Qwen 等）
- **上下文对话** — 记住之前的操作，可以直接说"在上面打个孔"
- **自动修复** — 生成的代码如果执行失败，会自动把错误发回进行修正
- **文档感知** — AI 能看到当前模型状态（对象、尺寸、位置），确保修改准确
- **代码折叠** — 在聊天面板中可展开/折叠查看生成的代码

## 环境要求

- FreeCAD 0.21+ 或 1.0+
- Python 3.10+
- 任意支持的 API 密钥

## 安装

### 1. 安装 FreeCAD

从 [freecad.org](https://www.freecad.org/downloads.php) 下载安装（v0.21+ 或 v1.0+）。

### 2. 克隆仓库

```
git clone https://github.com/vcdim/chatcad.git
```

### 3. 安装 Python SDK 并链接插件

<details>
<summary><b>macOS</b></summary>

安装 SDK（选一个）：

```
/Applications/FreeCAD.app/Contents/Resources/bin/python3 -m pip install anthropic
```

```
/Applications/FreeCAD.app/Contents/Resources/bin/python3 -m pip install openai
```

链接插件：

```
ln -s $(pwd)/chatcad ~/Library/Application\ Support/FreeCAD/Mod/ChatCAD
```

</details>

<details>
<summary><b>Windows</b></summary>

安装 SDK（选一个，在命令提示符中运行）：

```
"C:\Program Files\FreeCAD\bin\python.exe" -m pip install anthropic
```

```
"C:\Program Files\FreeCAD\bin\python.exe" -m pip install openai
```

链接插件（以管理员身份运行命令提示符）：

```
mklink /D "%APPDATA%\FreeCAD\Mod\ChatCAD" "%cd%\chatcad"
```

</details>

<details>
<summary><b>Linux</b></summary>

安装 SDK（选一个，路径因发行版而异）：

```
/usr/lib/freecad/bin/python3 -m pip install anthropic
```

```
/usr/lib/freecad/bin/python3 -m pip install openai
```

> **提示：** 如果 FreeCAD 使用的是系统 Python，直接 `pip install anthropic` 或 `pip install openai` 即可。

链接插件：

```
ln -s $(pwd)/chatcad ~/.FreeCAD/Mod/ChatCAD
```

</details>

### 4. 配置模型

启动 FreeCAD 前设置环境变量。

**Anthropic (Claude)** — 默认，无需设置 `CHATCAD_PROVIDER`：

```
export CHATCAD_API_KEY="sk-ant-..."
```

**OpenAI:**

```
export CHATCAD_PROVIDER=openai
export CHATCAD_API_KEY="sk-..."
```

**DeepSeek：**

```
export CHATCAD_PROVIDER=openai
export CHATCAD_BASE_URL="https://api.deepseek.com"
export CHATCAD_API_KEY="your-key"
export CHATCAD_MODEL="deepseek-chat"
```

**通义千问 (Qwen)：**

```
export CHATCAD_PROVIDER=openai
export CHATCAD_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export CHATCAD_API_KEY="your-key"
export CHATCAD_MODEL="qwen-plus"
```

> Windows 上用 `set` 代替 `export`。

也可以用 `CHATCAD_MODEL` 指定模型（Anthropic 默认 `claude-sonnet-4-20250514`，OpenAI 默认 `gpt-4o`）。

### 5. 使用

1. 启动 FreeCAD
2. 在顶部下拉菜单切换到 **ChatCAD** 工作台
3. 右侧会出现聊天面板
4. 输入描述，按 **Ctrl+Enter**（macOS 上是 **Cmd+Enter**）发送

## 示例

- "创建一个 10×20×30 的长方体"
- "在长方体上面中心打一个直径 5 的通孔"
- "把所有边倒圆角，半径 2"
- "创建一个 12 齿的简单齿轮"
- "create a cylinder with radius 10 and height 50, then fillet the top edge"

## 许可证

[MIT](LICENSE)
