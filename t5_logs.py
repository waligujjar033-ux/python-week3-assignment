from __future__ import annotations

from pathlib import Path
from types import TracebackType
from typing import TextIO
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime, time
from itertools import dropwhile, takewhile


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


@dataclass(frozen=True)
class LogRecord:
    """Represent a valid log record."""

    time: datetime
    level: str
    module: str
    message: str


def parse(
    lines: Iterable[tuple[int, str]],
    bad_lines: list[int],
) -> Iterator[LogRecord]:
    """Parse log lines and skip malformed records."""

    for line_number, line in lines:
        try:
            parts = line.split(maxsplit=4)

            if len(parts) != 5:
                raise ValueError("Invalid log format.")

            date, time, level, module, message = parts

            timestamp = datetime.strptime(
                f"{date} {time}",
                "%Y-%m-%d %H:%M:%S",
            )

            if level not in ("INFO", "WARNING", "ERROR"):
                raise ValueError("Invalid log level.")

            if not module.startswith("[") or not module.endswith("]"):
                raise ValueError("Invalid module format.")

            module = module[1:-1]

            if not module or not message.strip():
                raise ValueError("Missing module or message.")

            yield LogRecord(
                time=timestamp,
                level=level,
                module=module,
                message=message,
            )

        except ValueError:
            bad_lines.append(line_number)


def between(
    records: Iterable[LogRecord],
    start: time,
    end: time,
) -> Iterator[LogRecord]:
    """Yield records within the selected time range."""

    filtered = dropwhile(
        lambda record: record.time.time() < start,
        records,
    )

    return takewhile(
        lambda record: record.time.time() <= end,
        filtered,
    )
