# India AI Policy Observatory

A tracker of what India's state governments and the Union government did on AI in 2026. It records how far each
step got and what evidence supports it. A Python pipeline builds the dataset, and a Streamlit dashboard reads it.

![Overview page](screenshots/overview.png)

**Coverage:** 346 developments in 31 states and territories, plus national action, which is kept separate. Tamil Nadu,
Telangana, Odisha, Gujarat, Uttar Pradesh and Karnataka were searched in depth. The rest had four broad searches each,
so their counts are lower bounds. This is not a ranking.

## Read this first

- **0 of 346 records have been checked by a person.** An AI assistant wrote the summaries and the labels for domain,
  SAFL lens and stage. Every unchecked record has `human_review_required = True`.
- **Most news articles could not be read.** Publishers block automated reading or were out of reach, so 71 articles and
  42 official documents were read. 257 records still rest on headlines.
- **25 records are verified** against official text. 110 rest on two or more established outlets, and 211 are pending.
- **The organisations directory is a starting list.** 21 of its 44 entries come from web search results whose pages were not
  opened. Each entry says how it was checked.
- No synthetic or sample data is used anywhere.

[docs/limitations.md](docs/limitations.md) has the full list of gaps.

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

To add or deepen a state, edit its block in `config/settings.yaml` (remove `light: true` for the full set of searches) and
collect again. The map, menus and downloads pick it up.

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

State outlines come from [@svg-maps/india](https://www.npmjs.com/package/@svg-maps/india) (CC BY 4.0). Headings use
Libre Baskerville (SIL Open Font License, in `static/`).
