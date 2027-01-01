"""Checks every monitored source and writes data/source_registry.csv.

    python -m pipeline.source_registry

A source that fails stays in the registry with the reason.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlsplit

import requests
import yaml

from .config import DATA, ROOT
from .news_api import HEADERS
from .parse import read_csv, write_csv
from .scraper import robots

FIELDS = ["source_id", "source_name", "source_url", "source_type", "state_scope", "department_or_owner",
          "collection_method", "priority", "last_checked", "last_successful_fetch", "access_status",
          "robots_status", "notes"]
PATH = DATA / "source_registry.csv"


def check(src):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    try:
        code = requests.get(src["url"], headers=HEADERS, timeout=20).status_code
        status = "ok" if code == 200 else "rate limited" if code == 429 else f"refused (HTTP {code})"
    except requests.RequestException as exc:
        status = f"failed ({type(exc).__name__})"
    return {"source_id": src["id"], "source_name": src["name"], "source_url": src["url"], "source_type": src["type"],
            "state_scope": src["scope"], "department_or_owner": src["owner"], "collection_method": src["method"],
            "priority": src["priority"], "last_checked": now, "last_successful_fetch": now if status == "ok" else "",
            "access_status": status, "robots_status": robots(urlsplit(src["url"]).netloc)[1], "notes": src["notes"]}


def main():
    sources = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text())
    old = {r["source_id"]: r for r in read_csv(PATH)} if PATH.exists() else {}
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(check, sources))
    for r in rows:  # remember the last time a now-failing source worked
        r["last_successful_fetch"] = r["last_successful_fetch"] or old.get(r["source_id"], {}).get("last_successful_fetch", "")
        print(r["source_id"], r["access_status"], "|", r["robots_status"], "|", r["source_name"])
    write_csv(PATH, rows, FIELDS)


if __name__ == "__main__":
    main()
