"""Data models for the library management system."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal


Membership = Literal["standard", "student"]


@dataclass(init=False)
class Book:
    """Represent a book in the library."""

    book_id: str
    title: str
    author: str
    _copies: int

    def __init__(
        self,
        book_id: str,
        title: str,
        author: str,
        copies: int,
    ) -> None:
        """Initialize and validate a book."""

        self.book_id = book_id
        self.title = title
        self.author = author
        self.copies = copies

    @property
    def copies(self) -> int:
        """Return the total number of copies."""

        return self._copies

    @copies.setter
    def copies(self, value: int) -> None:
        """Validate and update book copies."""

        if type(value) is not int or value < 1:
            raise ValueError("Book copies must be at least 1.")

        self._copies = value


@dataclass(init=False)
class Member:
    """Represent a registered library member."""

    member_id: str
    name: str
    _membership: Membership
    _fines_owed: int

    def __init__(
        self,
        member_id: str,
        name: str,
        membership: Membership,
        fines_owed: int = 0,
    ) -> None:
        """Initialize and validate a library member."""

        self.member_id = member_id
        self.name = name
        self.membership = membership
        self.fines_owed = fines_owed

    @property
    def membership(self) -> Membership:
        """Return the membership type."""

        return self._membership

    @membership.setter
    def membership(self, value: Membership) -> None:
        """Validate and update membership type."""

        if value not in ("standard", "student"):
            raise ValueError("Invalid membership type.")

        self._membership = value

    @property
    def fines_owed(self) -> int:
        """Return the outstanding fines."""

        return self._fines_owed

    @fines_owed.setter
    def fines_owed(self, value: int) -> None:
        """Validate and update outstanding fines."""

        if type(value) is not int or value < 0:
            raise ValueError("Fines must be a non-negative integer.")

        self._fines_owed = value


@dataclass(init=False)
class Loan:
    """Represent a book borrowed by a library member."""

    loan_id: str
    member_id: str
    book_id: str
    _borrowed_date: date
    _due_date: date
    _returned_date: date | None

    def __init__(
        self,
        loan_id: str,
        member_id: str,
        book_id: str,
        borrowed_date: date,
        due_date: date,
        returned_date: date | None = None,
    ) -> None:
        """Initialize and validate a library loan."""

        self.loan_id = loan_id
        self.member_id = member_id
        self.book_id = book_id
        self._borrowed_date = borrowed_date
        self.due_date = due_date
        self.returned_date = returned_date

    @property
    def borrowed_date(self) -> date:
        """Return the original borrowing date."""

        return self._borrowed_date

    @property
    def due_date(self) -> date:
        """Return the loan due date."""

        return self._due_date

    @due_date.setter
    def due_date(self, value: date) -> None:
        """Validate and update the due date."""

        if value < self.borrowed_date:
            raise ValueError("Due date cannot be before borrowed date.")

        self._due_date = value

    @property
    def returned_date(self) -> date | None:
        """Return the date on which the book was returned."""

        return self._returned_date

    @returned_date.setter
    def returned_date(self, value: date | None) -> None:
        """Validate and update the return date."""

        if value is not None and value < self.borrowed_date:
            raise ValueError("Return date cannot be before borrowed date.")

        self._returned_date = value

    @property
    def is_active(self) -> bool:
        """Return whether the loan is still active."""

        return self.returned_date is None

    def days_late(self, today: date) -> int:
        """Calculate the number of overdue days."""

        end_date = self.returned_date or today

        return max(0, (end_date - self.due_date).days)

    def is_overdue(self, today: date) -> bool:
        """Return whether an active loan is overdue."""

        return self.is_active and self.days_late(today) > 0
