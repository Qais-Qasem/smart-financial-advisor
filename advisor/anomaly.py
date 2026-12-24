"""Two simple rules: a high share of failed transactions, and unusual amounts."""
import pandas as pd


def failed_rate(df: pd.DataFrame, mall: str, hours: int = 168, threshold: float = 15.0) -> dict:
    """Share of failed transactions in the last `hours` of the data.

    The window ends at the newest transaction, not at the current time,
    so the check also works on a historical file.
    """
    end = df["transaction_date"].max()
    recent = df[(df["mall_name"] == mall) & (df["transaction_date"] > end - pd.Timedelta(hours=hours))]
    failed = int((recent["transaction_status"] == "Failed").sum())
    rate = 100 * failed / len(recent) if len(recent) else 0.0
    return {"mall": mall, "transactions": len(recent), "failed": failed, "rate": round(rate, 1),
            "alert": bool(len(recent)) and rate >= threshold}


def unusual_amounts(df: pd.DataFrame, deviations: float = 3.0) -> pd.DataFrame:
    """Transactions more than `deviations` standard deviations from the mean."""
    amounts = df["transaction_amount"]
    distance = (amounts - amounts.mean()).abs()
    return df[distance > deviations * amounts.std()].sort_values("transaction_amount", ascending=False)
