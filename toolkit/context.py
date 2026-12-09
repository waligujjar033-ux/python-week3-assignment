from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from types import TracebackType
from typing import TextIO, cast


class Timer:
    """Measure the execution time of a code block."""

    def __init__(self) -> None:
        """Initialize the timer."""

        self._start = 0.0
        self._elapsed = 0.0

    @property
    def elapsed(self) -> float:
        """Return the measured execution time."""

        return self._elapsed

    def __enter__(self) -> Timer:
        """Start measuring execution time."""

        self._elapsed = 0.0
        self._start = time.perf_counter()

        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Stop the timer and calculate elapsed time."""

        self._elapsed = time.perf_counter() - self._start


@contextmanager
def atomic_write(path: str | Path) -> Iterator[TextIO]:
    """Write to a file atomically and safely."""

    target = Path(path)
    temp_path: Path | None = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)

            yield cast(TextIO, file)

        if temp_path is not None:
            temp_path.replace(target)

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
