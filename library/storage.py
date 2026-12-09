"""Storage interfaces and data structures for the library."""

from typing import Protocol, TypedDict

from .models import Membership


class BookData(TypedDict):
    """Define the structure of stored book data."""

    book_id: str
    title: str
    author: str
    copies: int


class MemberData(TypedDict):
    """Define the structure of stored member data."""

    member_id: str
    name: str
    membership: Membership
    fines_owed: int


class LoanData(TypedDict):
    """Define the structure of stored loan data."""

    loan_id: str
    member_id: str
    book_id: str
    borrowed_date: str
    due_date: str
    returned_date: str | None


class LibraryState(TypedDict):
    """Define the complete stored library state."""

    books: list[BookData]
    members: list[MemberData]
    loans: list[LoanData]
    waiting_lists: dict[str, list[str]]
    holds: dict[str, list[str]]


class Storage(Protocol):
    """Define the interface for library storage."""

    def load(self) -> LibraryState:
        """Load the complete library state."""
        ...

    def save(self, state: LibraryState) -> None:
        """Save the complete library state."""
        ...
