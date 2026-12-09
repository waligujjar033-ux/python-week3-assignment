from __future__ import annotations

import logging
import time
from collections.abc import Callable
from functools import wraps
from typing import Generic, TypeVar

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


def log_calls(
    logger_name: str,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Log function calls, results and exceptions."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        """Add logging behavior to a function."""

        logger = logging.getLogger(logger_name)

        @wraps(func)
        def wrapper(*args: object, **kwargs: object) -> T:
            """Execute the function and log its activity."""

            logger.info("Calling %s", func.__name__)

            try:
                result = func(*args, **kwargs)

                logger.info(
                    "%s completed successfully",
                    func.__name__,
                )

                return result

            except Exception as exc:
                logger.error(
                    "%s failed (%s: %s)",
                    func.__name__,
                    type(exc).__name__,
                    exc,
                )

                raise

        return wrapper

    return decorator


class count_calls(Generic[T]):
    """Count how many times a decorated function is called."""

    def __init__(self, func: Callable[..., T]) -> None:
        """Initialize the function and call counter."""

        self._func = func
        self._calls = 0

        self.__name__ = func.__name__
        self.__doc__ = func.__doc__

    @property
    def calls(self) -> int:
        """Return the total number of function calls."""

        return self._calls

    def __call__(
        self,
        *args: object,
        **kwargs: object,
    ) -> T:
        """Count the call and execute the original function."""

        self._calls += 1

        return self._func(*args, **kwargs)
