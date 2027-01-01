# India AI Policy Observatory

A tracker of what India's state governments and the Union government did on AI in 2026. It records how far each
step got and what evidence supports it. A Python pipeline builds the dataset, and a Streamlit dashboard reads it.


## Run the dashboard

Needs Python 3.11 or later. The data is included, so no API key or network access is needed.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Download the data

Open "Data and method" on the site. Filter by state, theme and month, or open "More filters", then download exactly those
rows as CSV. A second button downloads the full dataset. Rows can be developments, news articles or organisations.
The same files are in `data/`.

## Rebuild the data

`python -m pipeline.export` rebuilds the CSVs from the saved inputs, offline, in a few seconds. To collect again:

| Step | Command | Output |
|---|---|---|
| Search news | `python -m pipeline.discovery` | `data/raw/` (not in git) |
| Parse | `python -m pipeline.parse` | `data/processed/discovered.csv` |
| Resolve links, read official releases | `python -m pipeline.verify` | `data/processed/official_text.csv` |
| Read news articles where allowed | `python -m pipeline.read_articles` | `data/processed/article_text.csv` |
| Check sources | `python -m pipeline.source_registry` | `data/source_registry.csv` |
| Build and validate | `python -m pipeline.export` | `data/*.csv` |
| Evaluate | `python -m evaluation.evaluate` | `evaluation/results.json` |

A fresh collection will return different articles. Any row in `data/annotations.csv` that no longer matches an article
stops the export with a message.

**API keys are optional.** The default source, Google News RSS, needs none. NewsAPI and GNews adapters exist but have
**never been run**, because there was no key. To try one, set the key from `.env.example` in your shell, then run
`python -m pipeline.discovery --provider newsapi`.

## Review records

```bash
streamlit run review.py
```

It shows one record at a time, highest significance first, with its sources. Confirm, edit or reject it, then press
"Rebuild the dataset". Run this on your own machine only, because it edits `data/annotations.csv`.

`data/processed/pending.csv` lists 450 groups of reports that passed the filter but are not records yet.

## How it fits together

```
config/       scope, queries, sources, known organisations
pipeline/     discovery -> parse -> filter -> extract_events -> verify -> classify, score, evidence -> export
data/         annotations.csv and organisations.csv (edited by hand) and the four exported CSVs
dashboard/    pages/, the views they switch between, and shared charts and filters
review.py     local tool for checking records
evaluation/   labelled headlines, scoring script, report
tests/        pipeline rules, exported files, every dashboard page
```

