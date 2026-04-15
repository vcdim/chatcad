"""Chat panel dock widget for ChatCAD."""

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

import FreeCADGui as Gui

_panel_instance = None


class ChatMessage(QtWidgets.QFrame):
    """A single chat message bubble."""

    def __init__(self, role, text, code=None, parent=None):
        super().__init__(parent)
        self.setFrameShape(QtWidgets.QFrame.StyledPanel)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)

        is_user = role == "user"

        # Role label
        role_label = QtWidgets.QLabel("You" if is_user else "ChatCAD")
        font = role_label.font()
        font.setBold(True)
        role_label.setFont(font)
        role_label.setStyleSheet(
            f"color: {'#3498db' if is_user else '#2ecc71'};"
        )
        layout.addWidget(role_label)

        # Message text
        text_label = QtWidgets.QLabel(text)
        text_label.setWordWrap(True)
        text_label.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        layout.addWidget(text_label)

        # Code block (collapsible)
        if code:
            code_toggle = QtWidgets.QPushButton("Show Code ▼")
            code_edit = QtWidgets.QPlainTextEdit(code)
            code_edit.setReadOnly(True)
            code_edit.setMaximumHeight(200)
            code_edit.setStyleSheet(
                "background-color: #1e1e1e; color: #d4d4d4; "
                "font-family: monospace; font-size: 12px; "
                "border: 1px solid #333;"
            )
            code_edit.setVisible(False)

            def toggle_code():
                visible = not code_edit.isVisible()
                code_edit.setVisible(visible)
                code_toggle.setText(
                    "Hide Code ▲" if visible else "Show Code ▼"
                )

            code_toggle.clicked.connect(toggle_code)
            layout.addWidget(code_toggle)
            layout.addWidget(code_edit)

        # Style
        bg = "#f0f7ff" if is_user else "#f0fff0"
        self.setStyleSheet(
            f"ChatMessage {{ background-color: {bg}; border-radius: 8px; }}"
        )


