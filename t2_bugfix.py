# t2_bugfix.py — legacy bank module
from decimal import Decimal, ROUND_HALF_UP


class InsufficientFundsError(Exception):
    """Raised when an account has insufficient funds."""


class Account:
    """Represent a bank account."""

    bank_name = "Sprint Bank"
    accounts_opened = 0

    def __init__(self, owner: str, balance: int = 0) -> None:
        """Initialize a bank account."""
        self.owner = owner
        self.balance = balance
        self._history: list[tuple[str, int]] = []
        Account.accounts_opened += 1

    @property
    def balance(self) -> int:
        """Return the current balance."""
        return self._balance

    @balance.setter
    def balance(self, value: int) -> None:
        """Validate and store the balance."""
        if value < 0:
            raise ValueError("balance cannot be negative")
        self._balance = value

    @property
    def history(self) -> list[tuple[str, int]]:
        """Return a copy of the account transaction history."""
        return self._history.copy()

    def deposit(self, amount: int) -> None:
        """Deposit money into the account."""
        self.balance += amount
        self._history.append(("deposit", amount))

    def withdraw(self, amount: int) -> None:
        """Withdraw money if sufficient funds are available."""
        if amount > self.balance:
            raise InsufficientFundsError(
                f"{self.owner} has only Rs {self.balance:,}; "
                f"cannot withdraw Rs {amount:,}."
            )

        self.balance -= amount
        self._history.append(("withdraw", amount))

    def __str__(self) -> str:
        """Return a formatted account description."""
        return f"{self.owner}: Rs {self.balance:,}"


class SavingsAccount(Account):
    """Represent a savings account."""

    def __init__(
        self,
        owner: str,
        balance: int = 0,
        rate: Decimal = Decimal("0.05"),
    ) -> None:
        """Initialize a savings account."""
        super().__init__(owner, balance)
        self.rate = rate

    def add_interest(self) -> None:
        """Calculate and deposit rounded interest."""
        interest = Decimal(self.balance) * self.rate
        rounded = interest.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        self.deposit(int(rounded))


def main() -> None:
    """Demonstrate bank account operations."""
    ali = Account("Ali", 5000)
    sara = SavingsAccount("Sara", 20000)
    ali.deposit(1500)
    sara.add_interest()
    print(ali)
    print(sara)
    print("Ali history:", ali.history)
    print("Sara history:", sara.history)
    print("Accounts opened:", Account.accounts_opened)
    try:
        ali.withdraw(10000)
    except InsufficientFundsError as error:
        print(f"Error: {error}")

    print(ali)


if __name__ == "__main__":
    main()
