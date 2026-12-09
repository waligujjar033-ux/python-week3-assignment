"""Command-line interface for the library management system."""

import argparse
import logging
from collections.abc import Callable
from datetime import date
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .errors import (
    BookNotFoundError,
    LibraryError,
    LoanNotFoundError,
    OverdueError,
)
from .models import Book
from .services import Library
from .storage import JsonStorage


def ask_choice(
    prompt: str,
    options: list[str],
    validator: Callable[[str], None] | None = None,
) -> str:
    """Ask the user to select a valid option."""

    while True:
        choice = input(prompt).strip()

        if validator is not None:
            validator(choice)

        if choice in options:
            return choice

        print("Invalid choice! Try again.")


def show_error(message: str) -> None:
    """Display and log an error message."""

    print(f"Error: {message}")
    logging.getLogger(__name__).error(message)


def validate_menu(choice: str) -> None:
    """Validate the main menu selection."""

    if choice not in ["1", "2", "3", "4", "5", "6", "7"]:
        raise LibraryError("choose a number from 1 to 7.")


def setup_logging() -> None:
    """Configure library activity logging."""

    log_directory = Path("logs")
    log_directory.mkdir(exist_ok=True)

    logging.basicConfig(
        filename=log_directory / "library.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        encoding="utf-8",
    )


def show_books(
    library: Library,
    console: Console,
    books: list[Book],
) -> None:
    """Display books in a Rich table."""

    table = Table()

    table.add_column("ID")
    table.add_column("Title")
    table.add_column("Author")
    table.add_column("Copies", justify="right")
    table.add_column("Free", justify="right")

    for book in books:
        table.add_row(
            book.book_id,
            book.title,
            book.author,
            str(book.copies),
            str(library.available_copies(book.book_id)),
        )

    console.print(table)


def search_books(
    library: Library,
    console: Console,
) -> None:
    """Search books by title or author."""

    query = input("Search: ").strip()

    results = library.search(query)

    show_books(library, console, results)

    print(f"{len(results)} matches.")


def borrow_book(library: Library) -> None:
    """Handle book borrowing and waiting list requests."""

    member_id = input("Member ID: ").strip().upper()

    member = library.get_member(member_id)

    while True:
        book_id = input("Book ID: ").strip().upper()

        try:
            book = library.get_book(book_id)
            break

        except BookNotFoundError:
            show_error(f"no book with ID {book_id}.")

    for loan in library.member_loans(member_id):
        if loan.is_overdue(library.today):
            overdue_book = library.get_book(loan.book_id)

            raise OverdueError(
                f"{member.name} has an overdue book: " f"{overdue_book.title}."
            )

    if len(library.member_loans(member_id)) >= 3:
        raise LibraryError(f"{member.name} has reached the borrowing limit of 3.")

    has_hold = member_id in library.held_members(book_id)

    if library.available_copies(book_id) == 0 and not has_hold:

        choice = ask_choice(
            f"No copy of {book.title} is free. " "Join the waiting list? (y/n): ",
            ["y", "n", "Y", "N"],
        )

        if choice.lower() == "y":
            position = library.join_waiting_list(member_id, book_id)

            print(
                f"{member.name} is #{position} on the "
                f"waiting list for {book.title}."
            )

        return

    loan = library.borrow(member_id, book_id)

    print(f"{member.name} borrowed {book.title}. " f"Due {loan.due_date}.")


def return_book(
    library: Library,
    notices: list[str],
) -> None:
    """Handle book returns and display applicable fines."""

    member_id = input("Member ID: ").strip().upper()
    member = library.get_member(member_id)

    book_id = input("Book ID: ").strip().upper()
    book = library.get_book(book_id)

    for loan in library.member_loans(member_id):

        if loan.book_id != book_id:
            continue

        days_late = loan.days_late(library.today)

        rate = 20 if member.membership == "standard" else 10

        fine = library.return_book(loan.loan_id)

        print(
            f"Returned {book.title}, {days_late} days late. "
            f"Fine: Rs {fine} "
            f"({member.membership}, Rs {rate}/day)."
        )

        for notice in notices:
            print(f"Notice: {notice}")

        notices.clear()

        return

    raise LoanNotFoundError(f"No active loan for {member.name} and {book.title}.")


def show_members(
    library: Library,
    console: Console,
) -> None:
    """Display registered members and outstanding fines."""

    table = Table()

    table.add_column("ID")
    table.add_column("Name")
    table.add_column("Type")
    table.add_column("Loans", justify="right")
    table.add_column("Fines owed", justify="right")

    for member in library.members:
        table.add_row(
            member.member_id,
            member.name,
            member.membership,
            str(len(library.member_loans(member.member_id))),
            f"Rs {member.fines_owed}",
        )

    console.print(table)


def show_overdue(
    library: Library,
    console: Console,
) -> None:
    """Display overdue loans and their current fines."""

    print(f"Overdue report as of {library.today}")

    table = Table()

    table.add_column("Member")
    table.add_column("Book")
    table.add_column("Due")
    table.add_column("Days", justify="right")
    table.add_column("Fine", justify="right")

    for record in library.overdue_report():
        table.add_row(
            record["member_name"],
            record["book_title"],
            str(record["due_date"]),
            str(record["days_late"]),
            f"Rs {record['fine']}",
        )

    console.print(table)

    member_count, total_fine = library.overdue_summary()

    print(f"{member_count} members overdue, " f"Rs {total_fine} in fines so far.")


def run_menu(
    library: Library,
    console: Console,
) -> None:
    """Run the interactive library menu."""

    notices: list[str] = []

    def screen_subscriber(message: str) -> None:
        """Collect notices for display after a return."""

        notices.append(message.replace("reserved for", "held for"))

    def log_subscriber(message: str) -> None:
        """Write reservation notifications to the log."""

        logging.getLogger(__name__).info("Notice: %s", message)

    library.subscribe(screen_subscriber)
    library.subscribe(log_subscriber)

    print(
        f"Loaded {len(library.books)} books, "
        f"{len(library.members)} members, "
        f"{len(library.active_loans)} active loans."
    )

    print("\n===== Library =====")
    print("1. Books 2. Search 3. Borrow 4. Return " "5. Members 6. Overdue 7. Exit")

    while True:
        try:
            choice = ask_choice(
                "\nChoose: ",
                ["1", "2", "3", "4", "5", "6", "7"],
                validator=validate_menu,
            )

            if choice == "1":
                show_books(library, console, library.books)

            elif choice == "2":
                search_books(library, console)

            elif choice == "3":
                borrow_book(library)

            elif choice == "4":
                return_book(library, notices)

            elif choice == "5":
                show_members(library, console)

            elif choice == "6":
                show_overdue(library, console)

            elif choice == "7":
                print("Goodbye")
                break

        except LibraryError as exc:
            show_error(str(exc))


def main() -> None:
    """Start the library management system."""

    parser = argparse.ArgumentParser(description="Library Management System")

    parser.add_argument(
        "--today",
        help="Set today's date in YYYY-MM-DD format.",
    )

    args = parser.parse_args()

    try:
        setup_logging()

        today_function: Callable[[], date] = date.today

        if args.today is not None:
            fixed_date = date.fromisoformat(args.today)

            def custom_today() -> date:
                """Return the supplied testing date."""

                return fixed_date

            today_function = custom_today

        storage = JsonStorage()

        library = Library(
            storage,
            today=today_function,
        )

        if storage.warning is not None:
            print(storage.warning)

        console = Console()

        run_menu(library, console)

    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye")

    except (LibraryError, ValueError, OSError) as exc:
        show_error(str(exc))


if __name__ == "__main__":
    main()
