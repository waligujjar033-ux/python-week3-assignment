"""Demonstrate the decorators and context managers toolkit."""

from __future__ import annotations

import argparse
import io
import logging
import sys
import time
from contextlib import ExitStack, suppress
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from toolkit import (
    RateLimitError,
    Timer,
    atomic_write,
    count_calls,
    log_calls,
    rate_limit,
    retry,
    timer,
    validate_types,
)


@timer
def slow_square(number: int) -> int:
    """Calculate the square after a short delay."""

    time.sleep(0.2)
    return number * number


class FakeClock:
    """Simulate time without real waiting."""

    def __init__(self) -> None:
        """Initialize the simulated clock."""

        self._current = 0.0

    def __call__(self) -> float:
        """Return current time and advance the clock."""

        current = self._current
        self._current += 2.5
        return current


@lru_cache(maxsize=None)
def fib(number: int) -> int:
    """Calculate a Fibonacci number using caching."""

    if number < 2:
        return number

    return fib(number - 1) + fib(number - 2)


@validate_types
def create_user(name: str, age: int) -> dict[str, str | int]:
    """Create a user dictionary."""

    return {"name": name, "age": age}


def demo_timer() -> None:
    """Demonstrate the timer decorator."""

    stream = io.StringIO()
    handler = logging.StreamHandler(stream)

    logger = logging.getLogger("slow_square")

    old_level = logger.level
    old_propagate = logger.propagate

    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.addHandler(handler)

    try:
        result = slow_square(4)

        print(f"slow_square(4) = {result} " f"[{stream.getvalue().strip()}]")

    finally:
        logger.removeHandler(handler)
        logger.setLevel(old_level)
        logger.propagate = old_propagate
        handler.close()
        stream.close()


def demo_retry() -> None:
    """Demonstrate retrying a failed function."""

    attempts = 0

    @retry(times=3)
    def flaky_fetch() -> dict[str, str]:
        """Simulate an unreliable server."""

        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise ConnectionError("server busy")

        return {"status": "ok"}

    print(f"flaky_fetch returned {flaky_fetch()}")


def demo_fibonacci() -> None:
    """Demonstrate Fibonacci caching."""

    fib.cache_clear()

    result = fib(80)
    info = fib.cache_info()

    print(f"fib(80) = {result:,} " f"(cache hits: {info.hits}, misses: {info.misses})")


def demo_rate_limit() -> None:
    """Demonstrate rate limiting with a fake clock."""

    clock = FakeClock()

    @rate_limit(calls=5, per=60, clock=clock)
    def send_sms() -> str:
        """Simulate sending an SMS."""

        return "SMS sent"

    for _ in range(5):
        send_sms()

    print("send_sms: 5 calls ok")

    try:
        send_sms()

    except RateLimitError as exc:
        print(f"Error: {exc}")


def demo_validate_types() -> None:
    """Demonstrate runtime type validation."""

    print(f"create_user('Ali', 20) -> " f"{create_user('Ali', 20)}")

    try:
        create_user("Ali", "20")

    except TypeError as exc:
        print(f"Error: {exc}")


def demo_count_calls() -> None:
    """Demonstrate counting function calls."""

    @count_calls
    def greet() -> str:
        """Return a greeting."""

        return "Hello"

    for _ in range(3):
        greet()

    print(f"greet has been called {greet.calls} times")


def demo_atomic_write() -> None:
    """Demonstrate successful and failed atomic writes."""

    path = Path("report.txt")

    with atomic_write(path) as file:
        file.write("Original report data.")

    print("Wrote report.txt atomically.")

    try:
        with atomic_write(path) as file:
            file.write("Incomplete report data.")

            raise ValueError("write failed")

    except ValueError:
        assert path.read_text(encoding="utf-8") == "Original report data."

        print("Error: write failed, " "report.txt left unchanged.")


def demo_exit_stack() -> None:
    """Demonstrate opening multiple files together."""

    with TemporaryDirectory() as directory:

        folder = Path(directory)

        paths = [
            folder / "file1.txt",
            folder / "file2.txt",
            folder / "file3.txt",
        ]

        for path in paths:
            path.write_text("Sample data", encoding="utf-8")

        with ExitStack() as stack:

            files = [
                stack.enter_context(path.open("r", encoding="utf-8")) for path in paths
            ]

            print(f"Opened {len(files)} files with ExitStack.")

        with suppress(FileNotFoundError):
            (folder / "missing.txt").unlink()


def demo_context_timer() -> None:
    """Demonstrate measuring a code block."""

    with Timer() as block_timer:
        time.sleep(0.3)

    print(f"Block took {block_timer.elapsed:.2f}s")


def demo_log_calls() -> None:
    """Demonstrate logging function calls."""

    @log_calls("toolkit.demo")
    def add(first: int, second: int) -> int:
        """Add two numbers."""

        return first + second

    add(10, 20)


def test_timer() -> None:
    """Test timer functionality and metadata."""

    assert slow_square(4) == 16
    assert slow_square.__name__ == "slow_square"
    assert slow_square.__doc__ == ("Calculate the square after a short delay.")


