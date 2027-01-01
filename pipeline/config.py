"""Loads config/*.yaml. Every scope decision lives there, not in code."""
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
SETTINGS = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text())
QUERIES = yaml.safe_load((ROOT / "config" / "search_queries.yaml").read_text())

UNION = "Union"
WINDOW_START, WINDOW_END = SETTINGS["window"]["start"], SETTINGS["window"]["end"]
STATES = {name: s["aliases"] for name, s in SETTINGS["states"].items()}
CODES = {name: s["code"] for name, s in SETTINGS["states"].items()} | {UNION: SETTINGS["union"]["code"]}
UNION_ALIASES = SETTINGS["union"]["aliases"]
OTHER_STATES = SETTINGS["other_states"]
LIGHT = [name for name, s in SETTINGS["states"].items() if s.get("light")]  # covered with fewer queries
