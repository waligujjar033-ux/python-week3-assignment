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


def retry(
    times: int = 3,
    delay: float = 0.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Retry a function when specified exceptions occur."""

    if times < 1:
        raise ValueError("times must be at least 1.")

    if delay < 0:
        raise ValueError("delay cannot be negative.")

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        """Decorate the function with retry behavior."""

        @wraps(func)
        def wrapper(*args: object, **kwargs: object) -> T:
            """Execute the function with retry attempts."""

            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)

                except exceptions as exc:
                    logging.getLogger(func.__name__).warning(
                        "attempt %d of %d failed (%s: %s)",
                        attempt,
                        times,
                        type(exc).__name__,
                        exc,
                    )

                    if attempt == times:
                        raise

                    if delay > 0:
                        time.sleep(delay)

            raise RuntimeError("Retry attempts exhausted.")

        return wrapper

    return decorator
