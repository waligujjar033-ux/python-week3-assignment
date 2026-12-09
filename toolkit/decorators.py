from __future__ import annotations

import logging
import time
from collections.abc import Callable
from functools import wraps
from typing import TypeVar


T = TypeVar("T")


def timer(func: Callable[..., T]) -> Callable[..., T]:
    """Measure and log a function's execution time."""

    @wraps(func)
    def wrapper(*args: object, **kwargs: object) -> T:
        """Execute the function and measure elapsed time."""

        start = time.perf_counter()

        try:
            return func(*args, **kwargs)

        finally:
            elapsed = time.perf_counter() - start

            logging.getLogger(func.__name__).info(
                "timer: %.2fs",
                elapsed,
            )

    return wrapper
