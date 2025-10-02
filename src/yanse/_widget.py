"""Script editor widget for napari."""

from pathlib import Path

from magicgui import magic_factory
from qtpy.QtCore import Qt
from qtpy.QtGui import QFont
from qtpy.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .core import LanguageSupport
from .python import PythonLanguageSupport
from .qt import CodeEditorWidget


class ScriptEditorWidget(QWidget):
    """A script editor widget for napari."""

    def __init__(
        self, napari_viewer=None, language: LanguageSupport | None = None
    ):
        super().__init__()
        self.viewer = napari_viewer
        self.current_file = None

        # Set language support (default to Python)
        self.language = language or PythonLanguageSupport()

        self.setMinimumSize(400, 300)
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout()

        # File info label
        self.file_label = QLabel("No file loaded")
        self.file_label.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(self.file_label)

        # Splitter for editor and output
        splitter = QSplitter(Qt.Vertical)

        # Code editor with completion support
        self.editor = CodeEditorWidget()
        font = QFont("Consolas", 12)  # Monospace font
        if not font.exactMatch():
            font = QFont("Monaco", 12)  # macOS fallback
        if not font.exactMatch():
            font = QFont("Courier", 12)  # Universal fallback
        self.editor.setFont(font)
        self.editor.setPlainText(
            "# Write your Python script here\n# Use 'viewer' to access the napari viewer\n# Press Ctrl+Space for code completion\n\nimport numpy as np\n\n# Example: add a random image layer\n# data = np.random.random((100, 100))\n# viewer.add_image(data, name='Random Image')"
        )

        # Set up syntax highlighting from language support
        self.highlighter = self.language.create_highlighter(
            self.editor.document()
        )

        # Set up completion engine from language support
        completion_engine = self.language.create_completion_engine()
        self.editor.set_completion_engine(completion_engine)

        # Set up completion context with napari viewer
        if self.viewer:
            self.editor.set_completion_context({"viewer": self.viewer})

        splitter.addWidget(self.editor)

        # Output area (for future use)
        self.output = QPlainTextEdit()
        self.output.setFont(font)
        self.output.setReadOnly(True)
        self.output.setMaximumHeight(100)
        self.output.setPlainText("Output will appear here...")
        splitter.addWidget(self.output)

        layout.addWidget(splitter)

        # Button layout
        button_layout = QHBoxLayout()

        # Load file button
        self.load_btn = QPushButton("Load File")
        self.load_btn.clicked.connect(self.load_file)
        button_layout.addWidget(self.load_btn)

        # Save file button
        self.save_btn = QPushButton("Save File")
        self.save_btn.clicked.connect(self.save_file)
        button_layout.addWidget(self.save_btn)

        # Run button
        self.run_btn = QPushButton("Run Script")
        self.run_btn.clicked.connect(self.run_script)
        self.run_btn.setStyleSheet(
            "background-color: #4CAF50; color: white; font-weight: bold;"
        )
        button_layout.addWidget(self.run_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    def load_file(self):
        """Load a file into the editor."""
        # Build file filter based on language extensions
        extensions = " ".join(
            f"*{ext}" for ext in self.language.file_extensions
        )
        file_filter = (
            f"{self.language.name} Files ({extensions});;All Files (*)"
        )

        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Open {self.language.name} File", "", file_filter
        )

        if file_path:
            try:
                with open(file_path, encoding="utf-8") as file:
                    content = file.read()
                    self.editor.setPlainText(content)
                    self.current_file = Path(file_path)
                    self.file_label.setText(f"File: {self.current_file.name}")
                    self.output.setPlainText(f"Loaded: {file_path}")
            except Exception as e:  # noqa: BLE001
                QMessageBox.critical(
                    self, "Error", f"Failed to load file: {e}"
                )

    def save_file(self):
        """Save the current editor content to a file."""
        if self.current_file:
            file_path = str(self.current_file)
        else:
            # Build file filter based on language extensions
            extensions = " ".join(
                f"*{ext}" for ext in self.language.file_extensions
            )
            file_filter = (
                f"{self.language.name} Files ({extensions});;All Files (*)"
            )

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                f"Save {self.language.name} File",
                "",
                file_filter,
            )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as file:
                    file.write(self.editor.toPlainText())
                    self.current_file = Path(file_path)
                    self.file_label.setText(f"File: {self.current_file.name}")
                    self.output.setPlainText(f"Saved: {file_path}")
            except Exception as e:  # noqa: BLE001
                QMessageBox.critical(
                    self, "Error", f"Failed to save file: {e}"
                )

    def run_script(self):
        """Execute the script in the editor."""
        code = self.editor.toPlainText()

        # Disable run button during execution
        self.run_btn.setEnabled(False)
        self.output.setPlainText("Running script...")

        try:
            # Build namespace for execution
            namespace = {}
            if self.viewer:
                namespace["viewer"] = self.viewer

            # Execute using language support
            success, message = self.language.execute_code(
                code,
                namespace=namespace,
                file_path=str(self.current_file)
                if self.current_file
                else None,
            )

            self.output.setPlainText(message)

        except Exception as e:  # noqa: BLE001
            self.output.setPlainText(f"Unexpected error: {e}")
        finally:
            self.run_btn.setEnabled(True)

    def set_viewer(self, viewer):
        """Set the napari viewer and update completion context."""
        self.viewer = viewer
        if hasattr(self.editor, "set_completion_context"):
            self.editor.set_completion_context({"viewer": viewer})


# Create the magic factory widget
@magic_factory
def create_script_editor_widget() -> ScriptEditorWidget:
    """Create a script editor widget."""
    return ScriptEditorWidget()
