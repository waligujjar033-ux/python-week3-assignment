from __future__ import annotations
from __future__ import annotations

import argparse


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

    def __add__(self, other: Matrix) -> Matrix:
        """Add two matrices of the same shape."""

        if self.shape != other.shape:
            r1, c1 = self.shape
            r2, c2 = other.shape

            raise ValueError(f"cannot add {r1}x{c1} and {r2}x{c2}.")

        rows, columns = self.shape

        result = [
            [self._rows[i][j] + other._rows[i][j] for j in range(columns)]
            for i in range(rows)
        ]

        return Matrix(result)

    def __sub__(self, other: Matrix) -> Matrix:
        """Subtract two matrices of the same shape."""

        if self.shape != other.shape:
            r1, c1 = self.shape
            r2, c2 = other.shape

            raise ValueError(f"cannot subtract {r1}x{c1} and {r2}x{c2}.")

        rows, columns = self.shape

        result = [
            [self._rows[i][j] - other._rows[i][j] for j in range(columns)]
            for i in range(rows)
        ]

        return Matrix(result)

    def __mul__(self, other: Matrix | int | float) -> Matrix:
        """Multiply by another matrix or a scalar."""

        if isinstance(other, (int, float)):
            result = [[value * other for value in row] for row in self._rows]

            return Matrix(result)

        r1, c1 = self.shape
        r2, c2 = other.shape

        if c1 != r2:
            raise ValueError(f"cannot multiply {r1}x{c1} by {r2}x{c2}.")

        result = [
            [
                sum(self._rows[i][k] * other._rows[k][j] for k in range(c1))
                for j in range(c2)
            ]
            for i in range(r1)
        ]

        return Matrix(result)

    def __rmul__(self, other: int | float) -> Matrix:
        """Support scalar multiplication from the left."""
        return self * other

    def __getitem__(
        self, index: int | tuple[int, int]
    ) -> list[int | float] | int | float:
        """Return a matrix row or an individual value."""

        if isinstance(index, tuple):
            row, column = index
            return self._rows[row][column]

        return self._rows[index].copy()

    def transpose(self) -> Matrix:
        """Return a matrix with rows and columns exchanged."""

        rows, columns = self.shape

        result = [[self._rows[i][j] for i in range(rows)] for j in range(columns)]

        return Matrix(result)

    @classmethod
    def identity(cls, n: int) -> Matrix:
        """Create an identity matrix of size n."""

        if n <= 0:
            raise ValueError("Size must be greater than zero.")

        result: list[list[int | float]] = [
            [1 if i == j else 0 for j in range(n)] for i in range(n)
        ]

        return cls(result)


def demo() -> None:
    """Demonstrate matrix operations."""

    a = Matrix([[1, 2], [3, 4]])
    b = Matrix([[5, 6], [7, 8]])
    c = Matrix([[1, 2, 3], [4, 5, 6]])
    d = Matrix([[7, 8], [9, 10], [11, 12]])

    print("A+B=")
    print(a + b)

    print("A*B=")
    print(a * b)

    print("3*A=")
    print(3 * a)

    print("C*D=")
    print(c * d)

    row = a[1]
    assert isinstance(row, list)

    print(f"A[1][0] = {row[0]}, " f"A[1, 0] = {a[1, 0]}, " f"C.shape = {c.shape}")

    print(f"A == Matrix([[1, 2], [3, 4]]): " f"{a == Matrix([[1, 2], [3, 4]])}")

    print(f"A * identity(2) == A: {a * Matrix.identity(2) == a}")

    try:
        a + c
    except ValueError as error:
        print(f"Error: {error}")

    try:
        c * a
    except ValueError as error:
        print(f"Error: {error}")

    try:
        Matrix([[1, 2], [3]])
    except ValueError as error:
        print(f"Error: {error}")


def run_tests() -> None:
    """Test matrix functionality using assertions."""

    a = Matrix([[1, 2], [3, 4]])
    b = Matrix([[5, 6], [7, 8]])
    c = Matrix([[1, 2, 3], [4, 5, 6]])
    d = Matrix([[7, 8], [9, 10], [11, 12]])

    # Test 1: Matrix shape
    assert a.shape == (2, 2)

    # Test 2: Rectangular matrix shape
    assert c.shape == (2, 3)

    # Test 3: Matrix addition
    assert a + b == Matrix([[6, 8], [10, 12]])

    # Test 4: Matrix subtraction
    assert a - b == Matrix([[-4, -4], [-4, -4]])

    # Test 5: Matrix multiplication
    assert a * b == Matrix([[19, 22], [43, 50]])

    # Test 6: Rectangular matrix multiplication
    assert c * d == Matrix([[58, 64], [139, 154]])

    # Test 7: Scalar multiplication
    assert a * 3 == Matrix([[3, 6], [9, 12]])

    # Test 8: Reverse scalar multiplication
    assert 3 * a == Matrix([[3, 6], [9, 12]])

    # Test 9: Float multiplication
    assert a * 0.5 == Matrix([[0.5, 1], [1.5, 2]])

    # Test 10: Row indexing
    row = a[1]
    assert isinstance(row, list)
    assert row[0] == 3

    # Test 11: Tuple indexing
    assert a[1, 0] == 3

    # Test 12: Matrix equality
    assert a == Matrix([[1, 2], [3, 4]])

    # Test 13: Matrix inequality
    assert a != b

    # Test 14: Transpose
    assert c.transpose() == Matrix([[1, 4], [2, 5], [3, 6]])

    # Test 15: Identity matrix
    assert Matrix.identity(2) == Matrix([[1, 0], [0, 1]])

    # Test 16: Identity multiplication
    assert a * Matrix.identity(2) == a

    # Test 17: Independent copy
    original: list[list[int | float]] = [[1, 2], [3, 4]]
    copied = Matrix(original)
    original[0][0] = 99
    assert copied[0, 0] == 1

    # Test 18: Invalid addition
    try:
        a + c
    except ValueError:
        pass
    else:
        assert False, "Invalid addition was accepted."

    # Test 19: Invalid multiplication
    try:
        c * a
    except ValueError:
        pass
    else:
        assert False, "Invalid multiplication was accepted."

    # Test 20: Ragged matrix
    try:
        Matrix([[1, 2], [3]])
    except ValueError:
        pass
    else:
        assert False, "Ragged matrix was accepted."

    print("All tests passed.")


def main() -> None:
    """Run the matrix demonstration or assertion tests."""

    parser = argparse.ArgumentParser(description="Matrix System")

    parser.add_argument(
        "--test",
        action="store_true",
        help="Run assertion tests",
    )

    args = parser.parse_args()

    if args.test:
        run_tests()
    else:
        demo()


if __name__ == "__main__":
    main()
