"""FreeCAD GUI initialization for ChatCAD workbench."""

import FreeCADGui as Gui


class ChatCADWorkbench(Gui.Workbench):
    """Natural language CAD modeling workbench."""

    MenuText = "ChatCAD"
    ToolTip = "AI-assisted CAD modeling with natural language"
    # Use a built-in FreeCAD icon; replace with custom icon later
    Icon = """
        /* XPM */
        static const char *chatcad_icon[] = {
        "16 16 3 1",
        "  c None",
        ". c #3498db",
        "# c #2c3e50",
        "                ",
        "   ..........   ",
        "  .##########.  ",
        " .#..........#. ",
        " .#.        .#. ",
        " .#. ChatCAD.#. ",
        " .#.        .#. ",
        " .#..........#. ",
        " .############. ",
        "  .....##.....  ",
        "       ##       ",
        "       ##       ",
        "      .##.      ",
        "     .####.     ",
        "    .######.    ",
        "                "};
        """

    def Initialize(self):
        """Called when FreeCAD starts. Set up menus and toolbars."""
        import ChatCAD.commands  # noqa: F401
        self.appendToolbar("ChatCAD", ["ChatCAD_TogglePanel"])
        self.appendMenu("ChatCAD", ["ChatCAD_TogglePanel"])

    def Activated(self):
        """Called when this workbench is activated."""
        from ChatCAD.chat_panel import show_panel
        show_panel()

    def Deactivated(self):
        """Called when leaving this workbench."""
        pass

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(ChatCADWorkbench())
