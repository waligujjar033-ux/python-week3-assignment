from __future__ import annotations

from pathlib import Path
from types import TracebackType
from typing import TextIO


class LogReader:
    """Read a log file one line at a time."""

    def __init__(self, path: str | Path) -> None:
        """Initialize the log reader."""
        self._path = Path(path)
        self._file: TextIO | None = None
        self._line_number = 0

    @property
    def line_number(self) -> int:
        """Return the number of lines read."""
        return self._line_number

    def __enter__(self) -> LogReader:
        """Open the log file."""
        self._file = self._path.open("r", encoding="utf-8")
        self._line_number = 0
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the log file."""
        if self._file is not None:
            self._file.close()
            self._file = None

    def __iter__(self) -> LogReader:
        """Return the iterator itself."""
        return self

    def __next__(self) -> tuple[int, str]:
        """Read and return the next numbered line."""

        if self._file is None:
            raise StopIteration

        line = self._file.readline()

        if line == "":
            raise StopIteration

        self._line_number += 1

        return self._line_number, line.rstrip("\n")
