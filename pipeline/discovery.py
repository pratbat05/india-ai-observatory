"""Stage 1: run every configured query and keep each raw response.

    python -m pipeline.discovery                     # fetch what is missing
    python -m pipeline.discovery --refresh           # fetch everything again
    python -m pipeline.discovery --provider gdelt    # use another provider
"""
import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from .config import QUERIES, RAW, SETTINGS, STATES, LIGHT
from .news_api import PROVIDERS, MissingKey


def jobs(provider):
    """(file stem, query, start, end) for every query and quarter."""
    queries = {}
    if provider == "gdelt":  # its query syntax is stricter and every call costs seconds
        for state in [s for s in STATES if s not in LIGHT]:
            queries[f"state__{CODE(state)}__all"] = f'"{state}" government "artificial intelligence"'
        queries["union__gdelt"] = '"IndiaAI Mission"'
        queries["union__gdelt-safety"] = 'India "AI governance"'
    else:
        for state in [s for s in STATES if s not in LIGHT]:
            for theme, words in QUERIES["state_themes"].items():
                queries[f"state__{CODE(state)}__{theme}"] = QUERIES["state_template"].format(state=state, theme=words)
        for group in ("union", "official"):
            for name, q in QUERIES[f"{group}_queries"].items():
                if group == "official" and provider != "google_news":
                    continue  # site: searches are a Google feature
                queries[f"{group}__{name}"] = q
    out = [(f"{provider}__{k}__{a}", q, a, b) for k, q in queries.items() for a, b in QUERIES["quarters"]]
    if provider == "google_news":
        out += [(f"{provider}__light__{CODE(state)}__{theme}__{a}", QUERIES["state_template"].format(state=state, theme=words), a, b)
                for state in LIGHT for theme, words in QUERIES["light_themes"].items() for a, b in QUERIES["half_years"]]
    return out


def CODE(state):
    return SETTINGS["states"][state]["code"].lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default=SETTINGS["collection"]["provider"], choices=PROVIDERS)
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    conf, search = SETTINGS["collection"], PROVIDERS[args.provider]
    slow = args.provider == "gdelt"
    RAW.mkdir(parents=True, exist_ok=True)

    def run(job):
        stem, query, start, end = job
        path = RAW / f"{stem}.json"
        if path.exists() and not args.refresh:
            return stem, "cached"
        for attempt in range(3):
            time.sleep(conf["gdelt_pause_seconds"] * (attempt + 1) if slow else conf["pause_seconds"] + 2 * attempt)
            try:
                rows = search(query, start, end)
                path.write_text(json.dumps({"provider": args.provider, "query": query, "start": str(start),
                                            "end": str(end), "retrieved": datetime.now(timezone.utc).isoformat(),
                                            "rows": rows}, ensure_ascii=False))
                return stem, len(rows)
            except MissingKey as exc:
                sys.exit(str(exc))
            except Exception as exc:  # one failed query must not stop the run
                error = exc
        return stem, f"FAILED {type(error).__name__}: {str(error)[:90]}"

    todo = jobs(args.provider)
    with ThreadPoolExecutor(1 if slow else conf["workers"]) as pool:
        results = list(pool.map(run, todo))
    failed = [r for r in results if str(r[1]).startswith("FAILED")]
    print(f"{args.provider}: {len(todo) - len(failed)}/{len(todo)} queries ok, "
          f"{sum(r[1] for r in results if isinstance(r[1], int))} items")
    for r in failed:
        print("  ", *r)


if __name__ == "__main__":
    main()
