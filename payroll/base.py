from abc import ABC, abstractmethod
from decimal import ROUND_HALF_UP, Decimal
from typing import ClassVar


class SerializableMixin:
    """Convert object attributes into a dictionary."""

    def to_dict(self) -> dict[str, object]:
        """Return object data as a dictionary."""
        return {key.lstrip("_"): value for key, value in vars(self).items()}


class Employee(SerializableMixin, ABC):
    """Abstract base class for all employee types."""

    kind: ClassVar[str] = "Employee"
    registry: ClassVar[dict[str, type["Employee"]]] = {}

    def __init_subclass__(cls, type_name: str = "") -> None:
        """Register employee subclasses automatically."""
        super().__init_subclass__()

        if type_name:
            cls.registry[type_name] = cls

    def __init__(self, id: str, name: str) -> None:
        """Initialize employee information."""
        self._id = id
        self.name = name

    @property
    def id(self) -> str:
        """Return the read-only employee ID."""
        return self._id

    @property
    def name(self) -> str:
        """Return the employee name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Validate and update the employee name."""
        if not value.strip():
            raise ValueError("name cannot be empty")

        self._name = value.strip()

    @abstractmethod
    def calculate_pay(self) -> Decimal:
        """Calculate gross employee pay."""

    def calculate_tax(self) -> Decimal:
        """Calculate tax on gross pay above Rs 100,000."""
        taxable = max(
            self.calculate_pay() - Decimal("100000"),
            Decimal("0"),
        )

        return self.round_rupees(taxable * Decimal("0.10"))

    def net_pay(self) -> Decimal:
        """Calculate pay after tax deduction."""
        return self.calculate_pay() - self.calculate_tax()

    @staticmethod
    def round_rupees(value: Decimal) -> Decimal:
        """Round money to whole rupees."""
        return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Employee":
        """Create the correct employee type from a dictionary."""
        type_name = str(data["type"])

        if type_name not in cls.registry:
            raise ValueError(f"unknown employee type '{type_name}'")

        return cls.registry[type_name].from_record(data)

    @classmethod
    @abstractmethod
    def from_record(cls, data: dict[str, object]) -> "Employee":
        """Create an employee from a data record."""
