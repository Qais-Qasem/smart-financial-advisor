"""Make synthetic mall transactions with the same columns as the hackathon file.

The hackathon dataset belongs to the organisers, so it is not in this repo.
Everything written here is random.
"""
import argparse
import csv
import random
from datetime import datetime, timedelta

from advisor.config import RAW_CSV

BRANCHES = {
    "Z Mall": ["Z Mall Al Bayader", "Z Mall Gardens"],
    "C Mall": ["C Mall Amman"],
    "Y Mall": ["Y Mall Dabouq", "Y Mall Khalda"],
}
COLUMNS = ["transaction_id", "mall_name", "branch_name", "transaction_date", "tax_amount",
           "transaction_amount", "transaction_type", "transaction_status"]


def generate(rows: int = 2000, seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    start = datetime(2025, 1, 1, 9, 0)
    out = []
    for i in range(rows):
        mall = rng.choice(list(BRANCHES))
        when = start + timedelta(days=rng.randrange(110), minutes=rng.randrange(13 * 60))
        amount = round(rng.lognormvariate(1.8, 0.7), 3)
        if rng.random() < 0.01:  # a few unusually large ones to find
            amount = round(amount * 20, 3)
        out.append({
            "transaction_id": f"DEMO-{when:%y%m}-{i:05d}",
            "mall_name": mall,
            "branch_name": rng.choice(BRANCHES[mall]),
            "transaction_date": when.strftime("%d/%m/%Y %H:%M"),
            "tax_amount": round(amount * 0.08, 3),
            "transaction_amount": amount,
            "transaction_type": "Refund" if rng.random() < 0.08 else "Sale",
            "transaction_status": "Failed" if rng.random() < 0.12 else "Completed",
        })
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=2000)
    args = parser.parse_args()
    RAW_CSV.parent.mkdir(exist_ok=True)
    with open(RAW_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(generate(args.rows))
    print(f"wrote {args.rows} rows to {RAW_CSV.name}")
