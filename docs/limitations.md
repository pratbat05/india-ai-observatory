# Limitations

**The labels**
- 0 of 346 records have been checked by a person.
- One AI assistant wrote the summaries and labels. The evaluation labels came from the same assistant, so they test
  consistency, not truth.
- 257 of 346 summaries rest on headlines, which can exaggerate. For example, headlines gave Gujarat's target as 7.5 GW of green AI
  capacity. The policy itself says 7.5 GW of data centre capacity.

**What is missing**
- Depth is uneven. Six states had 24 searches each and the other 27 places had 4, so comparing the two groups is not fair.
  Only 19 places have four or more records. Chandigarh and Ladakh have none, and the island territories and Dadra and Nagar
  Haveli and Daman and Diu were not searched.
- Only English-language news was searched.
- State documents are nearly absent. Most verified records are national.
- The filter needs a place and a government in the headline. In the test set it missed 6 of 26 in-scope headlines.
- 450 groups of reports have not been turned into records. Some probably should be.
- `why_it_happened` and `district` are empty for every record. Nothing was guessed to fill them.
- `official_url` is empty for stakeholders, because the addresses were not checked.
- News sites that refused automated reading, or disallow it in `robots.txt`, were skipped and not worked around.
  `data/processed/article_text.csv` gives the reason for each article.
- `data/organisations.csv` is a starting list. Entries marked "Search listing" were not opened and need checking.

**What could mislead**
- Punjab is also a province of Pakistan. Stories from Pakistani outlets are removed by publisher name, and one could slip through.
- Counts follow English-language press coverage. Karnataka having more records does not mean it did more.
- "First reported" is a news date. The true date of the event is filled only where an official source gave one.
- Organisations are found by name from a fixed list, so unlisted ones are missing. "Named participant" claims nothing more
  than that a source mentioned them.
- Rules assign secondary domains, sectors and activities from the summary text. Many sectors fall to "Other".
- Stage is the latest reported in that record. Later news about the same project may be a separate record.
