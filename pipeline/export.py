"""Builds the validated datasets from saved inputs. No network needed.

    python -m pipeline.export
"""
import json
import re
from collections import Counter
from datetime import date

import yaml

from .classify import DOMAINS, LENS, activities, domain_tags, funding, involvement, scope_relevance, sector
from .config import CODES, DATA, ROOT, UNION
from .evidence import assess, is_official, source_tier
from .extract_events import (assign, auto_clusters, dedupe_quality, in_scope, lead_article, load_annotations,
                             stakeholders)
from .parse import canonical_url, content_hash, read_csv, write_csv
from .read_articles import OUT as READ
from .schema import Article, Event, Stakeholder, to_csv
from .score import score
from .verify import OFFICIAL, URLS

INITIATIVES = yaml.safe_load((ROOT / "config" / "initiatives.yaml").read_text())


def enrich(article, urls, official, quotes):
    """Adds publisher URL, tier, excerpt and verification status to one article."""
    url = urls.get(article["article_id"]) or article["url"]
    page = official.get(article["article_id"], {})
    read = page.get("status") == "read"
    tier = source_tier(article["publisher"], url)
    return {**article, "url": url, "source_tier": tier, "excerpt": page.get("excerpt") if read else quotes.get(article["article_id"]),
            "posted": page.get("posted") or None,
            "verification_status": "Verified" if read else "Source inaccessible" if tier == "E2" else "Pending verification"}


def source_type(a):
    if a["source_tier"] == "E1":
        return "Policy/notification repository"
    if is_official(a["url"]):
        return "Press release" if "pib.gov.in" in a["url"] else "Official government portal"
    return "News publication"


def article_row(a, event_id):
    return Article(article_id=a["article_id"], event_id=event_id, headline=a["title"], publisher=a["publisher"],
                   source_url=a["url"], canonical_url=canonical_url(a["url"]), publication_date=a["date"] or None,
                   event_date=a["posted"], retrieval_date=a["retrieval_date"], source_type=source_type(a),
                   source_tier=a["source_tier"], state_scope=a["state"], raw_text_excerpt=a["excerpt"],
                   content_hash=content_hash(a["title"]), language="en", retrieval_method=a["retrieval_method"],
                   verification_status=a["verification_status"])


def manual_documents():
    """Official documents read by eye because no script could extract their text."""
    return [{**d, "article_id": "M" + content_hash(d["title"] + d["date"])[:12], "posted": d["date"],
             "retrieval_date": d["date"] and date.today().isoformat(), "retrieval_method": "manual_read",
             "verification_status": "Verified", "official_query": ""}
            for d in read_csv(DATA / "manual_documents.csv")]


def build_event(row, members, event_id, updated):
    lead = lead_article([m for m in members if m["retrieval_method"] != "manual_read"])
    text, state = row["summary"], row["state"]
    evidence = [text] + [m["title"] for m in members]
    acts, lens = activities(text), [LENS[c] for c in "ADC" if c in row["lens"]]
    people = stakeholders(state, row["stage_name"], members, text)
    amount, currency, money = funding(text, row["stage_name"], row["domain"])
    tier, status = assess(members)
    read = sorted((m for m in members if m["verification_status"] == "Verified"), key=lambda m: m["source_tier"])
    official = read[0] if read else next((m for m in members if m["source_tier"] in ("E1", "E2")), None)
    links = list(dict.fromkeys(m["url"] for m in members if m is not official))
    days = sorted(m["date"] for m in members)
    quoted = next((m for m in sorted(members, key=lambda m: m["source_tier"]) if m["excerpt"]), None)
    e = {"event_id": event_id, "event_title": lead["title"], "event_summary": text,
         "what_happened": f"{text} First report found: {members[0]['publisher']}, {days[0]}.",
         "why_it_happened": None,  # no source read so far states a reason that can be quoted
         "who_is_involved": [p[0] for p in people], "stakeholder_roles": [f"{p[0]}: {p[2]}" for p in people],
         "where_it_happened": "India" if state == UNION else state, "event_date": official["posted"] if official else None,
         "first_reported_date": days[0], "latest_update_date": days[-1],
         "geographic_scope": "National" if state == UNION else "State", "state": state, "district": None,
         "primary_domain": DOMAINS[row["domain"]], "secondary_domains": domain_tags(row["domain"], text),
         "safl_lens": lens, "activity_types": acts, "sector": sector(text), "implementation_stage": row["stage_name"],
         "government_involvement": involvement(state, row["stage_name"], acts, {p[1] for p in people}, text),
         "funding_amount": amount or None, "funding_currency": currency or None, "funding_status": money or None,
         "scope_relevance": scope_relevance(row["domain"], lens, acts, text), "evidence_confidence": tier,
         "verification_status": status, "primary_source_url": official["url"] if official else None,
         "supporting_source_urls": links,
         "supporting_evidence_excerpt": f"{official['publisher']}: “{official['excerpt']}”" if read
         else f"{quoted['publisher']}: “{quoted['excerpt']}”" if quoted else f"Headline, {lead['publisher']}: “{lead['title']}”",
         "article_count": len(members),
         "initiative": next((n for n, i in INITIATIVES.items() if i["state"] == state and re.search(i["match"], text)), None),
         "human_review_required": row["review_status"] != "human_verified", "last_updated": updated}
    assert evidence
    return Event(**score(e)), [Stakeholder(
        event_id=event_id, stakeholder_id=re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-"), stakeholder_name=n,
        stakeholder_type=t, stakeholder_role=r, state_or_national_scope=state, official_url=None) for n, t, r in people]


