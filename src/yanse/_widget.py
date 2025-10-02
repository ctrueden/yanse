"""Script editor widget for napari."""

from pathlib import Path

from magicgui import magic_factory
from qtpy.QtCore import QThread, Qt, Signal
from qtpy.QtGui import QFont
from qtpy.QtWidgets import (
    QComboBox,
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


class SciJavaLanguageLoader(QThread):
    """Background thread for loading SciJava languages."""

    # Signal emitted when languages are loaded: (success, languages, error_msg)
    languages_loaded = Signal(bool, list, str)

    def run(self):
        """Load SciJava languages in background."""
        try:
            from .scijava import discover_scijava_languages

            languages = discover_scijava_languages()

            if languages:
                self.languages_loaded.emit(True, languages, "")
            else:
                self.languages_loaded.emit(
                    False,
                    [],
                    "No SciJava languages found. Is ImageJ/Fiji installed?",
                )
        except Exception as e:  # noqa: BLE001
            self.languages_loaded.emit(False, [], str(e))


class ScriptEditorWidget(QWidget):
    """A script editor widget for napari."""

    def __init__(
        self, napari_viewer=None, language: LanguageSupport | None = None
    ):
        super().__init__()
        self.viewer = napari_viewer
        self.current_file = None

        # Track SciJava loading state
        self._scijava_loader = None
        self._scijava_loading = False

        # Discover available languages
        self.available_languages = self._discover_languages()

        # Set language support (default to Python)
        self.language = language or self._get_default_language()

        self.setMinimumSize(400, 300)
        self.init_ui()

    def _discover_languages(self) -> list[LanguageSupport]:
        """Discover all available language implementations."""
        languages = []

        # Always include Python
        languages.append(PythonLanguageSupport())

        # NOTE: SciJava language discovery is expensive (JVM init)
        # We'll discover them lazily when user requests language switching
        # For now, just check if scijava is available without initializing
        try:
            import imagej  # noqa: F401

            # Mark that SciJava is available, but don't initialize yet
            self._scijava_available = True
        except ImportError:
            self._scijava_available = False

        return languages

    def _get_default_language(self) -> LanguageSupport:
        """Get the default language (Python if available)."""
        for lang in self.available_languages:
            if lang.name == "Python":
                return lang
        # Fallback to first available language
        return (
            self.available_languages[0]
            if self.available_languages
            else PythonLanguageSupport()
        )

    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout()

        # Top bar with file info and language selector
        top_bar = QHBoxLayout()

        # File info label
        self.file_label = QLabel("No file loaded")
        self.file_label.setStyleSheet("font-weight: bold; padding: 5px;")
        top_bar.addWidget(self.file_label)

        # Spacer
        top_bar.addStretch()

        # Language selector
        lang_label = QLabel("Language:")
        top_bar.addWidget(lang_label)

        self.language_selector = QComboBox()
        for lang in self.available_languages:
            self.language_selector.addItem(lang.name)

        # Add SciJava option if available (will lazy-load languages)
        if hasattr(self, "_scijava_available") and self._scijava_available:
            self.language_selector.addItem("SciJava Languages...")

        # Set current language
        current_index = next(
            (
                i
                for i, lang in enumerate(self.available_languages)
                if lang.name == self.language.name
            ),
            0,
        )
        self.language_selector.setCurrentIndex(current_index)
        self.language_selector.currentIndexChanged.connect(
            self._on_language_changed
        )
        top_bar.addWidget(self.language_selector)

        layout.addLayout(top_bar)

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

    def _on_language_changed(self, index: int):
        """Handle language selection change."""
        if index < 0:
            return

        # Check if user selected "SciJava Languages..." option
        if (
            hasattr(self, "_scijava_available")
            and self._scijava_available
            and index == len(self.available_languages)
        ):
            # Lazy-load SciJava languages
            self._load_scijava_languages()
            return

        if index >= len(self.available_languages):
            return

        # Get selected language
        new_language = self.available_languages[index]

        # Don't switch if already using this language
        if new_language.name == self.language.name:
            return

        # Save current editor content
        current_text = self.editor.toPlainText()

        # Update language
        self.language = new_language

        # Recreate highlighter for new language
        if hasattr(self, "highlighter"):
            # Disconnect old highlighter
            self.highlighter.setDocument(None)

        self.highlighter = self.language.create_highlighter(
            self.editor.document()
        )

        # Update completion engine
        completion_engine = self.language.create_completion_engine()
        self.editor.set_completion_engine(completion_engine)

        # Restore editor content
        self.editor.setPlainText(current_text)

        # Update UI
        self.output.setPlainText(
            f"Switched to {self.language.name} language mode"
        )

    def _load_scijava_languages(self):
        """Lazy-load SciJava languages in background when requested."""
        # Prevent multiple simultaneous loads
        if self._scijava_loading:
            return

        self._scijava_loading = True
        self.output.setPlainText(
            "Loading SciJava languages (initializing JVM)..."
        )

        # Disable the dropdown while loading
        self.language_selector.setEnabled(False)

        # Start background thread
        self._scijava_loader = SciJavaLanguageLoader()
        self._scijava_loader.languages_loaded.connect(
            self._on_scijava_languages_loaded
        )
        self._scijava_loader.start()

    def _on_scijava_languages_loaded(
        self, success: bool, languages: list, error_msg: str
    ):
        """Handle completion of SciJava language loading."""
        self._scijava_loading = False
        self.language_selector.setEnabled(True)

        if success:
            # Add languages to available list
            self.available_languages.extend(languages)

            # Update combo box
            # Remove the "SciJava Languages..." placeholder
            self.language_selector.removeItem(
                self.language_selector.count() - 1
            )

            # Add actual languages
            for lang in languages:
                self.language_selector.addItem(lang.name)

            # Mark as loaded
            self._scijava_available = False  # Don't show placeholder again

            self.output.setPlainText(
                f"Loaded {len(languages)} SciJava languages. Select one from the dropdown."
            )
        else:
            # Show error message
            self.output.setPlainText(
                f"Failed to load SciJava languages: {error_msg}"
            )
            # Reset selector to Python
            self.language_selector.setCurrentIndex(0)


# Create the magic factory widget
@magic_factory
def create_script_editor_widget() -> ScriptEditorWidget:
    """Create a script editor widget."""
    return ScriptEditorWidget()
