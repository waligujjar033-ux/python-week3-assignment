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