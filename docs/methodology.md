# Methodology

## What counts

A record needs **a named government taking a concrete step on AI in 2026**: a policy, rule, budget, body, partnership,
programme or deployment. A cancelled deal counts too.

Opinion, rankings, general conference coverage, election promises and company news with no government role are left out.
National schemes go under Union, even when they are launched in a state or by a Union minister visiting one.

## From article to record

1. **Discover.** 292 searches of Google News RSS. Six states are searched by theme and quarter, and 27 other places by two broad
   themes and half-year. Quarters get around the limit of about 100
   results per search. Four of the queries look only for Press Information Bureau (PIB) releases.
2. **Filter.** 11,809 unique articles became 1,661 in scope. The headline must contain an AI term, one of our
   governments and an action. Each rejected article keeps its reason in `data/processed/rejected.csv`.
3. **Group.** Articles on the same event are clustered by headline similarity within one state and ten days. Those groups
   are suggestions. A row in `data/annotations.csv` decides what is one event, so 936 reports became 346 records.
4. **Verify.** Publisher links are resolved, and official releases are read in full. News articles are
   read where the site allows it, and only the best matching sentence is kept.
5. **Classify and score.** The primary domain, SAFL lens, stage and summary come from the annotation row. Secondary
   domains, activity, sector, government role, money and significance come from fixed rules in `pipeline/`.
6. **Validate.** Every row must pass a typed schema before it is written.

## Evidence

| Tier | Meaning | Records |
|---|---|---|
| E1 | Official document, such as a government resolution | 1 |
| E2 | Official announcement, such as a PIB release | 26 |
| E3 | Established news outlet, from a list in `pipeline/evidence.py` | 254 |
| E4 | Anything else, including press-release wires and outlets not on the list | 65 |

- **Verified:** official text was read and contains a sentence matching the headline. Each verified summary was
  also compared with its quote by the AI assistant. This confirms the announcement, not the outcome.
- **Partially verified:** two or more different E3 outlets reported it.
- **Pending verification:** everything else.

Four PIB quotes were picked by hand, because the automatic choice was off the point. The code checks that each one
appears word for word in the release. One scanned policy document was read as images (`data/manual_documents.csv`).

## SAFL lens

- **Assessment:** testing, auditing or evaluating AI systems.
- **Development:** building AI to be safe or trustworthy.
- **Control:** rules, oversight and accountability for AI in use.

A record can have several. Most have none, because a training course or a data centre is not AI safety work.

## Significance

A reading-order aid. Each part is scored 0 to 5 by rule, then weighted: scale 25, government commitment 25, lasting capacity 20,
strategic importance 15, progress 15. High is 70 or more and medium is 50 or more. Each record stores all five scores and
a sentence explaining them. The weights and cut-offs are judgement calls, and both are in `config/settings.yaml`.

## Stages

"Operational" means a source says it was launched, opened or in use. It was not independently confirmed. An MoU is never
counted as spending: its value is labelled "Proposed investment, not public spending".
