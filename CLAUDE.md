# Claude Context for yanse (napari script editor)

## Project Overview
**yanse** (yet another napari script editor) is a simple, dependency-light script editor plugin for napari that provides an embedded Python development environment.

## Current Status
✅ **Fully Functional** - Plugin is working with simple core features implemented including syntax highlighting

## Features Implemented

### ✅ Core Plugin Architecture
- napari plugin using npe2 manifest system
- Unlicensed (avoiding GPL dependencies)
- Uses `QPlainTextEdit` for lightweight text editing
- File load/save functionality with Python file filtering
- Script execution environment with napari viewer access

### ✅ Syntax Highlighting
- Custom `PygmentsPythonHighlighter` class using QSyntaxHighlighter + pygments
- Based on BSD-licensed implementations from Jupyter QtConsole and Spyder IDE
- Color scheme: blue keywords, green strings, gray comments, orange numbers, purple built-ins
- Supports Python language constructs: classes, functions, decorators, exceptions, operators
- Proper error handling to prevent highlighting crashes

### ✅ Script Execution
- Thread-safe execution on main thread (prevents macOS Qt crashes)
- Namespace includes napari viewer instance as `viewer` variable
- Error handling and user feedback via output pane
- File context support (`__file__` variable when script is loaded from file)

### ✅ Drag-and-Drop File Handling
- Custom Python file reader plugin for `.py` files
- Competes with built-in Python executor (user choice via dialog)
- Automatically opens/creates script editor when `.py` files are dropped
- Loads file content into editor for editing vs. immediate execution
- Brings script editor to foreground when files are loaded

### ✅ Code Completion (Optional)
- Jedi-based Python code completion with strict separation of concerns
- Graceful fallback when jedi is not available (NoOpCompletionEngine)
- Triggered via Ctrl+Space or automatically after typing '.'
- Context-aware completions with napari viewer access
- Optional dependency: `pip install 'yanse[completion]'` or `uv add --optional completion jedi`

## Technical Architecture

### Key Files
- `src/yanse/_widget.py` - Main ScriptEditorWidget class
- `src/yanse/_syntax_highlighter.py` - Python syntax highlighting implementation
- `src/yanse/_reader.py` - Drag-and-drop file reader for .py files
- `src/yanse/_completion.py` - Code completion engine with jedi integration
- `src/yanse/_code_editor.py` - QPlainTextEdit subclass with completion support
- `src/yanse/napari.yaml` - Plugin manifest for napari discovery
- `pyproject.toml` - Project configuration and dependencies

### Dependencies
- `qtpy` - Qt abstraction layer
- `magicgui` - napari widget integration
- `pygments` - Syntax highlighting tokenization
- `napari[pyqt6]` - Development dependency
- `jedi` - Optional code completion (install via `uv add --optional completion jedi`)

### Dependency Management
- **IMPORTANT**: Use `uv` for all dependency management
- Install dependencies: `uv sync`
- Add dependencies: `uv add <package>`
- Add optional dependencies: `uv add --optional <group> <package>`
- Run commands: `uv run <command>`

### Development Workflow
- **Setup**:
  - Handled automatically by `uv` as needed, so no explict setup needed
  - For manual setup: `uv sync` installs all dev dependencies (linting, testing)
- **Linting**: `make lint` to check code quality
- **Testing**:
  - `make test` - Fast testing with current Python version
  - `make test --tox` - Comprehensive multi-environment testing (Python 3.10-3.13)
- **Clean**: `make clean` to remove build artifacts
- **Build**: `make dist` to create distribution packages

## Implementation Notes

### Thread Safety Fix
- Originally used QThread for script execution
- Switched to main thread execution to prevent Qt crashes on macOS
- Scripts now execute synchronously with proper UI state management

### Syntax Highlighting Attribution
Implementation adapted from permissively-licensed open source projects:
- Jupyter QtConsole PygmentsHighlighter (BSD License)
- Spyder IDE PygmentsSH (MIT License)
- Python Wiki QSyntaxHighlighter examples (Modified BSD License)

## Testing & Usage
- Plugin integrates with napari's plugin system
- Accessible via `Plugins > yanse: Script Editor`
- Successfully tested with script execution and layer manipulation
- Test file available: `test_highlighting.py`

## Project Context
- Created as alternative to existing napari-script-editor (avoiding name conflict)
- Focused on simplicity and minimal dependencies
- No official release yet - currently in development/testing phase
- Repository: https://github.com/ctrueden/yanse

## Development Status
- All planned core features implemented
- Code completion system implemented with optional jedi dependency
- Ready for user testing and feedback
- Future enhancements could include: line numbers, find/replace, signature help
