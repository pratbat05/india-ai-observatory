# India AI Policy Observatory

A tracker of what six Indian state governments and the Union government did on AI in 2026. It records how far each
step got and what evidence supports it. A Python pipeline builds the dataset, and a Streamlit dashboard reads it.

![Overview page](screenshots/overview.png)

**States:** Tamil Nadu, Telangana, Odisha, Gujarat, Uttar Pradesh and Karnataka. National action is kept separate.
This is a chosen sample, not a ranking.

## Read this first

- **0 of 235 records have been checked by a person.** An AI assistant wrote the summaries and the labels for domain,
  SAFL lens and stage. Every unchecked record has `human_review_required = True`.
- **Most news articles could not be read.** Publishers block automated reading or were out of reach, so 48 articles and
  37 official documents were read. 171 records still rest on headlines.
- **22 records are verified** against official text. 79 rest on two or more established outlets, and 134 are pending.
- No synthetic or sample data is used anywhere.

[docs/limitations.md](docs/limitations.md) has the full list of gaps.

## Run the dashboard

Needs Python 3.11 or later. The data is included, so no API key or network access is needed.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Download the data

The Download page exports developments, news articles or organisations as CSV: everything, one place, or any
combination of filters. The same files are in `data/`.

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

`data/processed/pending.csv` lists 233 groups of reports that passed the filter but are not records yet.

## How it fits together

```
config/       scope, queries, sources, known organisations
pipeline/     discovery -> parse -> filter -> extract_events -> verify -> classify, score, evidence -> export
data/         annotations.csv (edited by hand) and the four exported CSVs
dashboard/    one file per page, plus shared charts and filters
review.py     local tool for checking records
evaluation/   labelled headlines, scoring script, report
tests/        pipeline rules, exported files, every dashboard page
```

To add a state, add it to `config/settings.yaml` and collect again. Its map label goes in `dashboard/components/charts.py`,
and its name in `dashboard/components/data.py`.

## Tests

```bash
python -m unittest discover tests
```

## Put it online

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with the GitHub account that owns this repository.
2. Choose the repository and branch, and set the main file to `app.py`.
3. Deploy. No secrets are needed.

## More

[Methodology](docs/methodology.md) · [Data dictionary](docs/data_dictionary.md) · [Why these sources and states](docs/collection_rationale.md) ·
[Limitations](docs/limitations.md) · [Evaluation](evaluation/evaluation_report.md)

State outlines come from [@svg-maps/india](https://www.npmjs.com/package/@svg-maps/india) (CC BY 4.0).
