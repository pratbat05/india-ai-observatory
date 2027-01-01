"""Stage: reads news articles in full where the site allows it.

    python -m pipeline.read_articles

Only the sentence that best matches the headline is stored, not the article, because the text
belongs to the publisher. Sites that refuse (HTTP 403) or disallow it in robots.txt are recorded
and skipped. Reading an article supports a record but never makes it "Verified": that needs
official text.
"""
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

from .config import DATA
from .evidence import excerpt, is_official
from .extract_events import assign, in_scope, load_annotations
from .parse import read_csv, write_csv
from .scraper import fetch, robots
from .verify import URLS

OUT = DATA / "processed" / "article_text.csv"
FIELDS = ["article_id", "url", "excerpt", "chars", "status"]


def body(html):
    """Article text: the publisher's structured data if present, otherwise the main text block."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all("script", type="application/ld+json"):
        found = re.search(r'"articleBody"\s*:\s*("(?:[^"\\]|\\.)*")', tag.string or "", re.S)
        if found:
            try:
                text = json.loads(found[1], strict=False)
            except ValueError:
                continue
            if len(text) > 300:
                return " ".join(BeautifulSoup(text, "html.parser").get_text(" ").split())
    for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form"]):
        tag.decompose()
    paragraphs = defaultdict(list)
    for p in soup.find_all("p"):
        paragraphs[id(p.parent)].append(" ".join(p.get_text(" ", strip=True).split()))
    blocks = [" ".join(ps) for ps in paragraphs.values()]
    blocks += [" ".join(d.get_text(" ", strip=True).split())
               for d in soup.find_all(["article", "div"], class_=re.compile(r"article-?(body|content|text|detail)|story-?(body|content)", re.I))]
    return max(blocks, key=len, default="")


def read_host(articles):
    """One site at a time, in order, so no site gets parallel requests."""
    parser, rules = robots(urlsplit(articles[0]["url"]).netloc)
    out, refusals = [], 0
    for a in articles:
        row = {"article_id": a["article_id"], "url": a["url"]}
        if parser is None:
            out.append({**row, "status": "site unreachable"})
        elif not parser.can_fetch("*", a["url"]):
            out.append({**row, "status": "robots.txt disallows"})
        elif refusals >= 2:
            out.append({**row, "status": "site refuses automated reading"})
        else:
            try:
                text = body(fetch(a["url"]))
                quote = excerpt(text, a["title"]) if len(text) > 300 else ""
                out.append({**row, "excerpt": quote, "chars": len(text), "status": "read" if quote else "no matching text"})
            except PermissionError:
                out.append({**row, "status": "robots.txt disallows"})
            except Exception as exc:
                refused = "403" in str(exc) or "401" in str(exc) or "ProxyError" in type(exc).__name__
                refusals += refused
                out.append({**row, "status": "site refuses automated reading" if refused else f"failed: {type(exc).__name__}"})
    return out


def main():
    kept, _ = in_scope(read_csv(DATA / "processed" / "discovered.csv"))
    rows = load_annotations()
    assign(kept, rows)
    urls = {r["article_id"]: r["publisher_url"] for r in read_csv(URLS)}
    sites = defaultdict(list)
    for r in rows:
        for m in r["members"]:
            url = urls.get(m["article_id"], "")
            if url and not is_official(url) and "news.google.com" not in url:
                sites[urlsplit(url).netloc].append({**m, "url": url})
    with ThreadPoolExecutor(12) as pool:
        out = [x for rows_ in pool.map(read_host, sites.values()) for x in rows_]
    write_csv(OUT, out, FIELDS)
    print(Counter(x["status"] for x in out).most_common())
    print("read from", Counter(urlsplit(x["url"]).netloc for x in out if x["status"] == "read").most_common(12))


if __name__ == "__main__":
    main()
