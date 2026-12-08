from decimal import Decimal

from .base import Employee


class SalariedEmployee(Employee, type_name="salaried"):
    """Represent an employee with a fixed monthly salary."""

    kind = "Salaried"

    def __init__(self, id: str, name: str, salary: Decimal) -> None:
        """Initialize a salaried employee."""
        super().__init__(id, name)
        self._salary = salary

    def calculate_pay(self) -> Decimal:
        """Return the monthly salary."""
        return self.round_rupees(self._salary)

    @classmethod
    def from_record(cls, data: dict[str, object]) -> "SalariedEmployee":
        """Create a salaried employee from a record."""
        return cls(
            str(data["id"]),
            str(data["name"]),
            Decimal(str(data["salary"])),
        )


class Manager(SalariedEmployee, type_name="manager"):
    """Represent a manager with a direct-report bonus."""

    kind = "Manager"

    def __init__(
        self,
        id: str,
        name: str,
        salary: Decimal,
        reports: int,
    ) -> None:
        """Initialize a manager."""
        super().__init__(id, name, salary)
        self._reports = reports

    def calculate_pay(self) -> Decimal:
        """Calculate salary including management bonus."""
        bonus = Decimal("5000") * self._reports
        return self.round_rupees(super().calculate_pay() + bonus)

    @classmethod
    def from_record(cls, data: dict[str, object]) -> "Manager":
        """Create a manager from a record."""
        return cls(
            str(data["id"]),
            str(data["name"]),
            Decimal(str(data["salary"])),
            int(str(data["reports"])),
        )


class HourlyEmployee(Employee, type_name="hourly"):
    """Represent an employee paid by working hours."""

    kind = "Hourly"

    def __init__(
        self,
        id: str,
        name: str,
        rate: Decimal,
        hours: int,
    ) -> None:
        """Initialize an hourly employee."""
        super().__init__(id, name)
        self.rate = rate
        self.hours = hours

    @property
    def rate(self) -> Decimal:
        """Return the hourly rate."""
        return self._rate

    @rate.setter
    def rate(self, value: Decimal) -> None:
        """Validate and update the hourly rate."""
        if value <= 0:
            raise ValueError("hourly rate must be greater than zero")

        self._rate = value

    @property
    def hours(self) -> int:
        """Return the working hours."""
        return self._hours

    @hours.setter
    def hours(self, value: int) -> None:
        """Validate and update working hours."""
        if not 0 <= value <= 300:
            raise ValueError("hours must be between 0 and 300")

        self._hours = value

    def calculate_pay(self) -> Decimal:
        """Calculate regular and overtime pay."""
        regular_hours = min(self.hours, 160)
        overtime_hours = max(self.hours - 160, 0)

        regular_pay = self.rate * regular_hours
        overtime_pay = self.rate * overtime_hours * Decimal("1.5")

        return self.round_rupees(regular_pay + overtime_pay)

    @classmethod
    def from_record(cls, data: dict[str, object]) -> "HourlyEmployee":
        """Create an hourly employee from a record."""
        return cls(
            str(data["id"]),
            str(data["name"]),
            Decimal(str(data["rate"])),
            int(str(data["hours"])),
        )


class CommissionEmployee(Employee, type_name="commission"):
    """Represent an employee earning sales commission."""

    kind = "Commission"

    def __init__(
        self,
        id: str,
        name: str,
        base: Decimal,
        sales: Decimal,
        commission_pct: Decimal,
    ) -> None:
        """Initialize a commission employee."""
        super().__init__(id, name)
        self._base = base
        self._sales = sales
        self._commission_pct = commission_pct

    def calculate_pay(self) -> Decimal:
        """Calculate base salary and sales commission."""
        commission = self._sales * self._commission_pct / Decimal("100")

        return self.round_rupees(self._base + commission)

    @classmethod
    def from_record(cls, data: dict[str, object]) -> "CommissionEmployee":
        """Create a commission employee from a record."""
        return cls(
            str(data["id"]),
            str(data["name"]),
            Decimal(str(data["base"])),
            Decimal(str(data["sales"])),
            Decimal(str(data["commission_pct"])),
        )
