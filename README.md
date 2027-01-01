# India AI Policy Observatory

What did Indian governments actually do on AI in 2026? This project collects news and official releases, turns them into
one dataset, and shows it on a map-based website.

For each development it records what happened, where, when, how far it got, and how good the evidence is.

![The overview page, with a map of India and highlights by state](screenshots/overview.png)

**In the dataset:** 346 developments. 294 are from 31 states and union territories, and 52 are national. They were all
first reported between January and December 2026.

## What you can do on the site

- **Overview:** pick a state on the map and see what it has done.
- **Developments:** search and filter every record, and open its sources.
- **Compare:** put two states side by side, follow one theme, or look at the year as a timeline.
- **Who's involved:** government bodies, regulators, non-profits, research centres and startups working on AI.
- **Data and method:** download the data by state, theme or month, or take all of it.

## What counts

A record needs a government taking a concrete step on AI: a policy, rule, budget, new body, agreement, programme or
working system. Cancelled deals count too.

These are left out: opinion pieces, rankings, conference coverage, election promises, and company news where
the government has no role.

Central schemes are listed under "Union", even if the launch was in a state. Otherwise states would get credit for things they
did not do.

## How it works

1. **Search.** 292 Google News searches found 11,809 different articles.
2. **Filter.** The headline has to mention AI, a government and an action. That left 1,661 articles.
3. **Group.** Ten outlets covering one announcement should be one record, not ten. 936 articles became 346 records. Another
   450 groups of articles passed the filter but have not been turned into records.
4. **Check the source.** Official releases were read where they could be found, and news articles where the site allowed it.
5. **Label.** Each record gets a theme, a stage (from proposed to operational) and a significance score.

The score only helps decide what to read first. It adds up scale, government commitment, lasting capacity, strategic
importance and progress, using fixed rules. It does not say whether a policy is good.

### How strong is the evidence?

| Status | What it means | Records |
|---|---|---|
| Verified | An official document or release was read and it backs the claim | 25 |
| Partially verified | At least two established news outlets reported it | 110 |
| Pending | One outlet, or only weaker sources | 211 |

"Verified" means the announcement is real. It does not mean the project was delivered.

## Limitations

Please read these before using the numbers.

- **No record has been checked by a person yet.** An AI assistant wrote the summaries and labels, so every record is
  marked `human_review_required`.
- **Most records rest on headlines.** Many news sites block automated reading, and those were skipped. For 257 of the 346
  records, only headlines were available, and headlines can exaggerate.
- **States were not searched equally.** Karnataka, Telangana, Tamil Nadu, Odisha, Gujarat and Uttar Pradesh had 24 searches
  each. The others had 4. A low count does not mean a state is doing little.
- **Only English news was searched,** so local-language coverage is missing.
- **There are few state government documents.** Several state websites could not be reached, so most of the official sources
  are national.
- **The filter misses things.** In a small test it missed 6 of 26 relevant headlines. The same AI assistant labelled that test,
  so it is a rough check, not proof.
- **The organisations list is a starting point.** 21 of its 44 entries come from search results where the page itself was not opened.

There is no sample or made-up data here. Where something is not known, the field is left empty.
The [full list of limitations](docs/limitations.md) has more.

## Run it yourself

You need Python 3.11 or later. The data is included, so there are no API keys to set up.

```bash
pip install -r requirements.txt
streamlit run app.py
```

To check or correct records, use the review tool. It shows each record next to its sources. Run it on your own computer, because it
edits the data files.

```bash
streamlit run review.py
```

To run the tests:

```bash
python -m unittest discover tests
```

## Collect the data again

This rebuilds the dataset from the saved articles in a few seconds, without internet:

```bash
python -m pipeline.export
```

To start from a new search, run these in order:

```bash
python -m pipeline.discovery        # search the news
python -m pipeline.parse            # clean up the results
python -m pipeline.verify           # find the original links, read official releases
python -m pipeline.read_articles    # read news articles where allowed
python -m pipeline.source_registry  # check which sources are reachable
python -m pipeline.export           # build the dataset
```

A new search will return different articles. If a record no longer matches any article, the last step stops and says which one.

NewsAPI and GNews can also be used with a key (see `.env.example`), but that code has never been run.

## What is in each folder

| Folder | Contents |
|---|---|
| `data/` | The dataset. Start with `events.csv`. `articles.csv` has the news reports behind it |
| `pipeline/` | Code that searches, filters, groups, checks and scores |
| `dashboard/` | Code for the website |
| `config/` | States, search terms, sources and scoring weights |
| `evaluation/` | The small accuracy test and its results |
| `docs/` | Longer notes |
| `tests/` | Automated tests |

## More detail

[Method](docs/methodology.md) · [What each column means](docs/data_dictionary.md) ·
[Why these states and sources](docs/collection_rationale.md) · [Limitations](docs/limitations.md) ·
[Accuracy test](evaluation/evaluation_report.md)

State outlines: [@svg-maps/india](https://www.npmjs.com/package/@svg-maps/india) (CC BY 4.0). Heading font: Libre Baskerville
(SIL Open Font License).
