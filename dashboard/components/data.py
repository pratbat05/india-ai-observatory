"""Loads the exported CSVs. The dashboard never runs the pipeline."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from pipeline.config import LIGHT
from pipeline.config import STATES as SCOPE

ROOT = Path(__file__).parents[2]
DATA = ROOT / "data"
LISTS = ["who_is_involved", "stakeholder_roles", "secondary_domains", "safl_lens", "activity_types", "supporting_source_urls"]
CORE = [s for s in SCOPE if s not in LIGHT]  # covered in depth
STATES = CORE + sorted(LIGHT)
PLACES = ["Union"] + STATES
PHASES = {"Stated intent": ["Proposed", "Announced"], "MoU signed": ["MoU signed"],
          "Approved or funded": ["Approved", "Funded"],
          "Under way or operating": ["Under development", "Operational", "Expanded", "Completed"],
          "Discontinued": ["Discontinued"]}
TIERS = {"E1": "E1 Official document", "E2": "E2 Official announcement", "E3": "E3 Independent reporting",
         "E4": "E4 Preliminary or weak"}


def _stamp():
    return max((DATA / f"{n}.csv").stat().st_mtime for n in ("events", "articles", "stakeholders"))


@st.cache_data
def _load(stamp):
    ev = pd.read_csv(DATA / "events.csv", parse_dates=["event_date", "first_reported_date", "latest_update_date"])
    for c in LISTS:
        ev[c] = ev[c].fillna("").map(lambda s: [x for x in s.split("; ") if x])
    phase = {s: p for p, ss in PHASES.items() for s in ss}
    ev["phase"] = ev["implementation_stage"].map(phase)
    ev["month"] = ev["first_reported_date"].dt.to_period("M").dt.to_timestamp()
    ar = pd.read_csv(DATA / "articles.csv", parse_dates=["publication_date"])
    return ev, ar, pd.read_csv(DATA / "stakeholders.csv"), pd.read_csv(DATA / "source_registry.csv")


def load():
    return _load(_stamp())


def featured(ev, least=4):
    """Places with enough records to summarise, most first."""
    n = ev["state"].value_counts()
    return [p for p in n.index if n[p] >= least]


@st.cache_data
def organisations():
    return pd.read_csv(DATA / "organisations.csv").fillna("")


@st.cache_data
def run_stats():
    return json.loads((DATA / "processed" / "run_stats.json").read_text())


@st.cache_data
def outlines():
    return json.loads((DATA / "geo" / "india_states.json").read_text())


def csv_bytes(ev):
    """Filtered events in the same layout as events.csv."""
    out = ev.drop(columns=["phase", "month"]).copy()
    for c in LISTS:
        out[c] = out[c].map("; ".join)
    return out.to_csv(index=False, date_format="%Y-%m-%d").encode()


def has_any(series, wanted):
    return series.map(lambda xs: bool(set(xs) & set(wanted)))
