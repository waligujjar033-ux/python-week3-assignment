# Python Week 3 Developer Assignment

## Overview

This repository contains seven tickets covering advanced Python concepts.

## Tickets

- T1: Shopping Cart
- T2: Legacy Bank Bug Fixing
- T3: Payroll System
- T4: Playlist and Matrix
- T5: Streaming Log Analyzer
- T6: Decorators and Context Managers
- T7: Library Management System

## Setup

Python 3.12 or higher is required.

Create a virtual environment and install the dependencies:

    python -m venv .venv
    pip install -r requirements.txt -r requirements-dev.txt
    pre-commit install

    ## T2 - Bank Module Bug Fixes

### BUG-1: Recursive Balance Property
- Cause: The balance property was calling itself repeatedly.
- Fix: Used the protected attribute `_balance` to store the balance.

### BUG-2: Missing Self Argument
- Cause: The `add_interest()` method did not include `self`.
- Fix: Added `self` as the first parameter.

### BUG-3: Missing Parent Constructor
- Cause: SavingsAccount did not initialize the parent class.
- Fix: Added `super().__init__(owner, balance)`.

### BUG-4: Shared Transaction History
- Cause: History was a class attribute shared by all accounts.
- Fix: Created an instance attribute `_history` for each account.
  Added a read-only property that returns a copy.

### BUG-5: Incorrect Account Counter
- Cause: Using `self.accounts_opened` created an instance counter
  instead of updating the shared class counter.
- Fix: Used `Account.accounts_opened` to count all accounts.

### BUG-6: Decimal Interest
- Cause: Float calculations produced fractional balance values.
- Fix: Used Decimal and ROUND_HALF_UP to calculate interest
  and store whole rupees as integers.

### BUG-7: Insufficient Funds
- Cause: Withdrawal exceeded the available account balance.
- Fix: Created InsufficientFundsError and handled it in main()
  without changing the balance or transaction history.

### Debugging Evidence

![VS Code Debugger](debug.png)

### Commit Note

BUG-1 and BUG-2 were fixed in a combined commit because
the missing self argument prevented the quality checks
from passing after BUG-1 alone.

## T3 - Payroll System

### How to Run

- `python -m payroll`
- `python -m payroll --mro`

### SOLID Principles

#### 1. Open/Closed Principle (OCP)

The employee registry in from_dict() allows new employee
types to be added without changing existing classes.
The Intern class was added in a separate commit without
modifying the existing payroll logic.

#### 2. Liskov Substitution Principle (LSP)

The report uses the Employee interface without checking
individual employee types. Every employee subclass can
be used in place of the base Employee class.

#### 3. Single Responsibility Principle (SRP)

The loader reads and validates employee data, while the
report formats payroll information. Each module has
its own separate responsibility.

## T4 - Playlist and Matrix with Magic Methods

### Part A: Playlist System

The playlist system demonstrates abstract classes, frozen
dataclasses, magic methods, and operator overloading.

Features:
- Abstract Track class
- Immutable Song and Podcast classes
- Playlist creation and track management
- Duplicate track prevention
- Playlist merging, indexing, and slicing
- Track membership and playlist equality
- Song sorting by artist and title
- Total duration calculation
- Error handling
- 20 assertion test cases

Run the demonstration:

```bash
python t4_playlist.py
```

Run the tests:

```bash
python t4_playlist.py --test
```

### Part B: Matrix System

The Matrix class demonstrates mathematical operations
using Python magic methods.

Features:
- Matrix addition and subtraction
- Matrix and scalar multiplication
- Reverse scalar multiplication
- Row and tuple indexing
- Matrix equality and shape property
- Matrix transpose and identity matrix
- Independent copying of input data
- Aligned matrix representation
- Shape mismatch and ragged row validation
- 20 assertion test cases

Run the demonstration:

```bash
python t4_matrix.py
```

Run the tests:

```bash
python t4_matrix.py --test
```

### Testing and Code Quality

Both systems passed their assertion tests, Ruff linting,
Black formatting, and Mypy strict type checking.

## T5 — Streaming Log Analyzer

A memory-efficient log analyzer that processes log files using iterators and generators without loading the entire file into memory.

### Features

- Custom LogReader iterator and context manager.
- Frozen LogRecord dataclass.
- Lazy generator-based parsing.
- Malformed line detection.
- Time filtering using itertools.dropwhile and itertools.takewhile.
- Hourly analysis using itertools.groupby.
- Error ranking using collections.Counter.
- Single-pass report generation.
- Missing file and invalid input handling.
- Memory profiling using tracemalloc.

### Run Commands

```bash
python t5_logs.py data/app.log
python t5_logs.py data/app.log --from 10:00 --to 11:59
python make_log.py --lines 1000000 --seed 7
python t5_logs.py data/big.log --memory
```

### Memory Test Results

| Metric | Result |
|---|---|
| Generated dataset | 1,000,000 lines |
| Maximum allowed peak memory | 10 MB |
| Actual peak memory | 2.17 MB |
| Result | PASS |

