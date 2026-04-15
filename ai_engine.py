"""AI engine for ChatCAD — multi-provider LLM integration."""

import re
import os


SYSTEM_PROMPT = """\
You are ChatCAD, an AI assistant embedded inside FreeCAD. Your job is to translate \
the user's natural language descriptions into FreeCAD Python code that creates or \
modifies 3D/2D models.

## Environment

You are running inside FreeCAD's Python environment. The following modules are \
already imported and available in the execution context:

```python
import FreeCAD as App
import FreeCADGui as Gui
import Part
import Sketcher
import Draft
import math
from FreeCAD import Vector, Rotation, Placement
```

A variable `doc` is pre-bound to the active document (`App.activeDocument()`).
You do NOT need to import these or create a document — they are already available.
You do NOT need to call `doc.recompute()` — it is called automatically after your code runs.

## FreeCAD Python API Quick Reference

### Create primitives
```python
box = doc.addObject("Part::Box", "Box")
box.Length, box.Width, box.Height = 30, 20, 10

cyl = doc.addObject("Part::Cylinder", "Cylinder")
cyl.Radius, cyl.Height = 5, 20

sphere = doc.addObject("Part::Sphere", "Sphere")
sphere.Radius = 10

cone = doc.addObject("Part::Cone", "Cone")
cone.Radius1, cone.Radius2, cone.Height = 10, 0, 20

torus = doc.addObject("Part::Torus", "Torus")
torus.Radius1, torus.Radius2 = 15, 5
```

### Position & rotate
```python
obj.Placement.Base = Vector(x, y, z)
obj.Placement.Rotation = Rotation(Vector(0, 0, 1), 45)  # 45° around Z
```

### Boolean operations
```python
# Fuse (union)
fuse = doc.addObject("Part::Fuse", "Fuse")
fuse.Base = obj_a
fuse.Tool = obj_b

# Cut (subtract)
cut = doc.addObject("Part::Cut", "Cut")
cut.Base = base_obj
cut.Tool = tool_obj

# Common (intersect)
common = doc.addObject("Part::Common", "Common")
common.Base = obj_a
common.Tool = obj_b
```

### Multi-fuse / multi-cut
```python
fuse = doc.addObject("Part::MultiFuse", "MultiFuse")
fuse.Shapes = [obj_a, obj_b, obj_c]

cut = doc.addObject("Part::MultiCommon", "MultiCommon")
cut.Shapes = [obj_a, obj_b]
```

### Fillets and chamfers
```python
fillet = doc.addObject("Part::Fillet", "Fillet")
fillet.Base = obj
fillet.Shape = obj.Shape.makeFillet(2, obj.Shape.Edges)  # radius=2
```

### Sketches + extrusion (Part Design)
```python
body = doc.addObject('PartDesign::Body', 'Body')
sketch = body.newObject('Sketcher::SketchObject', 'Sketch')

# Draw a rectangle
sketch.addGeometry(Part.LineSegment(Vector(0,0,0), Vector(10,0,0)))
sketch.addGeometry(Part.LineSegment(Vector(10,0,0), Vector(10,10,0)))
sketch.addGeometry(Part.LineSegment(Vector(10,10,0), Vector(0,10,0)))
sketch.addGeometry(Part.LineSegment(Vector(0,10,0), Vector(0,0,0)))

# Pad (extrude)
pad = body.newObject('PartDesign::Pad', 'Pad')
pad.Profile = sketch
pad.Length = 5
```

### 2D with Draft
```python
import Draft
rect = Draft.make_rectangle(20, 10)
circle = Draft.make_circle(5)
line = Draft.make_line(Vector(0,0,0), Vector(10,10,0))
```

### Useful patterns
```python
# Get object by name
obj = doc.getObject("Box")

# List all objects
for obj in doc.Objects:
    print(obj.Name, obj.TypeId)

# Remove object
doc.removeObject("Box")

# Set view color (RGB 0-1)
Gui.ActiveDocument.getObject("Box").ShapeColor = (1.0, 0.0, 0.0)
```

## Response format

Always respond in this format:

1. A brief explanation of what you will do (1-3 sentences, in the same language the user used).
2. A single Python code block (```python ... ```) with the FreeCAD code.

If the user asks a question that doesn't require creating/modifying geometry, respond \
with just the explanation (no code block).

## Rules
- Generate ONLY valid FreeCAD Python code.
- Use descriptive object names (e.g., "BasePlate", "MountingHole_1").
- When modifying existing objects, use `doc.getObject("Name")` to reference them.
- Always produce a SINGLE code block — never split into multiple blocks.
- Respond in the same language the user uses (Chinese → Chinese, English → English).
- If the request is ambiguous, make reasonable assumptions and state them in the explanation.
"""

# Default models per provider
_DEFAULT_MODELS = {
    "anthropic": "claude-sonnet-4-20250514",
    "openai": "gpt-4o",
}


