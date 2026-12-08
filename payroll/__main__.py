import argparse
import logging
from pathlib import Path

from .base import Employee
from .loader import load_employees
from .report import format_report


def show_mro() -> None:
    """Display the method resolution order of employee classes."""
    for employee_class in Employee.registry.values():
        names = [cls.__name__ for cls in employee_class.__mro__]

        print(" -> ".join(names))


def main() -> None:
    """Run the payroll application."""
    logging.basicConfig(
        level=logging.WARNING,
        format="%(message)s",
    )

    parser = argparse.ArgumentParser(description="Employee Payroll System")

    parser.add_argument(
        "--mro",
        action="store_true",
        help="Show method resolution order",
    )

    args = parser.parse_args()

    if args.mro:
        show_mro()
        return

    path = Path(__file__).resolve().parent.parent / "data" / "employees.json"

    employees = load_employees(path)

    if not employees:
        print("No valid employees found.")
        return

    print()
    print(format_report(employees))


if __name__ == "__main__":
    main()
