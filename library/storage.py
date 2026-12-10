"""Storage interfaces and data structures for the library."""

import json
import logging
from datetime import date
from pathlib import Path
from typing import Protocol, TypedDict, cast

from toolkit.context import atomic_write

from .errors import StorageError
from .models import Book, Member, Loan, Membership
from copy import deepcopy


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


def validate_state(state: LibraryState) -> None:
    """Validate nested library records and their references."""

    book_ids: set[str] = set()
    member_ids: set[str] = set()
    loan_ids: set[str] = set()

    for book_item in state["books"]:
        if not isinstance(book_item, dict):
            raise ValueError("Invalid book record.")

        if not isinstance(book_item["book_id"], str):
            raise ValueError("Invalid book ID.")

        if not isinstance(book_item["title"], str):
            raise ValueError("Invalid book title.")

        if not isinstance(book_item["author"], str):
            raise ValueError("Invalid book author.")

        if type(book_item["copies"]) is not int:
            raise ValueError("Invalid book copies.")

        book = Book(**book_item)

        if book.book_id in book_ids:
            raise ValueError("Duplicate book ID.")

        book_ids.add(book.book_id)

    for member_item in state["members"]:
        if not isinstance(member_item, dict):
            raise ValueError("Invalid member record.")

        if not isinstance(member_item["member_id"], str):
            raise ValueError("Invalid member ID.")

        if not isinstance(member_item["name"], str):
            raise ValueError("Invalid member name.")

        if type(member_item["fines_owed"]) is not int:
            raise ValueError("Invalid member fines.")

        member = Member(**member_item)

        if member.member_id in member_ids:
            raise ValueError("Duplicate member ID.")

        member_ids.add(member.member_id)

    for loan_item in state["loans"]:
        if not isinstance(loan_item, dict):
            raise ValueError("Invalid loan record.")

        if not isinstance(loan_item["loan_id"], str):
            raise ValueError("Invalid loan ID.")

        if not isinstance(loan_item["book_id"], str):
            raise ValueError("Invalid book ID.")

        if not isinstance(loan_item["member_id"], str):
            raise ValueError("Invalid member ID.")

        returned = loan_item["returned_date"]

        loan = Loan(
            loan_id=loan_item["loan_id"],
            member_id=loan_item["member_id"],
            book_id=loan_item["book_id"],
            borrowed_date=date.fromisoformat(loan_item["borrowed_date"]),
            due_date=date.fromisoformat(loan_item["due_date"]),
            returned_date=(
                date.fromisoformat(returned) if returned is not None else None
            ),
        )

        if loan.loan_id in loan_ids:
            raise ValueError("Duplicate loan ID.")

        if loan.book_id not in book_ids:
            raise ValueError("Unknown book in loan.")

        if loan.member_id not in member_ids:
            raise ValueError("Unknown member in loan.")

        loan_ids.add(loan.loan_id)

    for records in (state["waiting_lists"], state["holds"]):
        for book_id, members in records.items():
            if book_id not in book_ids:
                raise ValueError("Unknown book in waiting list or hold.")

            if not isinstance(members, list):
                raise ValueError("Invalid waiting list or hold.")

            for member_id in members:
                if not isinstance(member_id, str):
                    raise ValueError("Invalid member ID.")

                if member_id not in member_ids:
                    raise ValueError("Unknown member.")

            if len(members) != len(set(members)):
                raise ValueError("Duplicate member in waiting list or hold.")


class JsonStorage:
    """Store library data in a JSON file."""

    def __init__(
        self,
        path: Path = Path("library.json"),
    ) -> None:
        """Initialize JSON storage."""

        self._path = path
        self._warning: str | None = None
        self._logger = logging.getLogger(__name__)

    @property
    def warning(self) -> str | None:
        """Return the most recent recovery warning."""

        return self._warning

    def load(self) -> LibraryState:
        """Load library data or return starter data."""

        self._warning = None

        if not self._path.exists():
            return starter_data()

        try:
            with self._path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError("Invalid library data.")

            expected_types = {
                "books": list,
                "members": list,
                "loans": list,
                "waiting_lists": dict,
                "holds": dict,
            }

            for key, expected_type in expected_types.items():
                if key not in data:
                    raise ValueError(f"Missing key: {key}")

                if not isinstance(data[key], expected_type):
                    raise ValueError(f"Invalid data for {key}")

            state = cast(LibraryState, data)
            validate_state(state)

            return state

        except (ValueError, UnicodeError, TypeError, KeyError):
            return self._recover()

        except OSError as exc:
            self._logger.error("Failed to load library data: %s", exc)

            raise StorageError("Could not load library data.") from exc

    def _recover(self) -> LibraryState:
        """Back up corrupt data and return starter data."""

        backup = self._path.with_suffix(self._path.suffix + ".bak")

        try:
            self._path.replace(backup)

        except OSError as exc:
            self._logger.error("Failed to back up library data: %s", exc)

            raise StorageError("Could not back up corrupt library data.") from exc

        self._warning = (
            f"Warning: Invalid JSON backed up to "
            f"{backup.name}. Loading starter data."
        )

        self._logger.warning(self._warning)

        return starter_data()

    def save(self, state: LibraryState) -> None:
        """Save the library state atomically."""

        try:
            with atomic_write(self._path) as file:
                json.dump(
                    state,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

        except (OSError, ValueError, TypeError) as exc:
            self._logger.error("Failed to save library data: %s", exc)

            raise StorageError("Could not save library data.") from exc


class InMemoryStorage:
    """Store library data in memory for testing."""

    def __init__(
        self,
        state: LibraryState | None = None,
    ) -> None:
        """Initialize storage with supplied or starter data."""

        if state is None:
            self._state = starter_data()
        else:
            self._state = deepcopy(state)

    def load(self) -> LibraryState:
        """Return a copy of the stored library state."""

        return deepcopy(self._state)

    def save(self, state: LibraryState) -> None:
        """Save a copy of the library state in memory."""

        self._state = deepcopy(state)