def main():
    discovered = read_csv(DATA / "processed" / "discovered.csv")
    kept, rejected = in_scope(discovered)
    rows = load_annotations()
    label = assign(kept, rows)
    clusters = auto_clusters(kept)
    urls = {r["article_id"]: r["publisher_url"] for r in read_csv(URLS)}
    official = {r["article_id"]: r for r in read_csv(OFFICIAL)}
    news = read_csv(READ)
    quotes = {r["article_id"]: r["excerpt"] for r in news if r["status"] == "read"}
    manual = manual_documents()
    updated = max(a["retrieval_date"] for a in discovered)

    events, people, articles, used = [], [], [], Counter()
    for r in rows:
        if not r["members"]:
            raise SystemExit(f"annotation matches no article: {r['state']} {r['start']} {r['pattern']}")
        if r["review_status"] == "rejected":
            continue
        members = [enrich(m, urls, official, quotes) for m in sorted(r["members"], key=lambda m: m["date"])]
        members += [d for d in manual if d["state"] == r["state"] and d["pattern"] in r["summary"]]
        stem = f"{CODES[r['state']]}-{min(m['date'] for m in members).replace('-', '')}"
        used[stem] += 1
        event, linked = build_event(r, members, f"{stem}-{used[stem]}", updated)
        events.append(event)
        people += linked
        articles += [article_row(m, event.event_id) for m in members]
    loose = [enrich(a, urls, official, quotes) for v in kept.values() for a in v if a["article_id"] not in label]
    articles += [article_row(a, None) for a in loose]

    events.sort(key=lambda e: (e.first_reported_date, e.event_id), reverse=True)
    for name, items, model in (("events", events, Event), ("articles", articles, Article), ("stakeholders", people, Stakeholder)):
        write_csv(DATA / f"{name}.csv", [to_csv(i) for i in items], list(model.model_fields))
    write_csv(DATA / "processed" / "rejected.csv", [r for r in rejected if r["reason"] != "no_ai_term"],
              ["reason", "date", "title", "publisher"])
    pending = [{"state": c[0]["state"], "date": min(m["date"] for m in c), "title": c[0]["title"],
                "publisher": c[0]["publisher"], "reports": len(c)}
               for c in clusters if not any(m["article_id"] in label for m in c)]
    write_csv(DATA / "processed" / "pending.csv", pending, ["state", "date", "title", "publisher", "reports"])
    stats = {"built": date.today().isoformat(), "collected": updated, "discovered": len(discovered),
             "in_scope": sum(map(len, kept.values())), "events": len(events), "linked_articles": len(label) + len(manual),
             "pending_groups": len(pending), "rejected": dict(Counter(r["reason"] for r in rejected).most_common()),
             "dedupe": {**dedupe_quality(clusters, label), "auto_groups": len(clusters)},
             "official_read": sum(o["status"] == "read" for o in official.values()) + len(manual),
             "news_read": len(quotes), "events_with_text": sum(not e.supporting_evidence_excerpt.startswith("Headline, ") for e in events),
             "human_verified": sum(not e.human_review_required for e in events)}
    (DATA / "processed" / "run_stats.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
