"""Scores the scope filter, state, domain and deduplication. Run: python -m evaluation.evaluate"""
import json

from pipeline.classify import DOMAINS
from pipeline.config import DATA, ROOT
from pipeline.filter import classify
from pipeline.parse import read_csv

OUT = ROOT / "evaluation" / "results.json"


def evaluate():
    test = read_csv(ROOT / "evaluation" / "labelled_test_set.csv")
    article_event = {a["article_id"]: a["event_id"] for a in read_csv(DATA / "articles.csv")}
    domain = {e["event_id"]: e["primary_domain"] for e in read_csv(DATA / "events.csv")}
    tp = fp = fn = tn = state_ok = dom_n = dom_ok = 0
    misses = []
    for t in test:
        predicted, reason = classify(t["headline"], t["date"])
        actual = t["in_scope"] == "yes"
        tp, fp = tp + (actual and bool(predicted)), fp + (not actual and bool(predicted))
        fn, tn = fn + (actual and not predicted), tn + (not actual and not predicted)
        if actual != bool(predicted):
            misses.append({"headline": t["headline"], "expected": t["state"] or "out", "got": predicted or f"out ({reason})"})
        if actual and predicted:
            state_ok += predicted == t["state"]
            event = article_event.get(t["article_id"])
            if event:
                dom_n += 1
                dom_ok += domain[event] == DOMAINS[t["primary_domain_code"]]
    return {"headlines": len(test), "true_positive": tp, "false_positive": fp, "false_negative": fn, "true_negative": tn,
            "precision": round(tp / (tp + fp), 2), "recall": round(tp / (tp + fn), 2), "state_correct": f"{state_ok}/{tp}",
            "domain_agrees_with_record": f"{dom_ok}/{dom_n}",
            "dedupe": json.loads((DATA / "processed" / "run_stats.json").read_text())["dedupe"], "misses": misses}


if __name__ == "__main__":
    result = evaluate()
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps(result, indent=1, ensure_ascii=False))
