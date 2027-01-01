"""Stage 2: flatten raw responses into one row per unique article."""
import csv
import hashlib
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .config import DATA, RAW
from .normalise import parse_date

FIELDS = ["article_id", "title", "publisher", "publisher_url", "url", "date", "date_precision",
          "retrieval_date", "retrieval_method", "official_query"]


def canonical_url(url):
    """Drop fragments, tracking parameters and AMP suffixes so one page has one address."""
    p = urlsplit(url)
    keep = [(k, v) for k, v in parse_qsl(p.query) if not re.match(r"utm_|fbclid|gclid|ref$|oc$|amp", k)]
    path = re.sub(r"/amp/?$", "", p.path).replace("/amp/story/", "/") or "/"
    return urlunsplit(("https", p.netloc.lower().removeprefix("m."), path, urlencode(keep), ""))


def content_hash(text):
    return hashlib.sha256(" ".join(re.findall(r"\w+", text.lower())).encode()).hexdigest()[:16]


def parse_raw():
    rows = {}
    for path in sorted(RAW.glob("*.json")):
        batch = json.loads(path.read_text())
        official = "__official__" in path.name
        for r in batch["rows"]:
            if not r["title"] or not r["url"]:
                continue
            key = "A" + hashlib.sha256(canonical_url(r["url"]).encode()).hexdigest()[:12]
            iso, precision = parse_date(r["published"])
            row = rows.setdefault(key, {
                "article_id": key, "title": r["title"], "publisher": r["publisher"], "publisher_url": r["publisher_url"],
                "url": r["url"], "date": iso, "date_precision": precision, "retrieval_date": batch["retrieved"][:10],
                "retrieval_method": batch["provider"], "official_query": ""})
            if official:
                row["official_query"] = "yes"
    return sorted(rows.values(), key=lambda r: (r["date"], r["article_id"]))


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    found = parse_raw()
    write_csv(DATA / "processed" / "discovered.csv", found, FIELDS)
    print(len(found), "unique articles")
