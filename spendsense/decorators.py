from __future__ import annotations # This ensures Python treats all type hints like wallet:Budgetwallet
# as strings rather than evaluating them immediately.
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from spendsense.models import BudgetWallet

from collections.abc import Callable
from functools import wraps
import time


from spendsense.logger_config import setup_logger
from spendsense.storage import save_wallet_snapshot

logger = setup_logger()

def log_operation(func: Callable[..., Any]) -> Callable[..., Any]:
    """ Decorator that logs function execution time in milliseconds."""

    @wraps(func) #so original function's name and docstring preserved.
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter() #measure the starting time
        result = func(*args, *kwargs) # we calling the function
        elapsed_ms = (time.perf_counter() - start) * 1000 #we check the time differenes and multiply by 1000
        logger.info("Executed '%s' in %.2f ms",func.__name__, elapsed_ms)
        return result
    return wrapper

class WalletSession: # Context Manger

    def __init__(self, wallet: BudgetWallet) -> None:
        self.wallet = wallet

    def __enter__(self) -> BudgetWallet:
        logger.info("Opened wallet session for owner: %s",self.wallet.owner)
        return self.wallet

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_val: BaseException | None,
            exc_tb: Any,
    )-> bool:

        if exc_type is None: # Clean exit with zero unhandled errors - build the dictionary
            snapshot = {
                "owner": self.wallet.owner,
                "balance": self.wallet.balance,
                "total_spent": self.wallet.total_spent,
                "transaction_count": len(self.wallet.transactions)
            }

            save_wallet_snapshot(snapshot) # an unhandled crash happened inside the with block
            logger.info("Wallet session closed cleanly, Snapshot saved")
        else:
            logger.error(
                "Session interrupted by %s (%s). Snapshot not saved.", exc_type.__name__, exc_val)
        
        # Returning False lets any unhandled exception prpogate normally
        return False #so python never silently swallows unexpected exceptions.



if __name__ == "__main__":

    from spendsense.models import Transaction, BudgetWallet

    @log_operation
    def demo_record(wallet: BudgetWallet, csv_line: str) -> None:
        tx = Transaction.from_csv_line(csv_line)
        wallet.add_transactions(tx)

    my_wallet = BudgetWallet("Devanath", monthly_limit=3000.0)

    with WalletSession(my_wallet) as active_wallet:
        demo_record(active_wallet, "INCOME,Salary,45000.0,Monthly stipend")
        demo_record(active_wallet, "EXPENSE,Food,320.0,Lunch at cafe")


        





