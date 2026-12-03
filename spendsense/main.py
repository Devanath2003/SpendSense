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

def load_initial_transactions(wallet: BudgetWallet  )