from __future__ import annotations

import argparse
import random
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path


def generate_logs(
    lines: int,
    seed: int,
) -> Iterator[str]:
    """Generate log lines lazily using a fixed random seed."""

    rng = random.Random(seed)

    start = datetime(2026, 11, 26)

    events = [
        ("INFO", "auth", "User logged in"),
        ("INFO", "cart", "Checkout started"),
        ("INFO", "payments", "Payment received"),
        ("WARNING", "cart", "Item price changed"),
        ("WARNING", "auth", "Password attempt failed"),
        ("WARNING", "payments", "Slow response"),
        ("ERROR", "payments", "Card declined"),
        ("ERROR", "payments", "Gateway timeout"),
        ("ERROR", "db", "Connection lost"),
        ("INFO", "db", "Reconnected"),
    ]

    for index in range(lines):
        timestamp = start + timedelta(seconds=index * 86400 // max(lines, 1))

        level, module, message = rng.choice(events)

        if rng.random() < 0.005:
            yield (f"{timestamp:%Y-%m-%d %H:%M}:xx " f"{level} [{module}] {message}\n")

        else:
            yield (f"{timestamp:%Y-%m-%d %H:%M:%S} " f"{level} [{module}] {message}\n")


def main() -> int:
    """Generate a large log file."""

    parser = argparse.ArgumentParser(description="Generate a large sample log file")

    parser.add_argument(
        "--lines",
        type=int,
        default=1000000,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=7,
    )

    args = parser.parse_args()

    if args.lines <= 0:
        print("Error: lines must be greater than zero.")
        return 1

    path = Path("data/big.log")

    try:
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with path.open("w", encoding="utf-8") as file:
            for line in generate_logs(
                args.lines,
                args.seed,
            ):
                file.write(line)

        size = path.stat().st_size / (1024 * 1024)

        print(f"Wrote {args.lines:,} lines to " f"{path.as_posix()} ({size:.1f} MB)")

        return 0

    except OSError as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