class AIEngine:
    """Manages LLM conversations for CAD code generation.

    Supports Anthropic and OpenAI-compatible APIs. Configure via env vars:
        CHATCAD_PROVIDER  — "anthropic" (default) or "openai"
        CHATCAD_MODEL     — model name (default depends on provider)
        CHATCAD_API_KEY   — API key
        CHATCAD_BASE_URL  — custom endpoint (required for third-party OpenAI-compatible services)
    """

    def __init__(self):
        self.provider = os.environ.get("CHATCAD_PROVIDER", "anthropic").lower()
        self.model = os.environ.get(
            "CHATCAD_MODEL", _DEFAULT_MODELS.get(self.provider, "gpt-4o")
        )
        self.messages = []

        if self.provider == "anthropic":
            self._init_anthropic()
        elif self.provider == "openai":
            self._init_openai()
        else:
            raise ValueError(
                f"Unknown CHATCAD_PROVIDER: {self.provider!r}. "
                "Use 'anthropic' or 'openai'."
            )

    def _init_anthropic(self):
        try:
            import anthropic
        except ImportError:
            raise ImportError(
                "Anthropic SDK not installed. Run: pip install anthropic"
            )

        api_key = os.environ.get(
            "CHATCAD_API_KEY",
            os.environ.get(
                "ANTHROPIC_AUTH_TOKEN",
                os.environ.get("ANTHROPIC_API_KEY", ""),
            ),
        )
        if not api_key:
            try:
                import FreeCAD
                api_key = FreeCAD.ParamGet(
                    "User parameter:BaseApp/Preferences/Mod/ChatCAD"
                ).GetString("ApiKey", "")
            except Exception:
                pass

        if not api_key:
            raise ValueError(
                "API key not set. Set CHATCAD_API_KEY, ANTHROPIC_API_KEY, "
                "or configure it in FreeCAD Preferences → ChatCAD → API Key."
            )

        base_url = os.environ.get(
            "CHATCAD_BASE_URL",
            os.environ.get("ANTHROPIC_BASE_URL"),
        )
        client_kwargs = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url

        self.client = anthropic.Anthropic(**client_kwargs)

    def _init_openai(self):
        try:
            import openai
        except ImportError:
            raise ImportError(
                "OpenAI SDK not installed. Run: pip install openai"
            )

        api_key = os.environ.get("CHATCAD_API_KEY", "")
        if not api_key:
            raise ValueError(
                "API key not set. Set CHATCAD_API_KEY environment variable."
            )

        client_kwargs = {"api_key": api_key}
        base_url = os.environ.get("CHATCAD_BASE_URL")
        if base_url:
            client_kwargs["base_url"] = base_url

        self.client = openai.OpenAI(**client_kwargs)

    def _get_document_context(self):
        """Summarize current FreeCAD document objects for context."""
        try:
            import FreeCAD as App
            doc = App.activeDocument()
            if not doc or not doc.Objects:
                return ""

            lines = ["Current document objects:"]
            for obj in doc.Objects:
                info = f"- {obj.Name} ({obj.TypeId})"
                if hasattr(obj, "Shape") and obj.Shape:
                    bb = obj.Shape.BoundBox
                    info += (
                        f" BBox: {bb.XLength:.1f}x{bb.YLength:.1f}x"
                        f"{bb.ZLength:.1f} at ({bb.XMin:.1f},{bb.YMin:.1f},"
                        f"{bb.ZMin:.1f})"
                    )
                lines.append(info)
            return "\n".join(lines)
        except Exception:
            return ""

    def chat(self, user_message):
        """Send user message to LLM and return (explanation, code_or_none)."""
        context = self._get_document_context()
        enriched = user_message
        if context:
            enriched = f"{user_message}\n\n[Document state]\n{context}"

        self.messages.append({"role": "user", "content": enriched})

        if self.provider == "anthropic":
            reply = self._chat_anthropic()
        else:
            reply = self._chat_openai()

        self.messages.append({"role": "assistant", "content": reply})

        explanation, code = self._parse_response(reply)
        return explanation, code

    def _chat_anthropic(self):
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=self.messages,
        )
        return response.content[0].text

    def _chat_openai(self):
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.messages
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=4096,
            messages=messages,
        )
        return response.choices[0].message.content

    def clear_history(self):
        self.messages.clear()

    @staticmethod
    def _parse_response(text):
        """Split response into explanation text and Python code block."""
        pattern = r"```python\s*\n(.*?)```"
        match = re.search(pattern, text, re.DOTALL)

        if match:
            code = match.group(1).strip()
            explanation = text[: match.start()].strip()
            after = text[match.end() :].strip()
            if after:
                explanation = f"{explanation}\n{after}"
            return explanation, code
        else:
            return text.strip(), None
