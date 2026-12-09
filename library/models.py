"""Data models for the library management system."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal


Membership = Literal["standard", "student"]


@dataclass
class Book:
    """Represent a book in the library."""

    book_id: str
    title: str
    author: str
    copies: int

    def __post_init__(self) -> None:
        """Validate book information."""

        if self.copies < 1:
            raise ValueError("Book copies must be at least 1.")


@dataclass
class Member:
    """Represent a registered library member."""

    member_id: str
    name: str
    membership: Membership
    fines_owed: int = 0

    def __post_init__(self) -> None:
        """Validate member information."""

        if self.membership not in ("standard", "student"):
            raise ValueError("Invalid membership type.")

        if self.fines_owed < 0:
            raise ValueError("Fines cannot be negative.")


@dataclass
class Loan:
    """Represent a book borrowed by a library member."""

    loan_id: str
    member_id: str
    book_id: str
    borrowed_date: date
    due_date: date
    returned_date: date | None = None

    def __post_init__(self) -> None:
        """Validate loan dates."""

        if self.due_date < self.borrowed_date:
            raise ValueError("Due date cannot be before borrowed date.")

        if self.returned_date is not None and self.returned_date < self.borrowed_date:
            raise ValueError("Return date cannot be before borrowed date.")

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
