import json
import logging
from decimal import InvalidOperation
from pathlib import Path

from .base import Employee


logger = logging.getLogger(__name__)


def load_employees(path: Path) -> list[Employee]:
    """Load valid employees from a JSON file."""
    employees: list[Employee] = []

    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)

    except FileNotFoundError:
        logger.error("Employee file not found: %s", path)
        return employees

    except json.JSONDecodeError:
        logger.error("Invalid JSON in employee file.")
        return employees

    except (OSError, UnicodeError) as error:
        logger.error("Cannot read employee file: %s", error)
        return employees

    if not isinstance(records, list):
        logger.error("Employee data must be a list.")
        return employees

    for record in records:
        if not isinstance(record, dict):
            logger.warning("Skipped invalid employee record.")
            continue

        employee_id = record.get("id", "Unknown")

        try:
            employee = Employee.from_dict(record)
            employees.append(employee)

        except (ValueError, KeyError, TypeError, InvalidOperation) as error:
            message = str(error).rstrip(".")
            logger.warning("Skipped %s: %s.", employee_id, message)

    return employees
