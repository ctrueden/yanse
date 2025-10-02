"""Python language support implementation."""

from typing import Any

from ..core import LanguageSupport
from .completion import create_python_completion_engine
from .executor import PythonExecutor
from .highlighter import PygmentsPythonHighlighter


class PythonLanguageSupport(LanguageSupport):
    """Python language implementation."""

    @property
    def name(self) -> str:
        """Return the language name."""
        return "Python"

    @property
    def file_extensions(self) -> list[str]:
        """Return supported file extensions."""
        return [".py"]

    def create_highlighter(self, document):
        """Create a Python syntax highlighter.

        Args:
            document: QTextDocument to attach the highlighter to

        Returns:
            PygmentsPythonHighlighter instance
        """
        return PygmentsPythonHighlighter(document)

    def create_completion_engine(self):
        """Create a Python completion engine.

        Returns:
            CompletionEngine instance (Jedi or NoOp fallback)
        """
        return create_python_completion_engine()

    def execute_code(
        self,
        code: str,
        namespace: dict[str, Any] | None = None,
        file_path: str | None = None,
    ) -> tuple[bool, str]:
        """Execute Python code.

        Args:
            code: Python source code to execute
            namespace: Variables to make available during execution
            file_path: Optional file path for __file__ context

        Returns:
            Tuple of (success: bool, message: str)
        """
        return PythonExecutor.execute(code, namespace, file_path)
