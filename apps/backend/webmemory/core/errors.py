class WebMemoryError(Exception):
    """Base exception for WebMemory domain failures."""


class ParseError(WebMemoryError):
    """Raised when a page cannot be converted into clean content."""


class StorageError(WebMemoryError):
    """Raised when a page memory cannot be written to local storage."""
