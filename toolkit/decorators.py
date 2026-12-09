from __future__ import annotations

import inspect
import logging
import math
import time
from collections.abc import Callable
from functools import wraps
from types import UnionType
from typing import Generic, TypeVar, Union, get_args, get_origin, get_type_hints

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


class RateLimitError(Exception):
    """Represent a function rate limit violation."""

    def __init__(
        self,
        message: str,
        retry_after: int,
    ) -> None:
        """Initialize the rate limit error."""

        super().__init__(message)
        self.retry_after = retry_after


def rate_limit(
    calls: int,
    per: float,
    *,
    clock: Callable[[], float] = time.monotonic,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Limit function calls within a given time period."""

    if calls < 1:
        raise ValueError("calls must be at least 1.")

    if per <= 0:
        raise ValueError("per must be greater than zero.")

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        """Add rate limiting to a function."""

        timestamps: list[float] = []

        @wraps(func)
        def wrapper(*args: object, **kwargs: object) -> T:
            """Execute the function within its rate limit."""

            now = clock()

            while timestamps and now - timestamps[0] >= per:
                timestamps.pop(0)

            if len(timestamps) >= calls:
                retry_after = math.ceil(per - (now - timestamps[0]))

                raise RateLimitError(
                    f"{func.__name__} allows {calls} calls "
                    f"per {per:g}s; retry in {retry_after}s.",
                    retry_after,
                )

            timestamps.append(now)

            return func(*args, **kwargs)

        return wrapper

    return decorator


def _matches_type(value: object, hint: object) -> bool:
    """Check whether a value matches a supported type hint."""

    origin = get_origin(hint)

    if origin in (Union, UnionType):
        return any(_matches_type(value, option) for option in get_args(hint))

    if hint is type(None):
        return value is None

    if hint is int:
        return type(value) is int

    if hint is bool:
        return type(value) is bool

    if hint is float:
        return type(value) is float

    if hint is str:
        return isinstance(value, str)

    if hint is list or origin is list:
        return isinstance(value, list)

    if hint is dict or origin is dict:
        return isinstance(value, dict)

    return True


def validate_types(
    func: Callable[..., T],
) -> Callable[..., T]:
    """Validate function arguments against their type hints."""

    hints = get_type_hints(func)
    signature = inspect.signature(func)

    @wraps(func)
    def wrapper(*args: object, **kwargs: object) -> T:
        """Validate arguments before executing the function."""

        bound = signature.bind(*args, **kwargs)
        bound.apply_defaults()

        for name, value in bound.arguments.items():

            if name not in hints:
                continue

            hint = hints[name]

            if not _matches_type(value, hint):

                expected = getattr(
                    hint,
                    "__name__",
                    str(hint),
                )

                raise TypeError(
                    f"{func.__name__}() argument '{name}' "
                    f"must be {expected}, "
                    f"got {type(value).__name__}."
                )

        return func(*args, **kwargs)

    return wrapper
