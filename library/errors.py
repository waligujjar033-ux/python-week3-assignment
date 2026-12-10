"""Custom exceptions for the library management system."""


class LibraryError(Exception):
    """Base exception for all library errors."""


class BookNotFoundError(LibraryError):
    """Raised when a requested book does not exist."""


class MemberNotFoundError(LibraryError):
    """Raised when a requested member does not exist."""


class LoanNotFoundError(LibraryError):
    """Raised when a requested loan does not exist."""


class BorrowLimitError(LibraryError):
    """Raised when a member reaches the borrowing limit."""


class OverdueError(LibraryError):
    """Raised when a member has an overdue book."""


class StorageError(LibraryError):
    """Raised when loading or saving library data fails."""
