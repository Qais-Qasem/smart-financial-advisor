"""Cleaning and storage (SQLite for the rows, FAISS for the text vectors)."""
import sqlite3
from contextlib import closing

import pandas as pd

from advisor import config


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows without an id, a positive amount or a readable DD/MM/YYYY date."""
    df = df.dropna(subset=["transaction_id"]).copy()
    df["transaction_amount"] = pd.to_numeric(df["transaction_amount"], errors="coerce")
    df["tax_amount"] = pd.to_numeric(df["tax_amount"], errors="coerce").fillna(0)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], format="%d/%m/%Y %H:%M", errors="coerce")
    df = df[(df["transaction_amount"] > 0) & df["transaction_date"].notna()]
    return df.drop_duplicates(subset="transaction_id").reset_index(drop=True)


def describe(row) -> str:
    """The sentence that gets embedded for one transaction."""
    return (f"Transaction type: {row.transaction_type}. Mall: {row.mall_name}. Branch: {row.branch_name}. "
            f"Date: {row.transaction_date:%Y-%m-%d %H:%M}. Status: {row.transaction_status}. "
            f"Amount: {row.transaction_amount:.2f}. Tax: {row.tax_amount:.2f}. ID: {row.transaction_id}")


def save(df: pd.DataFrame) -> None:
    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        df.to_sql("transactions", conn, if_exists="replace", index=False)


def load() -> pd.DataFrame:
    """All transactions, in the same order as the vectors in the index."""
    if not config.DB_PATH.exists():
        raise SystemExit("No database. Run: python generate_data.py && python ingest.py")
    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        return pd.read_sql_query("SELECT * FROM transactions ORDER BY rowid", conn,
                                 parse_dates=["transaction_date"])
