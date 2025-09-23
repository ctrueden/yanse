"""Python syntax highlighter for Qt using Pygments.

This implementation is adapted from several BSD/MIT licensed open source projects:

- Jupyter QtConsole PygmentsHighlighter (BSD License):
  https://github.com/jupyter/qtconsole/blob/main/qtconsole/pygments_highlighter.py

- Spyder IDE PygmentsSH (MIT License):
  https://github.com/spyder-ide/spyder/blob/master/spyder/utils/syntaxhighlighters.py

- Python Wiki QSyntaxHighlighter example (Modified BSD License):
  https://wiki.python.org/moin/PyQt/Python%20syntax%20highlighting

Special thanks to the Jupyter and Spyder teams for their excellent implementations
that served as the foundation for this syntax highlighter.
"""

from qtpy.QtCore import Qt
from qtpy.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.token import (
    Token, Keyword, Name, Comment, String, Error, Number, Operator,
    Generic, Whitespace, Punctuation, Other, Literal
)


class PygmentsPythonHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for Python code using Pygments."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lexer = PythonLexer()
        self._setup_formats()

    def _setup_formats(self):
        """Set up text formats for different token types."""
        self.formats = {}

        # Keywords (def, class, if, for, etc.)
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor(0, 102, 153))  # Blue
        keyword_format.setFontWeight(QFont.Bold)
        self.formats[Keyword] = keyword_format

        # Built-in functions and constants
        builtin_format = QTextCharFormat()
        builtin_format.setForeground(QColor(153, 51, 153))  # Purple
        self.formats[Name.Builtin] = builtin_format
        self.formats[Name.Builtin.Pseudo] = builtin_format

        # Strings
        string_format = QTextCharFormat()
        string_format.setForeground(QColor(0, 153, 51))  # Green
        self.formats[String] = string_format
        self.formats[String.Double] = string_format
        self.formats[String.Single] = string_format
        self.formats[String.Doc] = string_format

        # Comments
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor(128, 128, 128))  # Gray
        comment_format.setFontItalic(True)
        self.formats[Comment] = comment_format
        self.formats[Comment.Single] = comment_format
        self.formats[Comment.Multiline] = comment_format

        # Numbers
        number_format = QTextCharFormat()
        number_format.setForeground(QColor(204, 102, 0))  # Orange
        self.formats[Number] = number_format
        self.formats[Number.Integer] = number_format
        self.formats[Number.Float] = number_format

        # Operators
        operator_format = QTextCharFormat()
        operator_format.setForeground(QColor(102, 102, 102))  # Dark gray
        operator_format.setFontWeight(QFont.Bold)
        self.formats[Operator] = operator_format

        # Class names
        class_format = QTextCharFormat()
        class_format.setForeground(QColor(51, 102, 153))  # Blue-green
        class_format.setFontWeight(QFont.Bold)
        self.formats[Name.Class] = class_format

        # Function names
        function_format = QTextCharFormat()
        function_format.setForeground(QColor(0, 102, 204))  # Bright blue
        self.formats[Name.Function] = function_format

        # Decorators
        decorator_format = QTextCharFormat()
        decorator_format.setForeground(QColor(153, 153, 0))  # Yellow-green
        self.formats[Name.Decorator] = decorator_format

        # Exceptions
        exception_format = QTextCharFormat()
        exception_format.setForeground(QColor(204, 0, 0))  # Red
        exception_format.setFontWeight(QFont.Bold)
        self.formats[Name.Exception] = exception_format

        # Errors
        error_format = QTextCharFormat()
        error_format.setForeground(QColor(255, 255, 255))  # White text
        error_format.setBackground(QColor(204, 0, 0))  # Red background
        self.formats[Error] = error_format

    def _get_format(self, token_type):
        """Get the format for a given token type."""
        # Try exact match first
        if token_type in self.formats:
            return self.formats[token_type]

        # Try parent types
        parent = token_type.parent
        while parent:
            if parent in self.formats:
                return self.formats[parent]
            parent = parent.parent

        # Default format
        return QTextCharFormat()

    def highlightBlock(self, text):
        """Highlight a block of text."""
        if not text:
            return

        try:
            # Get tokens from Pygments
            tokens = list(self.lexer.get_tokens_unprocessed(text))

            # Apply formatting for each token
            for start, token_type, value in tokens:
                if token_type in (Whitespace, Token):
                    continue

                length = len(value)
                if length > 0:
                    format_obj = self._get_format(token_type)
                    self.setFormat(start, length, format_obj)

        except Exception:
            # If highlighting fails, just skip it
            pass