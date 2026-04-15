"""Safe executor for AI-generated FreeCAD Python code."""

import io
import sys
import traceback


def execute_code(code):
    """Execute AI-generated Python code in the FreeCAD environment.

    Returns:
        (success: bool, output: str)
    """
    import FreeCAD as App
    import FreeCADGui as Gui

    # Ensure we have an active document
    doc = App.activeDocument()
    if doc is None:
        doc = App.newDocument("ChatCAD")

    # Build execution namespace with common FreeCAD modules
    namespace = {
        "App": App,
        "FreeCAD": App,
        "Gui": Gui,
        "FreeCADGui": Gui,
        "doc": doc,
        "Vector": App.Vector,
        "Rotation": App.Rotation,
        "Placement": App.Placement,
    }

    # Lazy-import optional modules into namespace
    for mod_name in ("Part", "Sketcher", "Draft", "PartDesign"):
        try:
            namespace[mod_name] = __import__(mod_name)
        except ImportError:
            pass

    import math
    namespace["math"] = math

    # Capture stdout
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stdout = captured
    sys.stderr = captured

    success = False
    try:
        exec(code, namespace)
        doc.recompute()
        # Refresh 3D view
        try:
            Gui.ActiveDocument.ActiveView.fitAll()
            Gui.updateGui()
        except Exception:
            pass
        success = True
    except Exception:
        captured.write(traceback.format_exc())
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    return success, captured.getvalue()
