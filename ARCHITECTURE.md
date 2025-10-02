# yanse Architecture

## Overview

yanse is now designed with strict separation of concerns to support multiple programming languages. The architecture consists of three main layers:

1. **Core** - Language-agnostic abstractions
2. **Language Implementations** - Language-specific logic (Python, etc.)
3. **Qt/GUI** - Qt-specific UI components
4. **Plugin Integration** - napari plugin glue code

## Package Structure

```
yanse/
├── core/                    # Language-agnostic abstractions
│   ├── __init__.py
│   ├── completion.py        # CompletionEngine & CompletionItem ABCs
│   └── language.py          # LanguageSupport ABC
│
├── python/                  # Python language implementation
│   ├── __init__.py
│   ├── completion.py        # JediCompletionEngine, NoOpCompletionEngine
│   ├── executor.py          # PythonExecutor for code execution
│   ├── highlighter.py       # PygmentsPythonHighlighter
│   └── language.py          # PythonLanguageSupport
│
├── qt/                      # Qt/GUI components
│   ├── __init__.py
│   └── code_editor.py       # CodeEditorWidget with completion UI
│
├── _widget.py               # ScriptEditorWidget (main napari widget)
├── _reader.py               # napari file reader plugin
└── napari.yaml              # napari plugin manifest
```

## Core Abstractions

### `LanguageSupport` (ABC)

The main interface that language implementations must provide:

```python
class LanguageSupport(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Language name (e.g., 'Python')"""

    @property
    @abstractmethod
    def file_extensions(self) -> list[str]:
        """Supported file extensions (e.g., ['.py'])"""

    @abstractmethod
    def create_highlighter(self, document):
        """Create a QSyntaxHighlighter for this language"""

    @abstractmethod
    def create_completion_engine(self):
        """Create a CompletionEngine for this language"""

    @abstractmethod
    def execute_code(self, code: str, namespace: dict | None, file_path: str | None):
        """Execute code in this language"""
```

### `CompletionEngine` (ABC)

Interface for code completion:

```python
class CompletionEngine(ABC):
    @abstractmethod
    def get_completions(
        self, source: str, line: int, column: int, namespace: dict | None
    ) -> list[CompletionItem]:
        """Get completion suggestions"""
```

### `CompletionItem` (NamedTuple)

Data structure for completion suggestions:

```python
class CompletionItem(NamedTuple):
    text: str                # Display text
    description: str = ""    # Optional description
    complete_text: str = ""  # Text to insert (defaults to text)
```

## Python Implementation

### `PythonLanguageSupport`

Bundles all Python-specific functionality:
- **Syntax Highlighting**: `PygmentsPythonHighlighter` using Pygments
- **Code Completion**: `JediCompletionEngine` (with `NoOpCompletionEngine` fallback)
- **Code Execution**: `PythonExecutor` using `exec()`

### Components

- **`PythonExecutor`**: Executes Python code with namespace support
- **`PygmentsPythonHighlighter`**: Pygments-based syntax highlighting
- **`JediCompletionEngine`**: Jedi-based intelligent completions
- **`NoOpCompletionEngine`**: Fallback when Jedi is unavailable

## Qt Layer

### `CodeEditorWidget`

Language-agnostic code editor with:
- Completion popup UI
- Keyboard navigation
- Smart completion insertion
- Configurable completion engine

The editor is language-agnostic and works with any `CompletionEngine` implementation.

## Adding a New Language

### Option 1: Standalone Language Implementation

To add support for a new language (e.g., R, Julia):

1. Create a new subpackage: `yanse/<language>/`

2. Implement `LanguageSupport`:
   ```python
   from yanse.core import LanguageSupport

   class RLanguageSupport(LanguageSupport):
       @property
       def name(self) -> str:
           return "R"

       @property
       def file_extensions(self) -> list[str]:
           return [".R", ".r"]

       def create_highlighter(self, document):
           return PygmentsRHighlighter(document)

       def create_completion_engine(self):
           return RCompletionEngine()

       def execute_code(self, code, namespace=None, file_path=None):
           # Implement R execution (e.g., via rpy2)
           pass
   ```

3. Create language-specific components:
   - Highlighter (can use Pygments with appropriate lexer)
   - Completion engine (implement `CompletionEngine` ABC)
   - Executor (language-specific execution logic)

### Option 2: SciJava Language (Automatic)

For JVM languages supported by SciJava (Groovy, JavaScript, Clojure, etc.):

1. Install optional dependencies:
   ```bash
   uv add --optional scijava napari-imagej
   ```

2. Languages are discovered automatically from ImageJ/SciJava:
   ```python
   from yanse.scijava import discover_scijava_languages

   languages = discover_scijava_languages()
   # Returns: [GroovyLanguageSupport, JavaScriptLanguageSupport, ...]
   ```

3. Use in widget (automatic via language selector):
   - Select "SciJava Languages..." from dropdown
   - Wait for JVM initialization
   - Choose from discovered languages (Groovy, JavaScript, etc.)

### Using Custom Languages

```python
from yanse.r import RLanguageSupport

widget = ScriptEditorWidget(
    napari_viewer=viewer,
    language=RLanguageSupport()
)
```

## Benefits of This Architecture

1. **Separation of Concerns**: Qt, language logic, and plugin code are cleanly separated
2. **Extensibility**: New languages can be added without modifying core code
3. **Testability**: Each layer can be tested independently
4. **Reusability**: Core components can be reused across language implementations
5. **Maintainability**: Changes to one language don't affect others

## Migration from Old Structure

The refactoring moved:

- `_completion.py` → `core/completion.py` + `python/completion.py`
- `_syntax_highlighter.py` → `python/highlighter.py`
- `_code_editor.py` → `qt/code_editor.py`
- Execution logic from `_widget.py` → `python/executor.py`

The public API (`_widget.py`, `_reader.py`) remains compatible with existing code.
