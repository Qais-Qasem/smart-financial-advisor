"""Clean the CSV, store it in SQLite and build the FAISS index."""
import argparse

import pandas as pd

from advisor import config
from advisor.data import clean, save
from advisor.search import build_index, load_model

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default=str(config.RAW_CSV))
    args = parser.parse_args()
    raw = pd.read_csv(args.csv)
    df = clean(raw)
    save(df)
    build_index(df, load_model())
    print(f"{len(raw)} rows read, {len(df)} kept and indexed")
