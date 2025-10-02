"""Code editor with completion support."""

from typing import Any

from qtpy.QtCore import QStringListModel, Qt
from qtpy.QtGui import QKeyEvent, QTextCursor
from qtpy.QtWidgets import QCompleter, QPlainTextEdit

from ..core import CompletionEngine


class CodeEditorWidget(QPlainTextEdit):
    """QPlainTextEdit with code completion support."""

    def __init__(self, parent=None):
        super().__init__(parent)

        # Completion engine is set externally by language support
        self._completion_engine: CompletionEngine | None = None
        self._completion_context: dict[str, Any] = {}
        self._current_completions = []  # Store current completion items

        # Completion state tracking
        self._completion_active = False
        self._completion_start_pos = -1
        self._completion_line = -1
        self._completion_column = -1
        self._last_key_was_navigation = False

        # Set up completer
        self._completer: QCompleter | None = None
        self._setup_completer()

    def set_completion_engine(self, engine: CompletionEngine | None):
        """Set the completion engine for this editor."""
        self._completion_engine = engine

    def _setup_completer(self):
        """Set up the QCompleter for code completion."""
        self._completer = QCompleter(self)
        self._completer.setWidget(self)
        self._completer.setCompletionMode(QCompleter.PopupCompletion)
        self._completer.setCaseSensitivity(Qt.CaseInsensitive)

        # Connect completion selection
        self._completer.activated.connect(self._on_completion_activated)

        # Connect cursor position changes to end completion if cursor moves
        self.cursorPositionChanged.connect(self._on_cursor_position_changed)

    def set_completion_context(self, context: dict[str, Any]):
        """Set the context for completions (e.g., napari viewer)."""
        self._completion_context = context

    def _on_cursor_position_changed(self):
        """Handle cursor position changes during completion."""
        if not self._completion_active:
            return

        # Only end completion session if the last key was a navigation key
        if self._last_key_was_navigation:
            self._end_completion_session()
            if self._completer:
                self._completer.popup().hide()
            return

        cursor = self.textCursor()
        current_line = cursor.blockNumber()

        # End completion if cursor moves to different line (e.g., Enter key)
        if current_line != self._completion_line:
            self._end_completion_session()
            if self._completer:
                self._completer.popup().hide()

    def _on_completion_activated(self, completion_text: str):
        """Handle completion activation (clicked or selected)."""
        # Find the completion item that matches the text
        for completion in self._current_completions:
            if completion.text == completion_text:
                # Use complete_text (suffix to append) or fall back to full text
                suffix = completion.complete_text or completion.text
                self._insert_completion(suffix)
                break
        else:
            # Fallback to the provided text if no match found
            self._insert_completion(completion_text)

        # End completion session
        self._end_completion_session()

    def _insert_completion(self, completion_text: str):
        """Insert the selected completion."""
        if not self._completer:
            return

        cursor = self.textCursor()
        current_text = self.toPlainText()
        pos = cursor.position()

        # Smart duplicate detection: check if we're about to create a duplicate
        # Look backwards from cursor to see if completion_text is already there
        if pos >= len(completion_text):
            preceding_text = current_text[pos - len(completion_text) : pos]
            if preceding_text == completion_text:
                # This would create a duplicate, don't insert
                return

        # Also check if we're inserting something that's already partially typed
        # For example, user typed "rand" and selects "rand" → don't duplicate
        word_start = pos
        while word_start > 0 and (
            current_text[word_start - 1].isalnum()
            or current_text[word_start - 1] == "_"
        ):
            word_start -= 1

        current_word = current_text[word_start:pos]
        if current_word and completion_text.startswith(current_word):
            # Insert only the suffix that's not already typed
            suffix = completion_text[len(current_word) :]
            cursor.insertText(suffix)
        else:
            # Insert the full completion
            cursor.insertText(completion_text)

        self.setTextCursor(cursor)

    def _end_completion_session(self):
        """End the current completion session."""
        self._completion_active = False
        self._completion_start_pos = -1
        self._completion_line = -1
        self._completion_column = -1
        self._current_completions = []
        self._last_key_was_navigation = False

    def _update_active_completions(self):
        """Update completions during an active completion session."""
        if not self._completion_active or not self._completion_engine:
            return

        # Recalculate completions with current text state
        cursor = self.textCursor()
        current_line = cursor.blockNumber()
        current_column = cursor.columnNumber()

        # Only update if we're still on the same line and moving forward/backward
        if current_line != self._completion_line:
            self._end_completion_session()
            return

        # Get current source text
        source = self.toPlainText()

        # Get fresh completions
        completions = self._completion_engine.get_completions(
            source, current_line, current_column, self._completion_context
        )

        if not completions:
            self._completer.popup().hide()
            self._end_completion_session()
            return

        # Update stored completions
        self._current_completions = completions

        # Update completer model
        completion_texts = [item.text for item in completions]
        model = QStringListModel(completion_texts)
        self._completer.setModel(model)

        # Update prefix for filtering
        prefix = self._get_word_under_cursor()
        self._completer.setCompletionPrefix(prefix)

        # Keep popup visible with updated completions
        if completion_texts and not self._completer.popup().isVisible():
            # Re-show popup if it was hidden but we have completions
            popup = self._completer.popup()
            cursor_rect = self.cursorRect()
            cursor_rect.setWidth(
                popup.sizeHintForColumn(0)
                + popup.verticalScrollBar().sizeHint().width()
            )
            self._completer.complete(cursor_rect)

    def _get_word_under_cursor(self) -> str:
        """Get the word under the cursor for completion."""
        cursor = self.textCursor()

        # Select the word under cursor
        cursor.select(QTextCursor.WordUnderCursor)
        return cursor.selectedText()

    def _trigger_completion(self):
        """Trigger code completion."""
        if not self._completer or not self._completion_engine:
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
            self._end_completion_session()
            return

        # Store completions for proper selection handling
        self._current_completions = completions

        # Track completion session state
        self._completion_active = True
        self._completion_start_pos = cursor.position()
        self._completion_line = line
        self._completion_column = column

        # Extract completion texts
        completion_texts = [item.text for item in completions]

        # Update completer model
        model = QStringListModel(completion_texts)
        self._completer.setModel(model)

        # Set completion prefix (use word under cursor for filtering)
        prefix = self._get_word_under_cursor()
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
        # Track navigation keys for cursor position change handler
        self._last_key_was_navigation = event.key() in (
            Qt.Key_Left,
            Qt.Key_Right,
            Qt.Key_Home,
            Qt.Key_End,
            Qt.Key_PageUp,
            Qt.Key_PageDown,
        )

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
                        # Use complete_text (suffix to append) or fall back to full text
                        suffix = (
                            selected_completion.complete_text
                            or selected_completion.text
                        )
                        self._insert_completion(suffix)

                popup.hide()
                self._end_completion_session()
                return
            elif event.key() == Qt.Key_Escape:
                # Hide popup
                self._completer.popup().hide()
                self._end_completion_session()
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

        # Handle completion session updates
        if (
            self._completion_active
            and self._completer
            and self._completer.popup().isVisible()
            and (
                event.text().isalnum()
                or event.text() == "_"
                or event.key() == Qt.Key_Backspace
                or event.key() == Qt.Key_Delete
            )
        ):
            # Update completions with current text
            self._update_active_completions()
            return

        # Auto-trigger completion after typing certain characters
        if event.text() in (".",):
            self._trigger_completion()
        elif (
            (event.text().isalnum() or event.text() == "_")
            and self._completer
            and self._completer.popup().isVisible()
        ):
            # This case is now handled by the active completion logic above
            pass
