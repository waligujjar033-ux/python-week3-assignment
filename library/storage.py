"""Storage interfaces and data structures for the library."""

import json
import logging
from pathlib import Path
from typing import Protocol, TypedDict, cast

from toolkit.context import atomic_write

from .errors import StorageError
from .models import Membership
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

            return cast(LibraryState, data)

        except (ValueError, UnicodeError):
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
