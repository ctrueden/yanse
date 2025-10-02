"""SciJava language support implementation."""

from typing import Any

from ..core import LanguageSupport


class SciJavaLanguageSupport(LanguageSupport):
    """Language support for SciJava ScriptLanguage plugins."""

    def __init__(self, script_language, imagej_instance=None):
        """Initialize SciJava language support.

        Args:
            script_language: SciJava ScriptLanguage plugin instance
            imagej_instance: ImageJ gateway instance (optional, for caching)
        """
        self._script_language = script_language
        self._ij = imagej_instance
        self._language_name = None
        self._extensions = None

    @property
    def name(self) -> str:
        """Return the language name from SciJava."""
        if self._language_name is None:
            # Get language name from ScriptLanguage
            self._language_name = str(self._script_language.getLanguageName())
        return self._language_name

    @property
    def file_extensions(self) -> list[str]:
        """Return file extensions from SciJava ScriptLanguage."""
        if self._extensions is None:
            # Get extensions from ScriptLanguage
            java_list = self._script_language.getExtensions()
            # Convert Java list to Python list, ensuring proper string conversion
            self._extensions = [
                f".{str(ext)}" if not str(ext).startswith(".") else str(ext)
                for ext in java_list
            ]
        return self._extensions

    def create_highlighter(self, document):
        """Create syntax highlighter for this language.

        For now, uses Pygments with best-effort lexer matching.
        Future: Bridge to RSyntaxTextArea/LanguageSupport.

        Args:
            document: QTextDocument to attach highlighter to

        Returns:
            QSyntaxHighlighter instance or None
        """
        # Import here to avoid dependency when scijava not installed
        from .highlighter import PygmentsSciJavaHighlighter

        return PygmentsSciJavaHighlighter(document, self.name)

    def create_completion_engine(self):
        """Create completion engine for this language.

        For now, returns no-op engine.
        Future: Bridge to SciJava completion providers.

        Returns:
            CompletionEngine instance
        """
        # Import here to avoid circular dependency
        from ..python.completion import NoOpCompletionEngine

        # TODO: Implement SciJava completion engine
        return NoOpCompletionEngine()

    def execute_code(
        self,
        code: str,
        namespace: dict[str, Any] | None = None,
        file_path: str | None = None,
    ) -> tuple[bool, str]:
        """Execute code using SciJava ScriptService.

        Args:
            code: Source code to execute
            namespace: Variables to make available (converted to Java)
            file_path: Optional file path for script context

        Returns:
            Tuple of (success: bool, message: str)
        """
        if not code.strip():
            return False, "No code to execute."

        try:
            # Get or create ImageJ instance
            if self._ij is None:
                import imagej

                self._ij = imagej.init()

            # Execute script via ImageJ gateway
            # The language name from ScriptLanguage should match
            result = self._ij.py.run_script(self.name.lower(), code)

            # TODO: Handle namespace bindings and return values
            return True, f"Script executed successfully!\nResult: {result}"

        except Exception as e:  # noqa: BLE001
            return False, f"Error: {e}"
