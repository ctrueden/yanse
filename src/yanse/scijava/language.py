"""SciJava language support implementation."""

import tempfile
from pathlib import Path
from typing import Any
from scyjava import jimport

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
        """Execute code using SciJava module system with parameter dialog support.

        Args:
            code: Source code to execute
            namespace: Variables to make available (including 'viewer')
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

            # Import napari-imagej utilities
            from napari_imagej.utilities._module_utils import (
                execute_function_modally,
                functionify_module_execution,
            )

            # Create a temporary file for the script
            # ScriptInfo requires a file path to determine language
            temp_file = None
            if file_path:
                script_path = file_path
            else:
                # Create temp file with appropriate extension
                ext = self.file_extensions[0] if self.file_extensions else ".txt"
                temp_file = tempfile.NamedTemporaryFile(
                    mode="w", suffix=ext, delete=False, encoding="utf-8"
                )
                temp_file.write(code)
                temp_file.close()
                script_path = temp_file.name

            try:
                # Import Java classes
                from napari_imagej.java import jc

                # Create ScriptInfo from file
                ScriptInfo = jimport("org.scijava.script.ScriptInfo")
                script_info = ScriptInfo(self._ij.context(), str(script_path))

                # Create module from script
                module = script_info.createModule()
                self._ij.context().inject(module)

                # Convert to function with parameter metadata
                viewer = namespace.get("viewer") if namespace else None

                def output_handler(output):
                    """Handle module outputs."""
                    # Add layers to viewer
                    if viewer is not None:
                        from napari.layers import Layer

                        if isinstance(output, Layer):
                            viewer.layers.append(output)

                func, magic_kwargs = functionify_module_execution(
                    output_handler, module, script_info
                )

                # Execute with modal dialog for parameters
                execute_function_modally(
                    self._ij.py.from_java(script_info.getTitle()), func, magic_kwargs
                )

                return True, "Script executed successfully!"

            finally:
                # Clean up temp file
                if temp_file:
                    Path(temp_file.name).unlink(missing_ok=True)

        except ImportError:
            # napari-imagej not available, fall back to simple execution
            return self._execute_simple(code, namespace)
        except Exception as e:  # noqa: BLE001
            import traceback

            traceback.print_exc()
            return False, f"Error: {e}"

    def _execute_simple(
        self, code: str, namespace: dict[str, Any] | None = None
    ) -> tuple[bool, str]:
        """Fallback execution without napari-imagej parameter support."""
        try:
            # Execute script via ImageJ gateway
            result = self._ij.py.run_script(self.name.lower(), code)

            # Handle outputs - convert Java outputs to Python
            outputs = self._ij.py.from_java(result.getOutputs())

            # Build output message
            output_lines = ["Script executed successfully!"]

            # Show return value if present
            if hasattr(result, "getReturnValue") and result.getReturnValue() is not None:
                return_val = self._ij.py.from_java(result.getReturnValue())
                output_lines.append(f"\nReturn value: {return_val}")

            # Show outputs and add compatible ones to napari viewer
            if outputs:
                output_lines.append(f"\nOutputs ({len(outputs)}):")
                viewer = namespace.get("viewer") if namespace else None

                for name, value in outputs.items():
                    # Get type info
                    value_type = type(value).__name__
                    if hasattr(value, "shape"):
                        value_info = f"{value_type} {value.shape}"
                    else:
                        value_info = value_type
                    output_lines.append(f"  {name}: {value_info}")

                    # Add outputs to namespace for access
                    if namespace is not None:
                        namespace[name] = value

                    # Try to add compatible outputs to viewer
                    if viewer is not None:
                        added = self._try_add_to_viewer(viewer, name, value)
                        if added:
                            output_lines.append(f"    → Added to viewer as '{name}'")

            return True, "\n".join(output_lines)

        except Exception as e:  # noqa: BLE001
            return False, f"Error: {e}"

    def _try_add_to_viewer(self, viewer, name: str, value: Any) -> bool:
        """Try to add a value to the napari viewer if it's a compatible type.

        Args:
            viewer: napari viewer instance
            name: Name for the layer
            value: Value to try adding (xarray, napari layer, etc.)

        Returns:
            True if successfully added, False otherwise
        """
        print(f"DEBUG: _try_add_to_viewer called with name={name}, value type={type(value)}")
        print(f"DEBUG: viewer={viewer}")
        print(f"DEBUG: value.__class__={value.__class__}")
        print(f"DEBUG: value.__class__.__name__={value.__class__.__name__}")

        try:
            # napari Layer objects (if napari-imagej converters created one)
            # Use isinstance check for proper type checking
            from napari.layers import Layer

            if isinstance(value, Layer):
                print(f"DEBUG: Detected napari Layer, attempting to append...")
                viewer.layers.append(value)
                print(f"DEBUG: Successfully appended layer")
                return True

            # xarray DataArrays can be added directly as Image layers
            if hasattr(value, "dims") and hasattr(value, "values"):
                print(f"DEBUG: Detected xarray DataArray, attempting to add_image...")
                viewer.add_image(value, name=name)
                print(f"DEBUG: Successfully added xarray as image")
                return True

            # Try adding as image (works for numpy-like arrays)
            if hasattr(value, "shape") and hasattr(value, "__array__"):
                print(f"DEBUG: Detected array-like object, attempting to add_image...")
                viewer.add_image(value, name=name)
                print(f"DEBUG: Successfully added array as image")
                return True

        except Exception as e:  # noqa: BLE001
            # Not a compatible type or failed to add
            print(f"DEBUG: Exception in _try_add_to_viewer: {e}")
            import traceback
            traceback.print_exc()

        print(f"DEBUG: Failed to add to viewer")
        return False