def test_retry() -> None:
    """Test retry success and failure."""

    attempts = 0

    @retry(times=3)
    def fetch() -> str:
        """Simulate a temporary failure."""

        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise ConnectionError("server busy")

        return "success"

    assert fetch() == "success"
    assert attempts == 3
    assert fetch.__name__ == "fetch"
    assert fetch.__doc__ == "Simulate a temporary failure."

    @retry(times=3)
    def fail() -> None:
        """Always raise an exception."""

        raise ValueError("final error")

    try:
        fail()

    except ValueError as exc:
        assert str(exc) == "final error"

    else:
        raise AssertionError("Retry did not raise an exception.")


def test_log_calls() -> None:
    """Test logging decorator functionality."""

    @log_calls("test.logger")
    def add(first: int, second: int) -> int:
        """Add two numbers."""

        return first + second

    assert add(10, 20) == 30
    assert add.__name__ == "add"
    assert add.__doc__ == "Add two numbers."


def test_count_calls() -> None:
    """Test stateful call counting."""

    @count_calls
    def greet() -> str:
        """Return a greeting."""

        return "Hello"

    assert greet.calls == 0
    assert greet() == "Hello"

    greet()
    greet()

    assert greet.calls == 3
    assert greet.__name__ == "greet"
    assert greet.__doc__ == "Return a greeting."


def test_rate_limit() -> None:
    """Test rate limiting without waiting."""

    clock = FakeClock()

    @rate_limit(calls=5, per=60, clock=clock)
    def send_sms() -> str:
        """Send an SMS message."""

        return "sent"

    for _ in range(5):
        assert send_sms() == "sent"

    try:
        send_sms()

    except RateLimitError as exc:
        assert exc.retry_after == 48

    else:
        raise AssertionError("Rate limit was not enforced.")

    assert send_sms.__name__ == "send_sms"
    assert send_sms.__doc__ == "Send an SMS message."


def test_validate_types() -> None:
    """Test runtime type validation."""

    assert create_user("Ali", 20) == {
        "name": "Ali",
        "age": 20,
    }

    try:
        create_user("Ali", "20")

    except TypeError as exc:
        assert "must be int" in str(exc)

    else:
        raise AssertionError("Invalid type was accepted.")

    assert create_user.__name__ == "create_user"
    assert create_user.__doc__ == "Create a user dictionary."

    @validate_types
    def optional_value(value: int | None) -> int | None:
        """Return an optional integer."""

        return value

    assert optional_value(None) is None
    assert optional_value(10) == 10

    @validate_types
    def check_types(
        price: float,
        active: bool,
        items: list[int],
        details: dict[str, str],
    ) -> bool:
        """Check supported argument types."""

        return active

    assert check_types(10.5, True, [1, 2], {"name": "Ali"})

    try:
        check_types("10.5", True, [1, 2], {"name": "Ali"})

    except TypeError:
        pass

    else:
        raise AssertionError("Invalid float was accepted.")


def test_context_timer() -> None:
    """Test the Timer context manager."""

    with Timer() as block_timer:
        time.sleep(0.01)

    assert block_timer.elapsed >= 0.01


def test_atomic_write() -> None:
    """Test successful and failed atomic writes."""

    with TemporaryDirectory() as directory:

        path = Path(directory) / "report.txt"

        with atomic_write(path) as file:
            file.write("Original data")

        assert path.exists()
        assert path.read_text(encoding="utf-8") == "Original data"

        try:
            with atomic_write(path) as file:
                file.write("Incomplete data")
                raise ValueError("write failed")

        except ValueError:
            pass

        else:
            raise AssertionError("Expected exception was not raised.")

        assert path.read_text(encoding="utf-8") == "Original data"
        assert not list(Path(directory).glob("*.tmp"))


def test_fibonacci() -> None:
    """Test Fibonacci results and caching."""

    fib.cache_clear()

    assert fib(80) == 23416728348467685

    info = fib.cache_info()

    assert info.hits == 78
    assert info.misses == 81


def run_tests() -> None:
    """Execute all automated toolkit tests."""

    previous_level = logging.root.manager.disable

    logging.disable(logging.CRITICAL)

    try:
        test_timer()
        test_retry()
        test_log_calls()
        test_count_calls()
        test_rate_limit()
        test_validate_types()
        test_context_timer()
        test_atomic_write()
        test_fibonacci()

    finally:
        logging.disable(previous_level)

    print("All tests passed.")


def main() -> None:
    """Run the toolkit demonstration or automated tests."""

    parser = argparse.ArgumentParser(
        description="Decorators and context managers toolkit"
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Run automated tests",
    )

    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stdout,
    )

    demo_timer()
    demo_retry()
    demo_fibonacci()
    demo_rate_limit()
    demo_validate_types()
    demo_count_calls()
    demo_atomic_write()
    demo_exit_stack()
    demo_context_timer()
    demo_log_calls()


if __name__ == "__main__":
    main()
