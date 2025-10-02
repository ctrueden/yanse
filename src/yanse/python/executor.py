"""Python code execution."""

from typing import Any


class PythonExecutor:
    """Executor for Python code."""

    @staticmethod
    def execute(
        code: str,
        namespace: dict[str, Any] | None = None,
        file_path: str | None = None,
    ) -> tuple[bool, str]:
        """Execute Python code.

        Args:
            code: Python source code to execute
            namespace: Variables to make available during execution
            file_path: Optional file path for __file__ context

        Returns:
            Tuple of (success: bool, message: str)
        """
        if not code.strip():
            return False, "No code to execute."

        try:
            # Create a namespace for execution
            exec_namespace = {"__name__": "__main__"}
            if file_path:
                exec_namespace["__file__"] = file_path
            if namespace:
                exec_namespace.update(namespace)

            # Execute the code
            exec(code, exec_namespace)
            return True, "Script executed successfully!"

        except Exception as e:  # noqa: BLE001
            return False, f"Error: {e}"
