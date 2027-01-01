# Data dictionary

Empty cells mean unknown or not applicable. Lists are separated by `; `. Dates are YYYY-MM-DD.

`events.csv` joins to `articles.csv` and `stakeholders.csv` on `event_id`.

## events.csv

346 rows.

| Column | Meaning | Filled |
|---|---|---|
| `event_id` | Country or state code, first report date, sequence. Empty in articles.csv if the article is not part of a record | 100% |
| `event_title` | Most representative headline | 100% |
| `event_summary` | One-line summary, written by an AI assistant | 100% |
| `what_happened` | Summary plus the first report found | 100% |
| `why_it_happened` | Always empty. No source read gives a quotable reason | 0% |
| `who_is_involved` | Organisations named | 100% |
| `stakeholder_roles` | Organisation and role | 100% |
| `where_it_happened` | State or India | 100% |
| `event_date` | Date on the official source. Empty if none | 6% |
| `first_reported_date` | Earliest linked report | 100% |
| `latest_update_date` | Latest linked report | 100% |
| `geographic_scope` | State or National | 100% |
| `state` | State, or Union | 100% |
| `district` | Always empty in this version | 0% |
| `primary_domain` | One of eight research domains | 100% |
| `secondary_domains` | Up to three more, by rule | 20% |
| `safl_lens` | Assessment, Development, Control, or empty | 12% |
| `activity_types` | Up to three, by rule, or "Not classified" | 100% |
| `sector` | One sector, or Other | 100% |
| `implementation_stage` | Proposed to Completed, or Discontinued | 100% |
| `government_involvement` | Kind of government role | 100% |
| `funding_amount` | Amount stated, in full units of the currency | 14% |
| `funding_currency` | INR or USD | 14% |
| `funding_status` | What kind of money it is, such as proposed investment | 14% |
| `significance_score` | 0 to 100 | 100% |
| `significance_category` | High, Medium or Low | 100% |
| `significance_rationale` | Why it got that score | 100% |
| `score_scale` | 0 to 5 | 100% |
| `score_commitment` | 0 to 5 | 100% |
| `score_capacity` | 0 to 5 | 100% |
| `score_strategic` | 0 to 5 | 100% |
| `score_progress` | 0 to 5 | 100% |
| `scope_relevance` | Direct (governance, safety, impacts, state capacity) or Contextual | 100% |
| `evidence_confidence` | Best tier among its sources | 100% |
| `verification_status` | See methodology.md | 100% |
| `primary_source_url` | Official source, if any | 7% |
| `supporting_source_urls` | All other sources | 97% |
| `supporting_evidence_excerpt` | Quote from official text, else from a news article, else a headline | 100% |
| `article_count` | Linked articles | 100% |
| `initiative` | Longer-running thread it belongs to | 13% |
| `human_review_required` | True until a person checks it | 100% |
| `last_updated` | Collection date | 100% |

## articles.csv

1662 rows.

| Column | Meaning | Filled |
|---|---|---|
| `article_id` | Stable ID built from the article | 100% |
| `event_id` | Country or state code, first report date, sequence. Empty in articles.csv if the article is not part of a record | 56% |
| `headline` | Headline as published | 100% |
| `publisher` | Outlet or body | 100% |
| `source_url` | Link that opens the source | 100% |
| `canonical_url` | Same link without tracking parameters | 100% |
| `publication_date` | Date given by the feed | 100% |
| `event_date` | Date posted on the official page. Empty for news | 2% |
| `retrieval_date` | Date collected | 100% |
| `source_type` | News publication, press release, official portal or policy repository | 100% |
| `source_tier` | E1 to E4 for this article | 100% |
| `state_scope` | State, or Union | 100% |
| `raw_text_excerpt` | Verbatim sentence, only if the page was read | 6% |
| `content_hash` | Hash of the normalised headline | 100% |
| `language` | Language of the headline | 100% |
| `retrieval_method` | How it was found | 100% |
| `verification_status` | See methodology.md | 100% |

## stakeholders.csv

474 rows.

| Column | Meaning | Filled |
|---|---|---|
| `event_id` | Country or state code, first report date, sequence. Empty in articles.csv if the article is not part of a record | 100% |
| `stakeholder_id` | Name in lower case with hyphens | 100% |
| `stakeholder_name` | Organisation | 100% |
| `stakeholder_type` | Kind of organisation | 100% |
| `stakeholder_role` | Part it played, as far as the source shows | 100% |
| `state_or_national_scope` | Place of the event | 100% |
| `official_url` | Always empty. Not checked | 0% |

## source_registry.csv

One row per monitored source: who owns it, how it is collected, when it was last checked and last worked, its access status,
its `robots.txt` status, and notes.

## annotations.csv

The file people edit. Each row names one event by state, date range and a headline pattern, with its domain code, lens letters, stage,
summary and `review_status` (`ai_first_pass`, `human_verified` or `rejected`).

## organisations.csv

44 rows, edited by hand.

| Column | Meaning |
|---|---|
| `name`, `type`, `theme`, `base` | Who they are, what kind of body, what they work on, where they are based |
| `what_they_do` | One line from the source |
| `source_url` | Where the description came from |
| `basis` | "Official release read", "Website read", "From this dataset", or "Search listing" (page not opened) |
