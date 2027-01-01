# Evaluation

Run `python -m evaluation.evaluate` to repeat this. Results are in `results.json`.

**Main caveat:** the 40 test headlines were labelled by the same AI assistant that wrote the rules, before it saw the filter's answers
for them. Nobody else has labelled them. Treat these figures as a consistency check.

## Scope filter

40 headlines, drawn at random with a fixed seed: 20 the filter had accepted and 20 it had rejected. Headlines with no AI term
were not sampled. Because the halves are equal, these rates do not describe the whole collection.

| | Labelled in scope | Labelled out |
|---|---|---|
| Filter accepted | 20 | 0 |
| Filter rejected | 6 | 14 |

- Precision 1.00, recall 0.77.
- State was right for 20/20. The domain matched the finished record for 13/14.

**What it misses.** All 6 misses were real government action that the headline did not spell out. Examples:
"Telangana Deploys AI in Emergency Response System" names no government body, and "Puri Bets On AI Cameras" does not say Odisha.
The rules were not changed after seeing these, so the test stays fair.
One bug found separately was fixed: "IndiaAI" was not recognised as an AI term, which had hidden 32 articles.

## Grouping duplicates

Automatic groups compared with the annotated events, counting pairs of articles: precision 0.959, recall 0.57.
It rarely joins two different events but often splits one. That is why the annotation row makes the final decision.
The similarity threshold was tuned on an earlier version of these same labels, so this is not an independent test.

## Not evaluated

Stage, SAFL lens, significance and stakeholder roles have no independent labels yet. A useful next step is for two people to label
50 records separately and compare.
