"""Business logic for the library management system."""

import logging
from collections import deque
from collections.abc import Callable
from datetime import date, timedelta

from .errors import (
    BookNotFoundError,
    BorrowLimitError,
    LibraryError,
    LoanNotFoundError,
    MemberNotFoundError,
    OverdueError,
)
from .models import Book, Member, Loan
from .storage import Storage, LibraryState


class Library:
    """Manage books, members, loans and library operations."""

    def __init__(
        self,
        storage: Storage,
        today: Callable[[], date] = date.today,
    ) -> None:
        """Initialize the library and load stored data."""

        self._storage = storage
        self._today = today
        self._logger = logging.getLogger(__name__)

        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._loans: dict[str, Loan] = {}

        self._waiting_lists: dict[str, deque[str]] = {}
        self._holds: dict[str, list[str]] = {}

        self._subscribers: list[Callable[[str], None]] = []

        self._load()

    def _load(self) -> None:
        """Load stored data into library objects."""

        state = self._storage.load()

        self._books = {item["book_id"]: Book(**item) for item in state["books"]}

        self._members = {item["member_id"]: Member(**item) for item in state["members"]}

        self._loans = {}

        for item in state["loans"]:
            returned = item["returned_date"]

            loan = Loan(
                loan_id=item["loan_id"],
                member_id=item["member_id"],
                book_id=item["book_id"],
                borrowed_date=date.fromisoformat(item["borrowed_date"]),
                due_date=date.fromisoformat(item["due_date"]),
                returned_date=(
                    date.fromisoformat(returned) if returned is not None else None
                ),
            )

            self._loans[loan.loan_id] = loan

        self._waiting_lists = {
            book_id: deque(members)
            for book_id, members in state["waiting_lists"].items()
        }

        self._holds = {
            book_id: list(members) for book_id, members in state["holds"].items()
        }

    def _save(self) -> None:
        """Convert library objects into stored data."""

        state: LibraryState = {
            "books": [
                {
                    "book_id": book.book_id,
                    "title": book.title,
                    "author": book.author,
                    "copies": book.copies,
                }
                for book in self._books.values()
            ],
            "members": [
                {
                    "member_id": member.member_id,
                    "name": member.name,
                    "membership": member.membership,
                    "fines_owed": member.fines_owed,
                }
                for member in self._members.values()
            ],
            "loans": [
                {
                    "loan_id": loan.loan_id,
                    "member_id": loan.member_id,
                    "book_id": loan.book_id,
                    "borrowed_date": loan.borrowed_date.isoformat(),
                    "due_date": loan.due_date.isoformat(),
                    "returned_date": (
                        loan.returned_date.isoformat()
                        if loan.returned_date is not None
                        else None
                    ),
                }
                for loan in self._loans.values()
            ],
            "waiting_lists": {
                book_id: list(members)
                for book_id, members in self._waiting_lists.items()
            },
            "holds": {
                book_id: list(members) for book_id, members in self._holds.items()
            },
        }

        self._storage.save(state)

    @property
    def today(self) -> date:
        """Return the current library date."""

        return self._today()

    @property
    def books(self) -> list[Book]:
        """Return all library books."""

        return list(self._books.values())

    @property
    def members(self) -> list[Member]:
        """Return all registered members."""

        return list(self._members.values())

    @property
    def active_loans(self) -> list[Loan]:
        """Return all active loans."""

        return [loan for loan in self._loans.values() if loan.is_active]

    def get_book(self, book_id: str) -> Book:
        """Find a book by its ID."""

        book_id = book_id.strip().upper()

        if book_id not in self._books:
            raise BookNotFoundError(f"Book {book_id} not found.")

        return self._books[book_id]

    def get_member(self, member_id: str) -> Member:
        """Find a member by their ID."""

        member_id = member_id.strip().upper()

        if member_id not in self._members:
            raise MemberNotFoundError(f"Member {member_id} not found.")

        return self._members[member_id]

    def get_loan(self, loan_id: str) -> Loan:
        """Find a loan by its ID."""

        loan_id = loan_id.strip().upper()

        if loan_id not in self._loans:
            raise LoanNotFoundError(f"Loan {loan_id} not found.")

        return self._loans[loan_id]

    def member_loans(self, member_id: str) -> list[Loan]:
        """Return all active loans for a member."""

        member = self.get_member(member_id)

        return [
            loan for loan in self.active_loans if loan.member_id == member.member_id
        ]

    def available_copies(self, book_id: str) -> int:
        """Calculate copies available for general borrowing."""

        book = self.get_book(book_id)

        borrowed = sum(1 for loan in self.active_loans if loan.book_id == book.book_id)

        held = len(self._holds.get(book.book_id, []))

        return max(0, book.copies - borrowed - held)

    def _next_loan_id(self) -> str:
        """Generate a unique loan ID."""

        number = 1

        while f"L{number}" in self._loans:
            number += 1

        return f"L{number}"

    def borrow(self, member_id: str, book_id: str) -> Loan:
        """Borrow an available book for an eligible member."""

        member = self.get_member(member_id)
        book = self.get_book(book_id)

        today = self.today
        active = self.member_loans(member.member_id)

        if any(loan.is_overdue(today) for loan in active):
            raise OverdueError(f"{member.name} has overdue books.")

        if len(active) >= 3:
            raise BorrowLimitError(
                f"{member.name} has reached the borrowing limit of 3."
            )

        held_members = self._holds.get(book.book_id, [])
        has_hold = member.member_id in held_members

        if not has_hold and self.available_copies(book.book_id) == 0:
            raise LibraryError(f"No available copies of {book.title}.")

        loan = Loan(
            loan_id=self._next_loan_id(),
            member_id=member.member_id,
            book_id=book.book_id,
            borrowed_date=today,
            due_date=today + timedelta(days=14),
        )

        self._loans[loan.loan_id] = loan

        if has_hold:
            held_members.remove(member.member_id)

        try:
            self._save()

        except LibraryError:
            del self._loans[loan.loan_id]

            if has_hold:
                held_members.append(member.member_id)

            raise

        self._logger.info(
            "Borrow: %s borrowed %s (%s), due %s",
            member.name,
            book.title,
            loan.loan_id,
            loan.due_date,
        )

        return loan
