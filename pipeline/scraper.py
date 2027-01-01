"""Direct scraping of official pages: polite, cached and robots-aware."""
import hashlib
import json
import re
import time
from functools import lru_cache
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from .config import RAW
from .news_api import HEADERS

CACHE = RAW.parent / "cache"
TIMEOUT = 25


@lru_cache(maxsize=None)
def robots(host):
    """(parser, status). A missing or non-text robots.txt means no rules were published."""
    parser = RobotFileParser()
    try:
        r = requests.get(f"https://{host}/robots.txt", headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException:
        return None, "unreachable"
    if r.status_code == 200 and re.search(r"(?im)^\s*user-agent:", r.text):
        parser.parse(r.text.splitlines())
        return parser, "rules found"
    parser.parse([])
    return parser, "none published"


def allowed(url):
    parser, _ = robots(urlsplit(url).netloc)
    return parser is not None and parser.can_fetch(HEADERS["User-Agent"], url)


def fetch(url):
    """Response bytes, from the cache when already fetched. Raises on refusal or error."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / hashlib.sha256(url.encode()).hexdigest()[:20]
    if path.exists():
        return path.read_bytes()
    if not allowed(url):
        raise PermissionError("robots.txt disallows this page or could not be read")
    time.sleep(0.4)
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    path.write_bytes(r.content)
    return r.content


def read_pib(url):
    """Title, ministry, posting date and body of a Press Information Bureau release."""
    soup = BeautifulSoup(fetch(url), "html.parser")
    body = soup.select_one(".innner-page-main-about-us-content-right-part")
    if body is None:
        raise ValueError("no release text on page")
    stamp = soup.select_one("#PrDateTime")
    ministry = soup.select_one(".MinistryNameSubhead")
    date = re.search(r"(\d{1,2} [A-Z]{3} \d{4})", stamp.get_text(" ") if stamp else "")
    return {"ministry": ministry.get_text(" ", strip=True) if ministry else "",
            "posted": time.strftime("%Y-%m-%d", time.strptime(date[1], "%d %b %Y")) if date else "",
            "text": " ".join(body.get_text(" ", strip=True).split())}


def read_page(url):
    """Main text of an ordinary HTML page."""
    soup = BeautifulSoup(fetch(url), "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return " ".join((soup.find("main") or soup.body or soup).get_text(" ", strip=True).split())


def scrape_listing(source):
    """Matching links on a source's listing page, as (title, url)."""
    soup = BeautifulSoup(fetch(source["listing"]), "html.parser")
    found = {}
    for a in soup.find_all("a", href=True):
        title = " ".join(a.get_text(" ").split())
        if len(title) > 30 and re.search(source["match"], title):
            found.setdefault(urljoin(source["listing"], a["href"]), title)
    return [(t, u) for u, t in found.items()]


def save_batch(name, rows, retrieved):
    (RAW / f"direct_scrape__official__{name}.json").write_text(json.dumps(
        {"provider": "direct_scrape", "query": name, "retrieved": retrieved, "rows": rows}, ensure_ascii=False))
