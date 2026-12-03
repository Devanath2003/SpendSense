from spendsense import(
    BASE_DIR,
    BudgetWallet,
    BudgetExceededError,
    Expense,
    Income,
    InvalidTransactionError,
    Transaction,
    WalletSession,
    generate_analytics_report,
    setup_logger,
    stream_csv_row,

)


logger = setup_logger()

def load_initial_transactions(wallet: BudgetWallet) -> int:
    """ Stream CSV records into the wallet and return count of skipped rows."""

    lines = stream_csv_row(BASE_DIR/"data"/"raw_transactions.csv")
    skipped_row = 0

    for line in lines:
        try:
            trans = Transaction.from_csv_line(line)
            wallet.add_transactions(trans)
        except (InvalidTransactionError, BudgetExceededError) as err:
            skipped_row += 1
            logger.warning("Corrupted tranfer - %s : %s",line,err)

    return skipped_row

def display_overview(wallet: BudgetWallet) -> None:
    """Display informations"""

    print("         WALLET\n")
    print(f"{'Owner:':<26} {wallet.owner}")
    print(f"{'Balance:':<26} {wallet.balance}")
    print(f"{'Monthly Limit:':<26} {wallet.monthly_limit}")
    print(f"{'Total Spent:':<26} {wallet.total_spent}")
    print(f"{'Remaining Budget':<26} {wallet.monthly_limit - wallet.total_spent}")

    print("\n       TRANSACTION LEDGER")

    if not wallet.transactions:
        print("No transactions recorded yet.")
        return

    for idx, tx in enumerate(wallet.transactions, start=1):
        print(f"    {idx}. {tx}")

def display_analytics(wallet: BudgetWallet) -> None:
    """Print category berakdown and top expenses"""

    report = generate_analytics_report(wallet)

    print("\n   SPENDING BY CATEGORY")

    spending_map = report["spending_by_category"]
    if isinstance(spending_map,dict):
        for category, total in spending_map.items():
            print(f"    > {category:<16} {total:.2f}")

    print("\n   TOP EXPENSES")
    top_list = report["top_expenses"]
    if isinstance(top_list,dict):
        for item in top_list:
            print(f"    > {item}")
    

def add_manual_transaction(wallet: BudgetWallet) -> None:
    """ Allow users to add the transaction manually"""
    print("     MANUAL TRANSACTION UPDATE\n")
    tx_type = input("   Transaction type (INCOME/EXPENSE) - E for Expense and I for Income: ").strip().upper()
    category = input("   Category (e.g. Food, Salary, Travel): ").strip()
    raw_amount = input("   Amount: ").strip()
    description = input("   Description: ").strip()

    try:
        amount = float(raw_amount)

        if tx_type == "E" or tx_type == "EXPENSE":
            tx: Transaction = Expense(category, amount, description)
        elif tx_type == "I" or tx_type == "INCOME":
            tx: Transaction = Income(category, amount, description)
        else:
            raise InvalidTransactionError("Type must be INCOME(I) OR EXPENSE(E)")

        wallet.add_transactions(tx)
        print(f"Recorded: {tx}")

    except ValueError :
        print(" :{ Invalid amount entered. Please ente a numberic value")
    except (InvalidTransactionError, BudgetExceededError) as err:
        logger.warning("Rejected manual transacitons: %s", err)
        print(f"Transaction rejected: {err}")


def update_monthly_limit(wallet: BudgetWallet) -> None:

    """Update wallet monthly spending limit via encapsulated property setter."""

    raw_limit = input("Enter new monthly spending limit: ").strip()

    try:
        wallet.monthly_limit = float(raw_limit)
        print(f"Monthly limit updated to {wallet.monthly_limit:.2f}")
    except ValueError as err:
        print(f"Invalid limit: {err}")

def main() -> None:

    wallet = BudgetWallet("Devanath", monthly_limit=3000.0)

    with WalletSession(wallet) as active_wallet:

        skipped = load_initial_transactions(active_wallet)
        print(f"\nLoaded initial transactions ({skipped}) invalid row skipped.")


        while True:
            print("\n>>>  SpendSense Personal Budget Engine <<<\n")
            print("1. View Wallet Info & Transaction History")
            print("2. View Cateogry Anlytics & Top Expenses")
            print("3. Add New Transaction (Income / Expense)")
            print("4. Update Monthly Budget Limit")
            print("5. Save & Exit")

            choice = int(input("\nSelect an option (1-5): ").strip())

            if choice == 1:
                display_overview(active_wallet)
            elif choice == 2:
                display_analytics(active_wallet)
            elif choice == 3:
                add_manual_transaction(active_wallet)
            elif choice == 4:
                update_monthly_limit(active_wallet)
            elif choice == 5:
                print("\nclossing session and saving wallet snapshot..")
            else:
                print("Invalid option . Please choose 1 - 5.")

if __name__ == "__main__":
    main()