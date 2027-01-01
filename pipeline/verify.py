"""Stage: find publisher URLs, then read official releases in full.

    python -m pipeline.verify      # needs network; results are saved and reused

Google's redirect is resolved through an undocumented endpoint, which may break. Failures
are harmless: the article keeps its working Google News link and a lower evidence tier.
"""
import json
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import requests

from .config import DATA
from .evidence import excerpt, is_official
from .extract_events import assign, in_scope, lead_article, load_annotations
from .news_api import HEADERS
from .parse import read_csv, write_csv
from .scraper import read_page, read_pib

URLS, OFFICIAL = DATA / "processed" / "resolved_urls.csv", DATA / "processed" / "official_text.csv"
# Quotes picked by hand where the automatic sentence was off the point. They must match word for word.
CHOSEN = {r["prid"]: r["excerpt"] for r in read_csv(DATA / "manual_excerpts.csv")}
OFFICIAL_FIELDS = ["article_id", "url", "ministry", "posted", "excerpt", "chars", "status"]


def _first_url(body):
    """The reply is JSON inside JSON, so an address can hold escapes such as \\u003d for '='."""
    raw = re.search(r'https?://(?:[^"\\]|\\+u[0-9a-f]{4})+', body)[0]
    return re.sub(r"\\+u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), raw)


def resolve(article):
    if "news.google.com" not in article["url"]:
        return {"article_id": article["article_id"], "publisher_url": article["url"]}
    try:
        aid = article["url"].split("/articles/")[1].split("?")[0]
        page = requests.get(f"https://news.google.com/rss/articles/{aid}?hl=en-IN&gl=IN&ceid=IN:en",
                            headers=HEADERS, timeout=20).text
        sig, ts = (re.search(rf'data-n-a-{k}="([^"]+)"', page)[1] for k in ("sg", "ts"))
        ctx = ["X", "X", ["X", "X"], None, None, 1, 1, "IN:en", None, 1, None, None, None, None, None, 0, 1]
        inner = json.dumps(["garturlreq", [ctx, "X", "X", 1, [1, 1, 1], 1, 1, None, 0, 0, None, 0], aid, int(ts), sig])
        out = requests.post("https://news.google.com/_/DotsSplashUi/data/batchexecute", timeout=20,
                            headers={**HEADERS, "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"},
                            data=urllib.parse.urlencode({"f.req": json.dumps([[["Fbv4je", inner]]])})).text
        time.sleep(0.3)
        return {"article_id": article["article_id"], "publisher_url": _first_url(out)}
    except Exception as exc:
        print("unresolved", article["article_id"], type(exc).__name__)


def read_official(job):
    article, url = job
    base = {"article_id": article["article_id"], "url": url}
    prid = re.search(r"PRID=(\d+)", url, re.I)
    try:
        page = (read_pib(f"https://www.pib.gov.in/PressReleasePage.aspx?PRID={prid[1]}") if prid
                else {"text": read_page(url)})
        quote = CHOSEN.get(prid[1]) if prid else None
        if quote and quote not in page["text"]:
            return {**base, "status": "chosen excerpt is not in the text"}
        quote = quote or excerpt(page["text"], article["title"])
        return {**base, **page, "excerpt": quote, "chars": len(page["text"]), "status": "read" if quote else "no matching text"}
    except Exception as exc:
        return {**base, "status": f"failed: {type(exc).__name__}"}


def main():
    kept, _ = in_scope(read_csv(DATA / "processed" / "discovered.csv"))
    rows = load_annotations()
    assign(kept, rows)
    want = {}
    for r in rows:
        if r["members"]:
            lead = lead_article(r["members"])
            others = [m for m in r["members"] if m["official_query"]]
            extra = [m for m in r["members"] if m["publisher"] != lead["publisher"]][:3]
            for m in [lead, *others, *extra]:
                want[m["article_id"]] = m
    done = {r["article_id"]: r for r in read_csv(URLS)} if URLS.exists() else {}
    with ThreadPoolExecutor(6) as pool:
        for r in pool.map(resolve, [a for i, a in want.items() if i not in done]):
            if r:
                done[r["article_id"]] = r
    write_csv(URLS, done.values(), ["article_id", "publisher_url"])
    jobs = [(a, done[i]["publisher_url"]) for i, a in want.items() if i in done and is_official(done[i]["publisher_url"])]
    with ThreadPoolExecutor(4) as pool:
        official = list(pool.map(read_official, jobs))
    write_csv(OFFICIAL, official, OFFICIAL_FIELDS)
    print(f"{len(done)} links resolved; official pages read: {sum(o['status'] == 'read' for o in official)}/{len(official)}")
    for o in official:
        if o["status"] != "read":
            print("  ", o["status"], o["url"])


if __name__ == "__main__":
    main()
