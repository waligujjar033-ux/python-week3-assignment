"""Fine calculation strategies for library members."""

from typing import Protocol

from .models import Membership


class FinePolicy(Protocol):
    """Define the interface for fine calculation strategies."""

    def fine_for(self, days_late: int) -> int:
        """Calculate the fine for overdue days."""
        ...


class StandardFine:
    """Calculate fines for standard members."""

    def fine_for(self, days_late: int) -> int:
        """Charge Rs 20 per day up to Rs 1,000."""

        return min(max(0, days_late) * 20, 1000)


class StudentFine:
    """Calculate fines for student members."""

    def fine_for(self, days_late: int) -> int:
        """Charge Rs 10 per day up to Rs 1,000."""

        return min(max(0, days_late) * 10, 1000)


def fine_policy_for(membership: Membership) -> FinePolicy:
    """Return the appropriate fine calculation strategy."""

    if membership == "standard":
        return StandardFine()

    if membership == "student":
        return StudentFine()

    raise ValueError("Invalid membership type.")