The analyzer processes records lazily instead of storing all log records in memory.

The filtered report stops reading at line 14, demonstrating lazy processing.

The generated data/big.log file is excluded from Git using .gitignore.

### Quality Checks

- Ruff: Passed.
- Black: Passed.
- Mypy strict: Passed.

## T6 - Decorators and Context Managers Toolkit

A reusable Python toolkit demonstrating decorators,
closures, context managers, caching and runtime type validation.

### Features

- Timer decorator for measuring execution time.
- Retry decorator with configurable attempts and delay.
- Function call and exception logging.
- Stateful call-counting decorator.
- Rate limiting with a custom RateLimitError.
- Runtime argument type validation.
- Timer context manager.
- Atomic file writing with automatic cleanup.
- Fibonacci caching using lru_cache.
- Multiple file handling using ExitStack.
- Exception suppression using contextlib.suppress.

### Run the Demo

    python t6_demo.py

### Run Automated Tests

    python t6_demo.py --test

### Test Results

- Automated assert tests: Passed
- Ruff: Passed
- Black: Passed
- Mypy strict: Passed
- Assignment sample output: Matched

### Concepts Practiced

Decorators, closures, functools.wraps, lru_cache,
context managers, custom exceptions, logging,
type hints and file handling.

## T7 - Library Management System

A command-line library management system demonstrating
object-oriented programming, design patterns, data persistence,
encapsulation, and error handling.

### Features

- Book listing and availability tracking.
- Case-insensitive search by title or author.
- Book borrowing with a 14-day loan period.
- Maximum three active loans per member.
- Borrowing restrictions for overdue members.
- Book returns and automatic fine calculation.
- Standard member fine: Rs 20 per overdue day.
- Student member fine: Rs 10 per overdue day.
- Maximum fine of Rs 1,000 per loan.
- FIFO waiting lists using deque.
- Automatic reservation of returned books.
- Observer-based availability notifications.
- Member information and overdue reports.
- JSON persistence with atomic file writing.
- Corrupt JSON backup and automatic recovery.
- Nested JSON record validation.
- Validated properties and protected attributes.
- Rich tables for command-line output.
- Timestamped operation logging.
- Graceful exit using Ctrl+C.

### Project Structure

- library/models.py: Book, Member and Loan models.
- library/errors.py: Custom exception classes.
- library/fines.py: Fine calculation strategies.
- library/storage.py: JSON and in-memory storage.
- library/services.py: Library business logic.
- library/cli.py: Command-line interface.
- library/__main__.py: Application entry point.
- library/__init__.py: Package documentation.

### Run the Application

Run using the current date:

```bash
python -m library
```

Run using a fixed date for reproducible testing:

```bash
python -m library --today 2026-11-27
```

### Design Patterns

#### Strategy Pattern

StandardFine and StudentFine implement different fine
calculation strategies through the FinePolicy protocol.

#### Observer Pattern

The Library class supports notification subscribers.
Subscribers receive notifications when a returned book
is reserved for a waiting member.

#### Dependency Injection

The Library class receives a Storage implementation
and a date provider through its constructor.

JsonStorage provides persistent storage, while
InMemoryStorage supports isolated testing.

### Data Persistence

Library records are saved automatically after successful
changes using atomic file writing.

Invalid JSON files are backed up to library.json.bak,
and starter data is loaded automatically.

Generated JSON files and application logs are excluded
from version control.

### UML Class Diagram

![Class Diagram](docs/classes.png)

### Testing Results

| Test | Result |
|---|---|
| Assignment sample output | Passed |
| JSON persistence | Passed |
| Corrupt JSON recovery | Passed |
| Additional business logic tests | 12 passed |
| Nested JSON validation tests | 7 passed |
| Model and integration tests | 10 passed |
| Observer notifications | Passed |
| Ruff | Passed |
| Black | Passed |
| Mypy strict | Passed |

### Git Workflow

The library management system was developed on the
feature/library branch using separate commits for
individual features, fixes and improvements.

## Code Quality

Run the following commands to verify the repository:

```bash
python -m ruff check .
python -m black --check .
python -m mypy --strict .
pre-commit run --all-files
```

All quality checks passed across 25 Python source files.

## Challenges and Learning Experience

One of the most challenging parts was implementing
the library management system because it required
multiple classes and modules to work together.

The project demonstrates how encapsulation, abstraction,
design patterns, dependency injection, error handling,
and type hints can be combined to build a maintainable
Python application.

The streaming log analyzer also demonstrates how
iterators and generators can process large files
while maintaining low memory usage.

## T1 - Shopping Cart

An object-oriented shopping cart system demonstrating
encapsulation, properties, classes, input validation,
discount calculation and checkout functionality.

### Run the Application

```bash
python t1_cart.py
```

### UML Class Diagram

![Class Diagram](docs/classes.png)


A legacy banking module improved through debugging,
exception handling, inheritance and encapsulation.

### Run the Application

```bash
python t2_bugfix.py
```