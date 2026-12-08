from decimal import Decimal

from .base import Employee


def format_report(employees: list[Employee]) -> str:
    """Generate a formatted payroll report."""
    lines = ["Payroll for November 2026"]

    lines.append(
        f"{'ID':<5} {'Name':<15} {'Type':<12}"
        f"{'Gross (Rs)':>12} {'Tax (Rs)':>10} {'Net (Rs)':>12}"
    )

    total_gross = Decimal("0")
    total_tax = Decimal("0")
    total_net = Decimal("0")

    for employee in employees:
        gross = employee.calculate_pay()
        tax = employee.calculate_tax()
        net = employee.net_pay()

        total_gross += gross
        total_tax += tax
        total_net += net

        lines.append(
            f"{employee.id:<5} "
            f"{employee.name:<15} "
            f"{employee.kind:<12}"
            f"{gross:>12,.0f} "
            f"{tax:>10,.0f} "
            f"{net:>12,.0f}"
        )

    lines.append(
        f"{'TOTAL':<34}"
        f"{total_gross:>12,.0f} "
        f"{total_tax:>10,.0f} "
        f"{total_net:>12,.0f}"
    )

    if employees:
        highest = max(
            employees,
            key=lambda employee: employee.net_pay(),
        )

        lines.append(
            f"Highest net pay: {highest.name} "
            f"({highest.kind}, Rs {highest.net_pay():,.0f})"
        )

    return "\n".join(lines)
