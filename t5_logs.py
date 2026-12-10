from __future__ import annotations

import argparse
import tracemalloc
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime, time
from itertools import dropwhile, groupby, takewhile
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


@dataclass
class LogReport:
    """Store the results of log analysis."""

    total_records: int
    levels: Counter[str]
    modules: Counter[str]
    errors: Counter[str]
    hourly: list[tuple[str, int, int]]


def analyze(records: Iterable[LogRecord]) -> LogReport:
    """Analyze log records in a single pass."""

    total_records = 0

    levels: Counter[str] = Counter()
    modules: Counter[str] = Counter()
    errors: Counter[str] = Counter()

    hourly: list[tuple[str, int, int]] = []

    for hour, group in groupby(
        records,
        key=lambda record: record.time.strftime("%H:00"),
    ):
        entries = 0
        error_count = 0

        for record in group:
            total_records += 1
            entries += 1

            levels[record.level] += 1
            modules[record.module] += 1

            if record.level == "ERROR":
                error_count += 1
                errors[record.message] += 1

        hourly.append((hour, entries, error_count))

    return LogReport(
        total_records=total_records,
        levels=levels,
        modules=modules,
        errors=errors,
        hourly=hourly,
    )


def print_report(
    report: LogReport,
    lines_read: int,
    bad_lines: list[int],
) -> None:
    """Display the log analysis report."""

    malformed = len(bad_lines)

    summary = (
        f"Read {lines_read:,} lines: "
        f"{report.total_records:,} records, "
        f"{malformed:,} malformed"
    )

    if malformed == 1:
        summary += f" (line {bad_lines[0]})"

    elif 1 < malformed <= 10:
        numbers = ", ".join(str(number) for number in bad_lines)
        summary += f" (lines {numbers})"

    print(summary)

    print(
        f"Levels: INFO {report.levels['INFO']}, "
        f"WARNING {report.levels['WARNING']}, "
        f"ERROR {report.levels['ERROR']}"
    )

    print()
    print("Hour Entries Errors")

    for hour, entries, errors in report.hourly:
        bar = "#" * errors
        print(f"{hour}  {entries:<5} {errors} {bar}".rstrip())

    print()
    print("Top errors")

    ranked_errors = sorted(
        report.errors.items(),
        key=lambda item: (-item[1], item[0]),
    )

    for index, (message, count) in enumerate(ranked_errors, start=1):
        print(f" {index}. {message} ({count})")

    print()

    if report.modules:
        module, count = report.modules.most_common(1)[0]
        print(f"Busiest module: {module} ({count} entries)")
    else:
        print("Busiest module: None")


def parse_time(value: str) -> time:
    """Convert HH:MM input into a time object."""

    try:
        return datetime.strptime(value, "%H:%M").time()

    except ValueError as exc:
        raise argparse.ArgumentTypeError("Time must be in HH:MM format.") from exc


def main() -> int:
    """Run the streaming log analyzer."""

    parser = argparse.ArgumentParser(description="Streaming log analyzer")

    parser.add_argument("path", type=Path)

    parser.add_argument(
        "--from",
        dest="start",
        type=parse_time,
        default=time.min,
    )

    parser.add_argument(
        "--to",
        dest="end",
        type=parse_time,
        default=time.max,
    )

    parser.add_argument(
        "--memory",
        action="store_true",
    )

    args = parser.parse_args()

    if args.start > args.end:
        print("Error: start time cannot be after end time.")
        return 1

    bad_lines: list[int] = []

    if args.memory:
        tracemalloc.start()

    try:
        with LogReader(args.path) as reader:
            records = parse(reader, bad_lines)

            filtered = between(
                records,
                args.start,
                args.end.replace(second=59, microsecond=999999),
            )

            report = analyze(filtered)

            print_report(
                report,
                reader.line_number,
                bad_lines,
            )
        if args.memory:
            _, peak = tracemalloc.get_traced_memory()

            print(f"\nPeak memory: " f"{peak / (1024 * 1024):.2f} MB " f"(limit 10 MB)")

        return 0

    except FileNotFoundError:
        print(f"Error: file not found: {args.path}")
        return 1

    except (OSError, UnicodeError) as exc:
        print(f"Error: {exc}")
        return 1

    finally:
        if args.memory:
            tracemalloc.stop()


if __name__ == "__main__":
    raise SystemExit(main())
