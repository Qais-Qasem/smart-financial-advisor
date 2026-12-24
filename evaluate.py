"""Precision@5: how many of the five results fit what the question asked for."""
from advisor.search import Searcher

QUESTIONS = [
    ("failed sales at Z Mall Al Bayader", {"branch_name": "Z Mall Al Bayader", "transaction_status": "Failed", "transaction_type": "Sale"}),
    ("show me refunds at C Mall Amman", {"branch_name": "C Mall Amman", "transaction_type": "Refund"}),
    ("completed transactions in Y Mall Dabouq", {"branch_name": "Y Mall Dabouq", "transaction_status": "Completed"}),
    ("failed refunds", {"transaction_status": "Failed", "transaction_type": "Refund"}),
    ("sales that did not go through at Z Mall", {"mall_name": "Z Mall", "transaction_status": "Failed", "transaction_type": "Sale"}),
    ("money given back to customers at Y Mall", {"mall_name": "Y Mall", "transaction_type": "Refund"}),
    ("declined payments at Z Mall Gardens", {"branch_name": "Z Mall Gardens", "transaction_status": "Failed"}),
    ("returns in the Khalda branch", {"branch_name": "Y Mall Khalda", "transaction_type": "Refund"}),
]


def precision(found, wanted) -> float:
    good = found
    for column, value in wanted.items():
        good = good[good[column] == value]
    return len(good) / 5


if __name__ == "__main__":
    searcher = Searcher()
    print("| question | search only | with filters |\n|---|---|---|")
    totals = [0.0, 0.0]
    for question, wanted in QUESTIONS:
        scores = [precision(searcher.search(question, use_filters=f)[0], wanted) for f in (False, True)]
        totals = [t + s for t, s in zip(totals, scores)]
        print(f"| {question} | {scores[0]:.1f} | {scores[1]:.1f} |")
    print(f"| mean | {totals[0] / len(QUESTIONS):.2f} | {totals[1] / len(QUESTIONS):.2f} |")
