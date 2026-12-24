"""Web page for the two features: ask for transactions, run the anomaly checks."""
from flask import Flask, render_template, request

from advisor.anomaly import failed_rate, unusual_amounts
from advisor.search import Searcher

COLUMNS = ["transaction_id", "branch_name", "transaction_date", "transaction_amount",
           "transaction_type", "transaction_status"]


def create_app(searcher: Searcher) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 10_000

    def rows(df):
        return df[COLUMNS].astype(str).to_dict(orient="records")

    @app.get("/")
    def index():
        query = request.args.get("q", "").strip()[:300]
        context = {"query": query}
        if query:
            found, filters = searcher.search(query)
            context.update(results=rows(found), filters=filters)
        if request.args.get("check"):
            df = searcher.df
            context.update(
                failures=[failed_rate(df, mall) for mall in sorted(df["mall_name"].unique())],
                unusual=rows(unusual_amounts(df).head(10)),
                unusual_total=len(unusual_amounts(df)),
            )
        return render_template("index.html", columns=COLUMNS, **context)

    return app


if __name__ == "__main__":
    # Local only, debug off.
    create_app(Searcher()).run(host="127.0.0.1", port=5000)
