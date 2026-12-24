"""Uses a tiny fake embedding model, so nothing is downloaded."""
import numpy as np
import pandas as pd
import pytest

from advisor import config
from advisor.anomaly import failed_rate, unusual_amounts
from advisor.data import clean, save
from advisor.search import Searcher, build_index, query_filters
from app import create_app
from generate_data import generate


class FakeModel:
    def encode(self, texts, **_):
        vectors = np.array([[len(t), t.count("a") + 1, 1.0] for t in texts], dtype="float32")
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


@pytest.fixture
def searcher(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr(config, "INDEX_PATH", tmp_path / "t.faiss")
    df = clean(pd.DataFrame(generate(400)))
    save(df)
    build_index(df, FakeModel())
    return Searcher(FakeModel())


def test_clean_drops_bad_rows():
    raw = pd.DataFrame(generate(3))
    raw.loc[0, "transaction_amount"] = -1
    raw.loc[1, "transaction_date"] = "not a date"
    assert len(clean(raw)) == 1


def test_filters(searcher):
    query = "failed refunds at z mall gardens"
    assert query_filters(query, searcher.df) == {
        "branch_name": "Z Mall Gardens", "mall_name": "Z Mall",
        "transaction_type": "Refund", "transaction_status": "Failed"}
    found, _ = searcher.search("failed sales at C Mall")
    assert set(found["mall_name"]) == {"C Mall"} and set(found["transaction_status"]) == {"Failed"}


def test_anomaly_rules_work_on_old_data(searcher):
    assert failed_rate(searcher.df, "Z Mall")["transactions"] > 0
    big = unusual_amounts(searcher.df)
    assert len(big) and big["transaction_amount"].min() > searcher.df["transaction_amount"].mean()


def test_web_page_escapes_input(searcher):
    client = create_app(searcher).test_client()
    page = client.get("/", query_string={"q": "<script>alert(1)</script>"}).text
    assert "<script>" not in page
    assert "Failed transactions" in client.get("/?check=1").text
