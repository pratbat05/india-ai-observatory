"""Discovery adapters. Each returns a list of dicts: title, url, publisher, publisher_url, published.

google_news needs no key and is the default. gdelt needs no key but is rate limited.
newsapi and gnews run only when their key is set in the environment (.env.example).
"""
import json
import os
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime

import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (research prototype; AI policy tracker)"}
TIMEOUT = 20


class MissingKey(RuntimeError):
    pass


def _get(url, params):
    r = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r


def google_news(query, start, end):
    r = _get("https://news.google.com/rss/search",
             {"q": f"{query} after:{start} before:{end}", "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
    rows = []
    for item in ET.fromstring(r.content).iter("item"):
        src = item.find("source")
        name = (src.text or "").strip() if src is not None else ""
        title = " ".join((item.findtext("title") or "").split())
        rows.append({"title": title.removesuffix(f" - {name}") if name else title, "url": item.findtext("link"),
                     "publisher": name, "publisher_url": src.get("url", "") if src is not None else "",
                     "published": item.findtext("pubDate") or ""})
    return rows


def gdelt(query, start, end):
    r = _get("https://api.gdeltproject.org/api/v2/doc/doc",
             {"query": f"{query} sourcecountry:IN sourcelang:english", "mode": "artlist", "format": "json",
              "maxrecords": 100, "startdatetime": f"{start:%Y%m%d}000000", "enddatetime": f"{end:%Y%m%d}000000"})
    return [{"title": " ".join(a["title"].split()), "url": a["url"], "publisher": a["domain"],
             "publisher_url": "https://" + a["domain"],
             "published": datetime.strptime(a["seendate"], "%Y%m%dT%H%M%SZ").date().isoformat()}
            for a in json.loads(r.text, strict=False).get("articles", [])]


def _key(name):
    if not os.environ.get(name):
        raise MissingKey(f"{name} is not set; see .env.example")
    return os.environ[name]


def newsapi(query, start, end):
    r = _get("https://newsapi.org/v2/everything", {"q": query, "from": start, "to": end, "language": "en",
                                                    "pageSize": 100, "apiKey": _key("NEWSAPI_KEY")})
    return [{"title": a["title"], "url": a["url"], "publisher": a["source"]["name"], "publisher_url": "",
             "published": a["publishedAt"][:10]} for a in r.json()["articles"]]


def gnews(query, start, end):
    r = _get("https://gnews.io/api/v4/search", {"q": query, "from": f"{start}T00:00:00Z", "to": f"{end}T00:00:00Z",
                                                "country": "in", "lang": "en", "max": 100, "apikey": _key("GNEWS_KEY")})
    return [{"title": a["title"], "url": a["url"], "publisher": a["source"]["name"],
             "publisher_url": a["source"]["url"], "published": a["publishedAt"][:10]} for a in r.json()["articles"]]


PROVIDERS = {"google_news": google_news, "gdelt": gdelt, "newsapi": newsapi, "gnews": gnews}
