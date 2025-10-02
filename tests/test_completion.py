"""Tests for code completion functionality."""

import pytest

from yanse.core import CompletionItem
from yanse.python.completion import (
    JediCompletionEngine,
    NoOpCompletionEngine,
    create_python_completion_engine,
)


class TestCompletionItem:
    """Test CompletionItem namedtuple."""

    def test_creation(self):
        """Test basic creation."""
        item = CompletionItem("test", "description", "complete_test")
        assert item.text == "test"
        assert item.description == "description"
        assert item.complete_text == "complete_test"

    def test_defaults(self):
        """Test default values."""
        item = CompletionItem("test")
        assert item.text == "test"
        assert item.description == ""
        assert item.complete_text == ""


class TestNoOpCompletionEngine:
    """Test fallback completion engine."""

    def test_returns_empty(self):
        """Test that NoOp engine returns empty completions."""
        engine = NoOpCompletionEngine()
        completions = engine.get_completions("import sys\nsys.", 1, 4)
        assert completions == []


class TestJediCompletionEngine:
    """Test jedi-based completion engine."""

    def test_creation(self):
        """Test engine creation."""
        engine = JediCompletionEngine()
        # Available property should work regardless of jedi installation
        assert isinstance(engine.available, bool)

    @pytest.mark.skipif(not JediCompletionEngine().available, reason="jedi not available")
    def test_basic_completions(self):
        """Test basic completions with jedi."""
        engine = JediCompletionEngine()
        completions = engine.get_completions("import sys\nsys.", 1, 4)

        # Should get some completions for sys module
        assert len(completions) > 0

        # Check completion items structure
        for completion in completions[:3]:  # Just check first few
            assert isinstance(completion, CompletionItem)
            assert completion.text  # Should have text
            # description and complete_text can be empty


class TestCreateCompletionEngine:
    """Test engine factory function."""

    def test_returns_engine(self):
        """Test that factory returns a completion engine."""
        engine = create_python_completion_engine()

        # Should return either Jedi or NoOp engine
        assert isinstance(engine, (JediCompletionEngine, NoOpCompletionEngine))

        # Should be able to call get_completions
        result = engine.get_completions("test", 0, 4)
        assert isinstance(result, list)


class TestCodeEditorCompletion:
    """Test completion insertion behavior."""

    @pytest.mark.gui
    def test_completion_insertion(self, qtbot):
        """Test that completion insertion appends correctly."""
        from qtpy.QtGui import QTextCursor

        from yanse.qt import CodeEditorWidget

        editor = CodeEditorWidget()
        qtbot.addWidget(editor)

        # Test append-only completion behavior
        test_cases = [
            ("np.random.ra", "ndint", "np.random.randint"),
            ("import sys\nsys.ve", "rsion", "import sys\nsys.version"),
            ("variable_na", "me", "variable_name"),
        ]

        for initial_text, suffix, expected_result in test_cases:
            editor.setPlainText(initial_text)
            cursor = editor.textCursor()
            cursor.movePosition(QTextCursor.End)
            editor.setTextCursor(cursor)

            # Simulate completion insertion (append suffix)
            editor._insert_completion(suffix)

            actual_result = editor.toPlainText()
            assert actual_result == expected_result, f"For '{initial_text}' + '{suffix}', expected '{expected_result}' but got '{actual_result}'"
