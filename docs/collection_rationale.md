# Why these states and sources

## States

The tracker has two levels of depth, because covering every state equally in the time available would have meant covering
all of them thinly.

- **In depth (24 searches each):** Karnataka and Telangana as established technology hubs, Tamil Nadu for its earlier AI ethics
  policy, Odisha and Gujarat as states with their own AI programmes, and Uttar Pradesh as the largest state by population.
  They were chosen for contrast, not performance.
- **Lighter (4 searches each):** every other state, plus Delhi, Jammu and Kashmir, Ladakh, Puducherry and Chandigarh.

The dashboard shades every state but says which were searched in depth.

## Organisations

`data/organisations.csv` lists government bodies, regulators, independent groups, research centres and startups that work on AI
governance, safety or policy. An organisation is included when a source describes such work. It is not ranked or complete.

## Sources

| Source | Role | What happened |
|---|---|---|
| Google News RSS | Main discovery | All 292 searches worked |
| Press Information Bureau | Official evidence for national action | Releases read in full |
| IndiaAI | Official evidence | Two articles read |
| Gujarat Department of Science and Technology | Primary document | Data centre policy read as images |
| National e-Governance Division | Direct listing scrape | Page works. Its AI items were not used as records |
| GDELT | Second discovery source | Answered 2 queries, both for Telangana, then refused. Left out so one state did not get extra evidence |
| Odisha and Tamil Nadu portals | Policy documents | Connection dropped from the build machine |
| Digital India | Policy documents | Refused access |
| NewsAPI, GNews | Optional | Never run, because there was no key |

The scraper reads `robots.txt`, pauses between requests, caches pages and does not work around access controls.
`data/source_registry.csv` has the result of the last check for every source.

One choice to know about: Google News links are turned into publisher links through an undocumented Google endpoint. It could
stop working. If it does, records keep the Google News link, which still opens the article.
