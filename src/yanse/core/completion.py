"""Code completion abstractions."""

from abc import ABC, abstractmethod
from typing import NamedTuple


class CompletionItem(NamedTuple):
    """A completion suggestion."""

    text: str
    description: str = ""
    complete_text: str = ""  # Full text to insert (defaults to text if empty)


class CompletionEngine(ABC):
    """Abstract base class for completion engines."""

    @abstractmethod
    def get_completions(
        self,
        source: str,
        line: int,
        column: int,
        namespace: dict | None = None,
    ) -> list[CompletionItem]:
        """Get completion suggestions at the given position.

        Args:
            source: The full source code text
            line: Line number (0-based)
            column: Column number (0-based)
            namespace: Optional namespace for context

        Returns:
            List of completion items
        """
