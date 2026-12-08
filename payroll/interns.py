from decimal import Decimal

from .base import Employee


class Intern(Employee, type_name="intern"):
    """Represent an intern receiving a tax-free stipend."""

    kind = "Intern"

    def __init__(self, id: str, name: str, stipend: Decimal) -> None:
        """Initialize an intern."""
        super().__init__(id, name)
        self._stipend = stipend

    def calculate_pay(self) -> Decimal:
        """Return the fixed stipend."""
        return self.round_rupees(self._stipend)

    def calculate_tax(self) -> Decimal:
        """Return zero because interns are tax-exempt."""
        return Decimal("0")

    @classmethod
    def from_record(cls, data: dict[str, object]) -> "Intern":
        """Create an intern from a data record."""
        return cls(
            str(data["id"]),
            str(data["name"]),
            Decimal(str(data["stipend"])),
        )
