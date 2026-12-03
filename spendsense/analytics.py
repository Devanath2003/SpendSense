from spendsense.models import BudgetWallet, Expense

def get_expenses_only(wallet: BudgetWallet) -> list[Expense]:

    transactions = wallet.transactions
    expenses = list(filter(lambda tra: isinstance(tra,Expense),transactions))

    return expenses
def get_unique_expense_categories(wallet: BudgetWallet) -> list[str]:

    uniques = {tx.category for tx in wallet.transactions if isinstance(tx,Expense)}
    return sorted(uniques)

def get_spending_by_category(wallet: BudgetWallet) -> dict[str, float]:

    expenses = get_expenses_only(wallet)
    categories = get_unique_expense_categories(wallet)

    return {cat: round(sum(tx.amount for tx in expenses if tx.category == cat),2) for cat in categories}


def get_top_expenses(wallet: BudgetWallet, top_n: int = 3) -> list[str] :

    expenses = get_expenses_only(wallet)
    top = sorted(expenses,key=lambda top: top.amount, reverse=True)[:top_n]

    return [f"{tx.category} : {tx.amount:.2f} {tx.description}" for tx in top]

def generate_analytics_report(wallet: BudgetWallet) -> dict[str, object]:

    remaining_budget = round(wallet.monthly_limit - wallet.total_spent,2)

    budget_used_percent = (round((remaining_budget/wallet.monthly_limit) * 100,2) if wallet.monthly_limit > 0 else 0.0)

    return {
        "owner": wallet.owner,
        "balance": wallet.balance,
        "monthly_limit": wallet.monthly_limit,
        "total_spent": round(wallet.total_spent,2),
        "remaining_budget": remaining_budget,
        "budget_used_percent": budget_used_percent,
        "categories": get_unique_expense_categories(wallet),
        "spending_by_category": get_spending_by_category(wallet),
        "top_expense": get_top_expenses(wallet)
    }


if __name__ == "__main__":

    from spendsense.exceptions import BudgetExceededError, InvalidTransactionError
    from spendsense.models import Transaction
    from spendsense.storage import BASE_DIR, stream_csv_row


    test_wallet = BudgetWallet("Devanth", monthly_limit=3000.0)
    csv_path = BASE_DIR/"data"/"raw_transactions.csv"

    for row in stream_csv_row(csv_path):
        try:
            tx = Transaction.from_csv_line(row)
            test_wallet.add_transactions(tx)
        except (InvalidTransactionError, BudgetExceededError):
            continue

    report = generate_analytics_report(test_wallet)

    for key, value in report.items():
        print(f"{key}: {value}")

