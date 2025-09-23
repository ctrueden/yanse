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

## Technical Architecture

### Key Files
- `src/yanse/_widget.py` - Main ScriptEditorWidget class
- `src/yanse/_syntax_highlighter.py` - Python syntax highlighting implementation
- `src/yanse/napari.yaml` - Plugin manifest for napari discovery
- `pyproject.toml` - Project configuration and dependencies

### Dependencies
- `qtpy` - Qt abstraction layer
- `magicgui` - napari widget integration
- `pygments` - Syntax highlighting tokenization
- `napari[pyqt6]` - Development dependency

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
- Ready for user testing and feedback
- Future enhancements could include: line numbers, find/replace, code completion
