# t2_bugfix.py — legacy bank module
class Account:
    bank_name = "Sprint Bank"
    accounts_opened = 0
    history = []

    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance
        self.accounts_opened += 1

    @property
    def balance(self):
        return self.balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("balance cannot be negative")
        self.balance = value

    def deposit(self, amount):
        self.balance += amount
        self.history.append(("deposit", amount))

    def withdraw(self, amount):
        self.balance -= amount
        self.history.append(("withdraw", amount))

    def __str__(self):
        return f"{self.owner}: Rs {self.balance:,}"


class SavingsAccount(Account):
    def __init__(self, owner, balance=0, rate=0.05):
        self.rate = rate

    def add_interest():
        self.deposit(self.balance * self.rate)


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