class ChatPanel(QtWidgets.QDockWidget):
    """Main chat panel dock widget."""

    def __init__(self, parent=None):
        super().__init__("ChatCAD", parent)
        self.setObjectName("ChatCADPanel")
        self.setMinimumWidth(350)

        # Central widget
        central = QtWidgets.QWidget()
        self.setWidget(central)
        main_layout = QtWidgets.QVBoxLayout(central)
        main_layout.setContentsMargins(4, 4, 4, 4)

        # Scroll area for chat messages
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarAlwaysOff
        )

        self.messages_widget = QtWidgets.QWidget()
        self.messages_layout = QtWidgets.QVBoxLayout(self.messages_widget)
        self.messages_layout.setAlignment(QtCore.Qt.AlignTop)
        self.messages_layout.setSpacing(8)
        self.scroll_area.setWidget(self.messages_widget)

        main_layout.addWidget(self.scroll_area, stretch=1)

        # Status label
        self.status_label = QtWidgets.QLabel("")
        self.status_label.setStyleSheet("color: #888; font-style: italic;")
        self.status_label.setVisible(False)
        main_layout.addWidget(self.status_label)

        # Input area
        input_layout = QtWidgets.QHBoxLayout()

        self.input_field = QtWidgets.QPlainTextEdit()
        self.input_field.setPlaceholderText("Describe what to create...")
        self.input_field.setMaximumHeight(80)
        self.input_field.installEventFilter(self)

        self.send_button = QtWidgets.QPushButton("Send")
        self.send_button.setFixedWidth(60)
        self.send_button.setFixedHeight(80)
        self.send_button.clicked.connect(self._on_send)
        self.send_button.setStyleSheet(
            "QPushButton { background-color: #3498db; color: white; "
            "border-radius: 4px; font-weight: bold; }"
            "QPushButton:hover { background-color: #2980b9; }"
            "QPushButton:disabled { background-color: #bdc3c7; }"
        )

        input_layout.addWidget(self.input_field, stretch=1)
        input_layout.addWidget(self.send_button)
        main_layout.addLayout(input_layout)

        # Clear button
        clear_btn = QtWidgets.QPushButton("Clear Chat")
        clear_btn.setStyleSheet(
            "color: #888; border: none; font-size: 11px;"
        )
        clear_btn.clicked.connect(self._clear_chat)
        main_layout.addWidget(clear_btn, alignment=QtCore.Qt.AlignRight)

        # AI engine (lazy init)
        self._engine = None
        self._worker = None

    def eventFilter(self, obj, event):
        """Ctrl+Enter or Cmd+Enter to send."""
        if obj is self.input_field and event.type() == QtCore.QEvent.KeyPress:
            if event.key() == QtCore.Qt.Key_Return:
                mods = event.modifiers()
                if mods & (QtCore.Qt.ControlModifier | QtCore.Qt.MetaModifier):
                    self._on_send()
                    return True
        return super().eventFilter(obj, event)

    def _get_engine(self):
        if self._engine is None:
            from ChatCAD.ai_engine import AIEngine
            self._engine = AIEngine()
        return self._engine

    def _on_send(self):
        text = self.input_field.toPlainText().strip()
        if not text:
            return

        self.input_field.clear()
        self.add_message("user", text)

        # Disable input while processing
        self.send_button.setEnabled(False)
        self.input_field.setEnabled(False)
        self.status_label.setText("Thinking...")
        self.status_label.setVisible(True)

        # Run AI call in background thread
        self._worker = AIWorker(self._get_engine(), text)
        self._worker.finished.connect(self._on_ai_response)
        self._worker.error.connect(self._on_ai_error)
        self._worker.start()

    def _on_ai_response(self, explanation, code):
        self.send_button.setEnabled(True)
        self.input_field.setEnabled(True)
        self.status_label.setVisible(False)

        if code:
            # Execute the generated code
            from ChatCAD.cad_executor import execute_code
            success, output = execute_code(code)

            if success:
                self.add_message("assistant", explanation, code=code)
            else:
                self.add_message(
                    "assistant",
                    f"{explanation}\n\n⚠️ Execution error:\n{output}",
                    code=code,
                )
                # Auto-retry: send error back to AI
                self._auto_fix(code, output)
        else:
            self.add_message("assistant", explanation)

        self.input_field.setFocus()

    def _on_ai_error(self, error_msg):
        self.send_button.setEnabled(True)
        self.input_field.setEnabled(True)
        self.status_label.setVisible(False)
        self.add_message("assistant", f"Error: {error_msg}")
        self.input_field.setFocus()

    def _auto_fix(self, failed_code, error):
        """Send execution error back to AI for auto-correction."""
        fix_prompt = (
            f"The code you generated failed with this error:\n"
            f"```\n{error}\n```\n"
            f"Please fix the code."
        )
        self.status_label.setText("Fixing...")
        self.status_label.setVisible(True)
        self.send_button.setEnabled(False)

        self._worker = AIWorker(self._get_engine(), fix_prompt)
        self._worker.finished.connect(self._on_fix_response)
        self._worker.error.connect(self._on_ai_error)
        self._worker.start()

    def _on_fix_response(self, explanation, code):
        self.send_button.setEnabled(True)
        self.status_label.setVisible(False)

        if code:
            from ChatCAD.cad_executor import execute_code
            success, output = execute_code(code)
            status = "" if success else f"\n\n⚠️ Still failing:\n{output}"
            self.add_message(
                "assistant", f"(auto-fix) {explanation}{status}", code=code
            )
        else:
            self.add_message("assistant", f"(auto-fix) {explanation}")

        self.input_field.setEnabled(True)
        self.input_field.setFocus()

    def add_message(self, role, text, code=None):
        msg = ChatMessage(role, text, code=code, parent=self.messages_widget)
        self.messages_layout.addWidget(msg)
        # Scroll to bottom
        QtCore.QTimer.singleShot(
            50,
            lambda: self.scroll_area.verticalScrollBar().setValue(
                self.scroll_area.verticalScrollBar().maximum()
            ),
        )

    def _clear_chat(self):
        while self.messages_layout.count():
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        # Reset conversation history
        if self._engine:
            self._engine.clear_history()


class AIWorker(QtCore.QThread):
    """Background thread for AI API calls."""

    finished = QtCore.Signal(str, str)  # explanation, code
    error = QtCore.Signal(str)

    def __init__(self, engine, prompt):
        super().__init__()
        self.engine = engine
        self.prompt = prompt

    def run(self):
        try:
            explanation, code = self.engine.chat(self.prompt)
            self.finished.emit(explanation, code or "")
        except Exception as e:
            self.error.emit(str(e))


def show_panel():
    """Show the chat panel dock widget."""
    global _panel_instance
    mw = Gui.getMainWindow()

    if _panel_instance is None:
        _panel_instance = ChatPanel(mw)
        mw.addDockWidget(QtCore.Qt.RightDockWidgetArea, _panel_instance)
    else:
        _panel_instance.setVisible(True)
        _panel_instance.raise_()


def toggle_panel():
    """Toggle the chat panel visibility."""
    global _panel_instance
    if _panel_instance is None:
        show_panel()
    else:
        _panel_instance.setVisible(not _panel_instance.isVisible())
