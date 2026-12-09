from __future__ import annotations


class Matrix:
    """Represent a mathematical matrix."""

    def __init__(self, rows: list[list[int | float]]) -> None:
        """Initialize a matrix and validate its rows."""

        if not rows or not rows[0]:
            raise ValueError("Matrix cannot be empty.")

        columns = len(rows[0])

        for row in rows:
            if len(row) != columns:
                raise ValueError("all rows must have the same length.")

        self._rows = [row.copy() for row in rows]

    @property
    def shape(self) -> tuple[int, int]:
        """Return the number of rows and columns."""
        return len(self._rows), len(self._rows[0])

    def __eq__(self, other: object) -> bool:
        """Compare two matrices."""
        if not isinstance(other, Matrix):
            return NotImplemented

        return self._rows == other._rows

    def __repr__(self) -> str:
        """Return a reconstructable matrix representation."""
        return f"Matrix({self._rows!r})"

    def __str__(self) -> str:
        """Return a readable and aligned matrix."""

        width = max(len(str(value)) for row in self._rows for value in row)

        lines = []

        for row in self._rows:
            values = " ".join(f"{value:>{width}}" for value in row)

            lines.append(f"[ {values} ]")

        return "\n".join(lines)
