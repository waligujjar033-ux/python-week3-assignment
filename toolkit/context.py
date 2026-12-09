from __future__ import annotations

import time
from types import TracebackType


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
