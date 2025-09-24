"""Code editor with completion support."""

from typing import Any

from qtpy.QtCore import QStringListModel, Qt
from qtpy.QtGui import QKeyEvent, QTextCursor
from qtpy.QtWidgets import QCompleter, QPlainTextEdit

from ._completion import create_completion_engine


class CodeEditorWidget(QPlainTextEdit):
    """QPlainTextEdit with code completion support."""

    def __init__(self, parent=None):
        super().__init__(parent)

        # Initialize completion engine
        self._completion_engine = create_completion_engine()
        self._completion_context: dict[str, Any] = {}
        self._current_completions = []  # Store current completion items

        # Set up completer
        self._completer: QCompleter | None = None
        self._setup_completer()

    def _setup_completer(self):
        """Set up the QCompleter for code completion."""
        self._completer = QCompleter(self)
        self._completer.setWidget(self)
        self._completer.setCompletionMode(QCompleter.PopupCompletion)
        self._completer.setCaseSensitivity(Qt.CaseInsensitive)

        # Connect completion selection
        self._completer.activated.connect(self._on_completion_activated)

    def set_completion_context(self, context: dict[str, Any]):
        """Set the context for completions (e.g., napari viewer)."""
        self._completion_context = context

    def _on_completion_activated(self, completion_text: str):
        """Handle completion activation (clicked or selected)."""
        # Find the completion item that matches the text
        for completion in self._current_completions:
            if completion.text == completion_text:
                actual_text = completion.complete_text or completion.text
                self._insert_completion(actual_text)
                break
        else:
            # Fallback to the provided text if no match found
            self._insert_completion(completion_text)

        # Clear stored completions
        self._current_completions = []

    def _insert_completion(self, completion_text: str):
        """Insert the selected completion."""
        if not self._completer:
            return

        cursor = self.textCursor()

        # Get the completion prefix length
        prefix_length = len(self._completer.completionPrefix())

        # Insert the completion
        cursor.movePosition(
            QTextCursor.Left, QTextCursor.KeepAnchor, prefix_length
        )
        cursor.insertText(completion_text)

        self.setTextCursor(cursor)

    def _get_word_under_cursor(self) -> str:
        """Get the word under the cursor for completion."""
        cursor = self.textCursor()

        # Select the word under cursor
        cursor.select(QTextCursor.WordUnderCursor)
        return cursor.selectedText()

    def _get_completion_prefix(self) -> str:
        """Get the prefix for completion matching."""
        cursor = self.textCursor()

        # Move to start of current word
        cursor.movePosition(QTextCursor.StartOfWord, QTextCursor.MoveAnchor)
        end_cursor = self.textCursor()

        # Select from start of word to cursor position
        cursor.setPosition(end_cursor.position(), QTextCursor.KeepAnchor)

        return cursor.selectedText()

    def _trigger_completion(self):
        """Trigger code completion."""
        if not self._completer:
            return

        # Get cursor position
        cursor = self.textCursor()
        line = cursor.blockNumber()
        column = cursor.columnNumber()

        # Get source text
        source = self.toPlainText()

        # Get completions from engine
        completions = self._completion_engine.get_completions(
            source, line, column, self._completion_context
        )

        if not completions:
            self._completer.popup().hide()
            self._current_completions = []
            return

        # Store completions for proper selection handling
        self._current_completions = completions

        # Extract completion texts
        completion_texts = [item.text for item in completions]

        # Update completer model
        model = QStringListModel(completion_texts)
        self._completer.setModel(model)

        # Set completion prefix
        prefix = self._get_completion_prefix()
        self._completer.setCompletionPrefix(prefix)

        # Position and show popup
        popup = self._completer.popup()
        if popup:
            # Get cursor rectangle for positioning
            cursor_rect = self.cursorRect()
            cursor_rect.setWidth(
                popup.sizeHintForColumn(0)
                + popup.verticalScrollBar().sizeHint().width()
            )

            self._completer.complete(cursor_rect)

            # Select first item if available
            if completion_texts:
                popup.setCurrentIndex(model.index(0, 0))

    def keyPressEvent(self, event: QKeyEvent):
        """Handle key press events for completion."""
        if self._completer and self._completer.popup().isVisible():
            # Handle completion popup navigation
            if event.key() in (Qt.Key_Enter, Qt.Key_Return, Qt.Key_Tab):
                # Accept current completion using the selected index
                popup = self._completer.popup()
                current_index = popup.currentIndex()

                if current_index.isValid() and self._current_completions:
                    # Get the selected completion item
                    row = current_index.row()
                    if 0 <= row < len(self._current_completions):
                        selected_completion = self._current_completions[row]
                        completion_text = (
                            selected_completion.complete_text
                            or selected_completion.text
                        )
                        self._insert_completion(completion_text)

                popup.hide()
                self._current_completions = []
                return
            elif event.key() == Qt.Key_Escape:
                # Hide popup
                self._completer.popup().hide()
                self._current_completions = []
                return
            elif event.key() in (Qt.Key_Up, Qt.Key_Down):
                # Let completer handle navigation
                self._completer.popup().keyPressEvent(event)
                return

        # Handle completion trigger
        if (
            event.key() == Qt.Key_Space
            and event.modifiers() == Qt.ControlModifier
        ):
            # Ctrl+Space triggers completion
            self._trigger_completion()
            return

        # Call parent implementation
        super().keyPressEvent(event)

        # Auto-trigger completion after typing certain characters
        if event.text() in (".",):
            self._trigger_completion()
        elif (
            (event.text().isalnum() or event.text() == "_")
            and self._completer
            and self._completer.popup().isVisible()
        ):
            # Update completion as user types
            self._trigger_completion()
