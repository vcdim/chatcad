# ChatCAD

> [中文说明](README_zh.md)

A FreeCAD plugin that lets you create and modify 3D models by describing them in natural language. Works with Claude, GPT, DeepSeek, Qwen, and any OpenAI-compatible API.

## Features

- **Natural language modeling** — describe what you want ("create a box 10×20×30"), ChatCAD generates and executes the FreeCAD Python code
- **Bilingual** — works in English and Chinese
- **Multi-provider** — supports Anthropic (Claude) and any OpenAI-compatible API
- **Conversational context** — remembers previous operations, so you can say "now fillet the top edges" and it knows what you mean
- **Auto-fix** — if generated code fails, ChatCAD automatically sends the error back for correction
- **Document awareness** — the AI sees your current model state (objects, dimensions, positions) for accurate modifications
- **Collapsible code blocks** — inspect or hide the generated code in the chat panel

## Requirements

- FreeCAD 0.21+ or 1.0+
- Python 3.10+
- An API key from any supported provider

## Install

### 1. Install FreeCAD

Download from [freecad.org](https://www.freecad.org/downloads.php) (v0.21+ or v1.0+).

### 2. Clone this repo

```
git clone https://github.com/vcdim/chatcad.git
```

### 3. Install the Python SDK and link the plugin

<details>
<summary><b>macOS</b></summary>

Install the SDK (pick one):

```
/Applications/FreeCAD.app/Contents/Resources/bin/python3 -m pip install anthropic
```

```
/Applications/FreeCAD.app/Contents/Resources/bin/python3 -m pip install openai
```

Link the plugin:

```
ln -s $(pwd)/chatcad ~/Library/Application\ Support/FreeCAD/Mod/ChatCAD
```

</details>

<details>
<summary><b>Windows</b></summary>

Install the SDK (pick one, run in Command Prompt):

```
"C:\Program Files\FreeCAD\bin\python.exe" -m pip install anthropic
```

```
"C:\Program Files\FreeCAD\bin\python.exe" -m pip install openai
```

Link the plugin (run Command Prompt as Administrator):

```
mklink /D "%APPDATA%\FreeCAD\Mod\ChatCAD" "%cd%\chatcad"
```

</details>

<details>
<summary><b>Linux</b></summary>

Install the SDK (pick one, path may vary by distro):

```
/usr/lib/freecad/bin/python3 -m pip install anthropic
```

```
/usr/lib/freecad/bin/python3 -m pip install openai
```

> **Tip:** If FreeCAD uses your system Python, `pip install anthropic` or `pip install openai` is fine.

Link the plugin:

```
ln -s $(pwd)/chatcad ~/.FreeCAD/Mod/ChatCAD
```

</details>

### 4. Configure your provider

Set environment variables before launching FreeCAD.

**Anthropic (Claude)** — default, no `CHATCAD_PROVIDER` needed:

```
export CHATCAD_API_KEY="sk-ant-..."
```

**OpenAI:**

```
export CHATCAD_PROVIDER=openai
export CHATCAD_API_KEY="sk-..."
```

**DeepSeek / Qwen / other OpenAI-compatible services:**

```
export CHATCAD_PROVIDER=openai
export CHATCAD_BASE_URL="https://api.deepseek.com"
export CHATCAD_API_KEY="your-key"
export CHATCAD_MODEL="deepseek-chat"
```

> On Windows, use `set` instead of `export`.

You can also set the model with `CHATCAD_MODEL` (defaults to `claude-sonnet-4-20250514` for Anthropic, `gpt-4o` for OpenAI).

### 5. Use

1. Launch FreeCAD
2. Switch to the **ChatCAD** workbench (dropdown at top)
3. The chat panel appears on the right
4. Type a description and press **Ctrl+Enter** (or **Cmd+Enter** on macOS)

## Examples

- "create a box 10×20×30"
- "add a cylinder with radius 5 and height 20 on top of the box"
- "cut a hole of diameter 5 through the center of the box"
- "fillet all edges with radius 2"
- "make a simple gear with 12 teeth"

## License

[MIT](LICENSE)
