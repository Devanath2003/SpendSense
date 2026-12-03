from abc import ABC, abstractmethod

from spendsense.exceptions import InvalidTransactionError, BudgetExceededError
from spendsense.decorators import log_operation

class Transaction(ABC):
    def __init__(self, category: str, amount: float, description: str) -> None:

        if not Transaction.validate_amount(amount):
            raise InvalidTransactionError(f"{amount} is invalid !")

        self.category = category.strip().title()
        self.amount = float(amount)
        self.description = description.strip()


    @staticmethod
    def validate_amount(amount: float) -> bool:
        return amount > 0


    @abstractmethod
    def net_effect(self) -> float:
        pass

    @classmethod
    def from_csv_line(cls, raw_line: str) -> "Transaction":

        parts = raw_line.strip().split(",")

        if len(parts) != 4:
            raise InvalidTransactionError("Failed due ot Insufficient data")

        tx_type, category, raw_amount, description = parts

        try:
            amount = float(raw_amount)
        except ValueError:
            raise InvalidTransactionError("Amount format not right")

        if tx_type.upper() == "EXPENSE":
            return Expense(category, amount, description)
        elif tx_type.upper() == "INCOME":
            return Income(category, amount, description)
        else:
            raise InvalidTransactionError("Invalid tax type !")



class Expense(Transaction):

    def net_effect(self) -> float:
        return -self.amount

class Income(Transaction):

    def net_effect(self) -> float:
        return +self.amount


class BudgetWallet:

    # Encapsulation 


    def __init__(self, owner: str, monthly_limit: float = 5000.0) -> None:

        self.owner = owner
        self._balance: float = 0.0
        self._monthly_limit: float = monthly_limit # we set this with setter
        self._transactions: list[Transaction] = []

    @property
    def balance(self) -> float:
        return round(self._balance,2)

    @property
    def monthly_limit(self) -> float:
        return self._monthly_limit

    @monthly_limit.setter
    def monthly_limit(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Monthly limit must be positive.")

        self._monthly_limit = float(value)

    @property
    def total_spent(self) -> float:
        return sum(tx.amount for tx in self._transactions if isinstance(tx, Expense))

    @property
    def transactions(self) -> list[Transaction]:
        return list(self._transactions)

    # Polymorphic method
    @log_operation
    def add_transactions(self, tx: Transaction) -> None:

        if isinstance(tx, Expense) and (self.total_spent + tx.amount) > self._monthly_limit:
            raise BudgetExceededError(f"Adding {tx.amount} exceeds montthly limit of {self._monthly_limit}")

        self._balance += tx.net_effect() #Polymorphism in action , BudgetWallet doesnt need if/else to know whether to add or substract

        self._transactions.append(tx) 



if __name__ == "__main__":

    wallet = BudgetWallet("Devanath", monthly_limit=1000.0)

    tra1 = "INCOME,Salary,45000.0,Monthly internship stipend"
    tra2 = "EXPENSE,Food,320.5,Lunch at cafe"

    inc = Transaction.from_csv_line(tra1)
    exp = Transaction.from_csv_line(tra2)

    wallet.add_transactions(inc)
    wallet.add_transactions(exp)

    print(inc)
    print(exp)

    print(f"Balance: {wallet.balance} | Total Spend: {wallet.total_spent}")

    print("\n",wallet.transactions)
    # Negative amount validation

    try:
        Transaction.from_csv_line("EXPENSE,INVALID_AMT,-50.0,Corrupted negative entry")
    except InvalidTransactionError as e:
        print(f" Caught expected validation error: {e}")


    try:
        big_expense = Transaction.from_csv_line("EXPENSE,Books,550.0,Clean Python book")
        wallet.add_transactions(big_expense)
    except BudgetExceededError as e:
        print(f"Caught expected budget error: {e}")

    print(f"Balance: {wallet.balance} | Total Spend: {wallet.total_spent}")



    






    

