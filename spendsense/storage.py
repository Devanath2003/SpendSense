# We need to feed rows from the csv file into the wallet without loading the eniter file into RAM at once,
# ans save the final wallet snapshot as JSON

from pathlib import Path

import json
from collections.abc import Iterator
from spendsense.logger_config import setup_logger

BASE_DIR = Path(__file__).resolve().parent.parent
logger = setup_logger()

def stream_csv_row(filepath: Path) -> Iterator[str]:

    try:
        with filepath.open(mode="r", encoding="utf-8") as file:
            for line in file:
                clean_line = line.strip()
                if not clean_line or clean_line.startswith("#"):
                    continue

                yield clean_line

    except FileNotFoundError as e:
        logger.error("File %s not found : %s", filepath, e)
        return

def save_wallet_snapshot(wallet_data: dict[str, object], filepath: Path | None = None) -> bool:

    if not filepath:
        filepath = BASE_DIR/"data"/"wallet_state.json"

    filepath.parent.mkdir(parents=True, exist_ok=True)
    try:
        with filepath.open (mode="w", encoding="utf-8") as f:
            json.dump(wallet_data, f, indent=2)
    except (OSError, TypeError) as err:
        logger.error("Failed to save wallet snapshot: %s", err)
        return False
    else:
        logger.info("Wallet snapshot saved to %s", filepath)
        return True


if __name__ == "__main__":

    from spendsense.models import BudgetWallet, Transaction
    from spendsense.exceptions import BudgetExceededError, InvalidTransactionError

    wallet = BudgetWallet("Devanath", monthly_limit=3000.0)

    lines = stream_csv_row(BASE_DIR/"data"/"raw_transactions.csv")
    for line in lines:
        try:
            tra = Transaction.from_csv_line(line)
            wallet.add_transactions(tra)
        except (InvalidTransactionError, BudgetExceededError) as err:
            logger.warning("Corrupted transaction %s",err)

    save_wallet_snapshot({"owner":wallet.owner, "balance": wallet.balance, "total_spent": wallet.total_spent})


        
        

