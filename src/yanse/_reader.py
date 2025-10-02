"""File reader for yanse script editor plugin."""

from pathlib import Path
from typing import TYPE_CHECKING

from .python import PythonLanguageSupport

if TYPE_CHECKING:
    from napari.types import LayerData


def get_python_reader(path: str) -> "callable | None":
    """Return a reader function for Python files.

    This function checks if the given path is a Python file and returns
    a reader function that will open it in the yanse script editor.

    Parameters
    ----------
    path : str
        Path to the file to be opened.

    Returns
    -------
    callable or None
        Reader function if the file is a Python file, None otherwise.
    """
    if not path.endswith(".py"):
        return None

    return open_python_in_editor


def open_python_in_editor(path: str) -> list["LayerData"]:
    """Open a Python file in the yanse script editor.

    This function loads the content of a Python file into the yanse
    script editor widget. If the script editor is not currently open,
    it will be created and shown.

    Parameters
    ----------
    path : str
        Path to the Python file to be opened.

    Returns
    -------
    list[LayerData]
        Empty list as required by napari reader API (we don't create layers).
    """
    from napari.viewer import current_viewer

    from ._widget import ScriptEditorWidget

    try:
        viewer = current_viewer()

        # Look for existing script editor widget in the dock widgets
        script_editor = None
        script_dock = None

        # Check if script editor is already open
        for _dock_name, dock_widget in viewer.window._dock_widgets.items():
            widget = dock_widget.widget()
            if isinstance(widget, ScriptEditorWidget):
                script_editor = widget
                script_dock = dock_widget
                break

        # If no script editor found, create a new one using the plugin system
        if script_editor is None:
            # Use napari's plugin system to create the widget with Python support
            try:
                # Try to get the widget from the plugin system
                language = PythonLanguageSupport()
                script_editor = ScriptEditorWidget(viewer, language=language)
                dock_widget = viewer.window.add_dock_widget(
                    script_editor, name="Script Editor", area="right"
                )
                script_dock = dock_widget
            except Exception:  # noqa: BLE001
                # Fallback: create widget directly
                language = PythonLanguageSupport()
                script_editor = ScriptEditorWidget(viewer, language=language)
                script_dock = viewer.window.add_dock_widget(
                    script_editor, name="Script Editor", area="right"
                )

        # Load the file content
        file_path = Path(path)
        try:
            content = file_path.read_text(encoding="utf-8")
            script_editor.editor.setPlainText(content)
            script_editor.current_file = file_path
            script_editor.file_label.setText(f"File: {file_path.name}")
            script_editor.output.setPlainText(f"Loaded: {path}")

            # Bring the script editor to front
            if script_dock:
                script_dock.show()
                script_dock.raise_()

        except Exception as e:  # noqa: BLE001
            # If we have a script editor, show the error in its output
            if script_editor:
                script_editor.output.setPlainText(f"Error loading file: {e}")
            # Re-raise for napari to handle
            raise

    except Exception as e:  # noqa: BLE001
        # If anything fails, let napari know
        from napari.utils.notifications import show_error

        show_error(f"Failed to open Python file in script editor: {e}")

    # Return empty list as we don't create any layers
    return [(None,)]
