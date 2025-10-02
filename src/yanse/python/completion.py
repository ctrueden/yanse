"""Python code completion engines."""

from ..core import CompletionEngine, CompletionItem


class JediCompletionEngine(CompletionEngine):
    """Jedi-based completion engine."""

    def __init__(self):
        self._jedi_available = False
        self._jedi = None
        try:
            import jedi

            self._jedi = jedi
            self._jedi_available = True
        except ImportError:
            pass

    @property
    def available(self) -> bool:
        """Check if jedi is available."""
        return self._jedi_available

    def get_completions(
        self,
        source: str,
        line: int,
        column: int,
        namespace: dict | None = None,
    ) -> list[CompletionItem]:
        """Get jedi completions."""
        if not self._jedi_available:
            return []

        try:
            # Create jedi script
            script = self._jedi.Script(code=source)

            # Get completions at position
            completions = script.complete(
                line=line + 1,  # jedi uses 1-based line numbers
                column=column,
            )

            items = []
            for completion in completions:
                # Get description safely
                try:
                    description = completion.description or ""
                except Exception:  # noqa: BLE001
                    description = ""

                # Get complete text safely
                try:
                    complete_text = completion.complete or completion.name
                except Exception:  # noqa: BLE001
                    complete_text = completion.name

                items.append(
                    CompletionItem(
                        text=completion.name,
                        description=description,
                        complete_text=complete_text,
                    )
                )

            return items

        except Exception:  # noqa: BLE001
            # Fail silently if jedi encounters issues
            return []


class NoOpCompletionEngine(CompletionEngine):
    """Fallback completion engine that provides no completions."""

    def get_completions(
        self,
        source: str,
        line: int,
        column: int,
        namespace: dict | None = None,
    ) -> list[CompletionItem]:
        """Return empty completions list."""
        return []


def create_python_completion_engine() -> CompletionEngine:
    """Create the best available Python completion engine."""
    jedi_engine = JediCompletionEngine()
    if jedi_engine.available:
        return jedi_engine
    else:
        return NoOpCompletionEngine()
