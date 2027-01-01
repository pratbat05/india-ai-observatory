"""Joins in-scope articles to annotated events.

data/annotations.csv is the human-editable layer. One row names one event: a state, a date
range and a headline pattern, with its domain, SAFL lens, stage and summary. Automatic
clusters that no row claims go to data/processed/pending.csv, never into the dataset.
"""
import re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import yaml

from .classify import DOMAINS, LENS, stage
from .config import DATA, ROOT, SETTINGS, UNION
from .dedupe import _vectors, cluster, cosine
from .filter import classify
from .parse import read_csv

FOREIGN = re.compile("|".join(map(re.escape, SETTINGS["foreign_publishers"])), re.I)
REVIEW = ["ai_first_pass", "human_verified", "rejected"]
ENTITIES = yaml.safe_load((ROOT / "config" / "entities.yaml").read_text())


def in_scope(articles):
    kept, rejected = defaultdict(list), []
    for a in articles:
        state, reason = classify(a["title"], a["date"])
        if state == "Punjab" and (FOREIGN.search(a["publisher"]) or ".pk" in a["publisher_url"] or "Pakistan" in a["title"]):
            state, reason = "", "punjab_in_pakistan"
        if state:
            kept[state].append({**a, "state": state})
        else:
            rejected.append({**a, "reason": reason})
    return kept, rejected


def auto_clusters(kept):
    with ProcessPoolExecutor() as pool:
        return [c for cs in pool.map(cluster, kept.values()) for c in cs]


def load_annotations():
    rows = read_csv(DATA / "annotations.csv")
    for n, r in enumerate(rows, 2):
        where = f"annotations.csv line {n}"
        if r["domain"] not in DOMAINS or set(r["lens"]) - set(LENS) or r["review_status"] not in REVIEW:
            raise SystemExit(f"{where}: unknown domain, lens or review status")
        r["stage_name"] = stage(r["stage"])
        r["re"] = re.compile(r["pattern"], re.I)
        r["members"] = []
    return rows


def assign(kept, rows):
    """First matching row wins, so an article belongs to one event at most."""
    label = {}
    for state, articles in kept.items():
        for a in articles:
            for n, r in enumerate(rows):
                if r["state"] == state and r["start"] <= a["date"] <= r["end"] and r["re"].search(a["title"]):
                    r["members"].append(a)
                    label[a["article_id"]] = n
                    break
    return label


def lead_article(members):
    """The headline most like the others; the earliest wins a tie."""
    vecs = _vectors([m["title"] for m in members])
    return members[max(range(len(members)), key=lambda i: (round(sum(cosine(vecs[i], v) for v in vecs), 6), -i))]


def stakeholders(state, stage_name, members, summary):
    """Organisations named in the sources. The jurisdiction's own government is always listed."""
    text = " \n ".join([m["title"] for m in members] + [summary])
    out = []
    if state != UNION:
        out.append((f"Government of {state}", "State government", "Lead government"))
    found = [(n, e) for n, e in ENTITIES.items() if re.search(e.get("match") or re.escape(n), text)]
    if state == UNION and not any(e["type"] in ("Union government", "Regulatory body") for _, e in found):
        out.append(("Government of India", "Union government", "Lead government"))
    partner = stage_name == "MoU signed" or re.search(r"partner|MoU|pact|tie[sd]? up|team", text, re.I)
    for name, e in found:
        if e.get("role"):
            role = e["role"]
        elif e["type"] == "Union government":
            role = "Lead government" if state == UNION else "Supporting government"
        else:
            role = "Partner" if partner else "Named participant"
        out.append((name, e["type"], role))
    return out


def dedupe_quality(clusters, label):
    """Pairwise precision and recall of automatic clusters against annotated events."""
    auto = {m["article_id"]: n for n, c in enumerate(clusters) for m in c}
    pairs = lambda sizes: sum(n * (n - 1) // 2 for n in sizes.values())
    ids = [i for i in auto if i in label]
    tp = pairs(Counter((auto[i], label[i]) for i in ids))
    return {"precision": round(tp / max(pairs(Counter(auto[i] for i in ids)), 1), 3),
            "recall": round(tp / max(pairs(Counter(label[i] for i in ids)), 1), 3)}
