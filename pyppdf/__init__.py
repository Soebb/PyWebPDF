"""Public API for pyppdf."""

from .core import InvalidInputError, PyppdfError, main, save_pdf

__all__ = ["InvalidInputError", "PyppdfError", "main", "save_pdf"]
