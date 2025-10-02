"""Language support abstraction."""

from abc import ABC, abstractmethod
from typing import Any


class LanguageSupport(ABC):
    """Abstract base class for language implementations."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the language name (e.g., 'Python', 'JavaScript')."""

    @property
    @abstractmethod
    def file_extensions(self) -> list[str]:
        """Return supported file extensions (e.g., ['.py'])."""

    @abstractmethod
    def create_highlighter(self, document):
        """Create a syntax highlighter for the given Qt document.

        Args:
            document: QTextDocument to attach the highlighter to

        Returns:
            QSyntaxHighlighter instance or None if not supported
        """

    @abstractmethod
    def create_completion_engine(self):
        """Create a completion engine for this language.

        Returns:
            CompletionEngine instance
        """

    @abstractmethod
    def execute_code(
        self,
        code: str,
        namespace: dict[str, Any] | None = None,
        file_path: str | None = None,
    ) -> tuple[bool, str]:
        """Execute code in this language.

        Args:
            code: Source code to execute
            namespace: Variables to make available during execution
            file_path: Optional file path for __file__ context

        Returns:
            Tuple of (success: bool, message: str)
        """
