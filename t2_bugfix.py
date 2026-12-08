# t2_bugfix.py — legacy bank module


class Account:
    """Represent a bank account."""

    bank_name = "Sprint Bank"
    accounts_opened = 0

    def __init__(self, owner: str, balance: int = 0) -> None:
        """Initialize a bank account."""
        self.owner = owner
        self.balance = balance
        self._history: list[tuple[str, int | float]] = []
        Account.accounts_opened += 1

    @property
    def balance(self) -> int | float:
        """Return the current balance."""
        return self._balance

    @balance.setter
    def balance(self, value: int | float) -> None:
        """Validate and store the balance."""
        if value < 0:
            raise ValueError("balance cannot be negative")
        self._balance = value

    @property
    def history(self) -> list[tuple[str, int | float]]:
        """Return a copy of the account transaction history."""
        return self._history.copy()

    def deposit(self, amount: int | float) -> None:
        """Deposit money into the account."""
        self.balance += amount
        self._history.append(("deposit", amount))

    def withdraw(self, amount: int | float) -> None:
        """Withdraw money from the account."""
        self.balance -= amount
        self._history.append(("withdraw", amount))

    def __str__(self) -> str:
        """Return a formatted account description."""
        return f"{self.owner}: Rs {self.balance:,}"


class SavingsAccount(Account):
    """Represent a savings account."""

    def __init__(self, owner: str, balance: int = 0, rate: float = 0.05) -> None:
        """Initialize a savings account."""
        super().__init__(owner, balance)
        self.rate = rate

    def add_interest(self) -> None:
        """Add interest to the account."""
        self.deposit(self.balance * self.rate)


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
    ali.withdraw(10000)
    print(ali)


if __name__ == "__main__":
    main()
