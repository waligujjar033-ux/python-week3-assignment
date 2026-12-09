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


def starter_data() -> LibraryState:
    """Return the initial library data."""

    return {
        "books": [
            {
                "book_id": "B1",
                "title": "Clean Code",
                "author": "Robert C. Martin",
                "copies": 2,
            },
            {
                "book_id": "B2",
                "title": "Fluent Python",
                "author": "Luciano Ramalho",
                "copies": 1,
            },
            {
                "book_id": "B3",
                "title": "Python Crash Course",
                "author": "Eric Matthes",
                "copies": 3,
            },
            {
                "book_id": "B4",
                "title": "Automate the Boring Stuff with Python",
                "author": "Al Sweigart",
                "copies": 1,
            },
            {
                "book_id": "B5",
                "title": "The Pragmatic Programmer",
                "author": "Hunt & Thomas",
                "copies": 1,
            },
            {
                "book_id": "B6",
                "title": "Effective Python",
                "author": "Brett Slatkin",
                "copies": 2,
            },
        ],
        "members": [
            {
                "member_id": "M1",
                "name": "Ali Raza",
                "membership": "standard",
                "fines_owed": 0,
            },
            {
                "member_id": "M2",
                "name": "Sara Khan",
                "membership": "student",
                "fines_owed": 0,
            },
            {
                "member_id": "M3",
                "name": "Hassan Ali",
                "membership": "standard",
                "fines_owed": 0,
            },
            {
                "member_id": "M4",
                "name": "Zara Malik",
                "membership": "student",
                "fines_owed": 0,
            },
        ],
        "loans": [
            {
                "loan_id": "L1",
                "member_id": "M1",
                "book_id": "B2",
                "borrowed_date": "2026-11-01",
                "due_date": "2026-11-15",
                "returned_date": None,
            },
            {
                "loan_id": "L2",
                "member_id": "M2",
                "book_id": "B4",
                "borrowed_date": "2026-11-20",
                "due_date": "2026-12-04",
                "returned_date": None,
            },
            {
                "loan_id": "L3",
                "member_id": "M3",
                "book_id": "B1",
                "borrowed_date": "2026-11-05",
                "due_date": "2026-11-19",
                "returned_date": None,
            },
            {
                "loan_id": "L4",
                "member_id": "M4",
                "book_id": "B3",
                "borrowed_date": "2026-11-06",
                "due_date": "2026-11-20",
                "returned_date": None,
            },
        ],
        "waiting_lists": {},
        "holds": {},
    }
