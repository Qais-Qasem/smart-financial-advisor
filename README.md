# Smart Financial Advisor (hackathon demo)

A small app that finds mall transactions from a plain English question and runs two anomaly checks on them. I built it for the AI Innovators Hackathon 2025, with help from AI tools.

This is a demo. It does not give financial advice, and the data in this repo is synthetic.

![The web page after a search and an anomaly run](docs/app.png)

## بالعربي

مشروع صغير من هاكاثون AI Innovators لسنة 2025. تكتب سؤالاً بالإنجليزية فيعرض لك معاملات المولات الأقرب له، ويفحص نسبة العمليات الفاشلة والمبالغ غير المعتادة.
هو عرض تجريبي ببيانات مولّدة عشوائياً، ولا يقدم أي نصيحة مالية.

## The problem

The hackathon asked for an agent that answers questions about retail transactions from several malls in Jordan and raises alerts on anomalies.

## How it works

`ingest.py` cleans the CSV, stores it in SQLite and embeds one sentence per transaction with `all-MiniLM-L6-v2` into a FAISS index.

A question is embedded the same way. Mall, branch, type and status names found in the question limit the candidates, and FAISS ranks what is left.

The anomaly checks are two rules: the share of failed transactions per mall in the last 7 days of the data, and amounts more than 3 standard deviations from the mean.

There is no language model in it. It returns rows, not written answers, and it has no memory of earlier questions.

## Results

Precision@5 on 2000 synthetic rows, from `python evaluate.py`:

| question | search only | with filters |
|---|---|---|
| failed sales at Z Mall Al Bayader | 1.0 | 1.0 |
| show me refunds at C Mall Amman | 1.0 | 1.0 |
| completed transactions in Y Mall Dabouq | 1.0 | 1.0 |
| failed refunds | 1.0 | 1.0 |
| sales that did not go through at Z Mall | 0.0 | 0.0 |
| money given back to customers at Y Mall | 1.0 | 1.0 |
| declined payments at Z Mall Gardens | 0.4 | 0.4 |
| returns in the Khalda branch | 1.0 | 1.0 |
| mean | 0.80 | 0.80 |

The filters made no difference on these eight questions. They only guarantee that a name written in the question is respected. "Did not go through" fails completely: the model returns completed sales. Eight questions I wrote myself are a small test, not a benchmark.

## Run it

```bash
pip install -r requirements.txt
python generate_data.py
python ingest.py        # downloads the embedding model the first time
python app.py           # http://127.0.0.1:5000
python -m pytest        # uses a fake embedding model
```

## What I fixed after the hackathon

The web app imported a package and a template folder that did not exist, and the page never showed results. Scripts pointed to absolute paths on the machine they were written on. The failed-transaction check counted back from today, so it found nothing on a historical file. Debug mode is now off.

The hackathon dataset belongs to the organisers, so I replaced it with a generator that uses the same columns.

## What I would improve

Turn the question into a SQL query for counts and totals, which similarity search cannot answer. Add a language model that writes the answer and cites transaction ids. Build a labelled question set written by someone else.
