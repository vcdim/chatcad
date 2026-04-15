"""FreeCAD commands for ChatCAD workbench."""

import FreeCADGui as Gui


class ToggleChatPanel:
    """Toggle the ChatCAD chat panel visibility."""

    def GetResources(self):
        return {
            "MenuText": "Toggle Chat Panel",
            "ToolTip": "Show or hide the AI chat panel",
        }

    def Activated(self):
        from ChatCAD.chat_panel import toggle_panel
        toggle_panel()

    def IsActive(self):
        return True


Gui.addCommand("ChatCAD_TogglePanel", ToggleChatPanel())
