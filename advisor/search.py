"""Semantic search, limited first by the mall, branch, type and status named in the query."""
import re

import faiss
import numpy as np
import pandas as pd

from advisor import config
from advisor.data import describe, load

FILTER_COLUMNS = ["branch_name", "mall_name", "transaction_type", "transaction_status"]


def load_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(config.EMBEDDING_MODEL, device="cpu")


def build_index(df: pd.DataFrame, model) -> None:
    vectors = model.encode([describe(r) for r in df.itertuples()], normalize_embeddings=True, batch_size=64)
    index = faiss.IndexFlatIP(vectors.shape[1])  # cosine similarity
    index.add(np.asarray(vectors, dtype="float32"))
    faiss.write_index(index, str(config.INDEX_PATH))


def query_filters(query: str, df: pd.DataFrame) -> dict[str, str]:
    """Values from the data that the query names as whole words ("refunds" matches Refund)."""
    found = {}
    for column in FILTER_COLUMNS:
        for value in sorted(df[column].unique(), key=len, reverse=True):
            if re.search(rf"(?<!\w){re.escape(value)}s?(?!\w)", query, re.I):
                found[column] = value
                break
    return found


class Searcher:
    def __init__(self, model=None):
        self.df = load()
        if not config.INDEX_PATH.exists():
            raise SystemExit("No index. Run: python ingest.py")
        self.index = faiss.read_index(str(config.INDEX_PATH))
        if self.index.ntotal != len(self.df):
            raise SystemExit("Index and database do not match. Run: python ingest.py")
        self.model = model or load_model()

    def search(self, query: str, k: int = 5, use_filters: bool = True) -> tuple[pd.DataFrame, dict]:
        filters = query_filters(query, self.df) if use_filters else {}
        allowed = np.ones(len(self.df), dtype=bool)
        for column, value in filters.items():
            allowed &= (self.df[column] == value).to_numpy()

        vector = self.model.encode([query], normalize_embeddings=True)
        scores, ids = self.index.search(np.asarray(vector, dtype="float32"), self.index.ntotal)
        keep = [(i, s) for i, s in zip(ids[0], scores[0]) if allowed[i]][:k]
        result = self.df.iloc[[i for i, _ in keep]].copy()
        result["score"] = [round(float(s), 3) for _, s in keep]
        return result, filters
