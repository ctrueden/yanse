"""SciJava language support for yanse."""

from .discovery import discover_scijava_languages
from .language import SciJavaLanguageSupport

__all__ = ["SciJavaLanguageSupport", "discover_scijava_languages"]
