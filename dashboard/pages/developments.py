import streamlit as st

from dashboard.components import feed
from dashboard.components.data import PLACES, TIERS, has_any, load
from dashboard.components.theme import page
from pipeline.classify import DOMAINS, INVOLVEMENT, LENS, STAGES

ev, _, people, _ = load()
page("News and developments", "Every recorded development, one entry each, however many outlets reported it.")

q = st.text_input("Search summaries, headlines and organisations", placeholder="e.g. facial recognition", key="nd_q")
c = st.columns(4)
place = c[0].multiselect("Place", PLACES, placeholder="All", key="nd_place")
domain = c[1].multiselect("Research domain", list(DOMAINS.values()), placeholder="All", key="nd_domain")
stage = c[2].multiselect("Implementation stage", [s for s in STAGES if s in set(ev["implementation_stage"])], placeholder="All", key="nd_stage")
sig = c[3].multiselect("Significance", ["High", "Medium", "Low"], placeholder="All", key="nd_sig")
with st.expander("More filters"):
    d = st.columns(4)
    acts = d[0].multiselect("Activity type", sorted(ev["activity_types"].explode().unique()), placeholder="All", key="nd_act")
    sector = d[1].multiselect("Sector", sorted(ev["sector"].unique()), placeholder="All", key="nd_sector")
    tier = d[2].multiselect("Evidence", list(TIERS), format_func=TIERS.get, placeholder="All", key="nd_tier")
    lens = d[3].multiselect("SAFL lens", list(LENS.values()), placeholder="Any", key="nd_lens")
    role = d[0].multiselect("Government role", [i for i in INVOLVEMENT if i in set(ev["government_involvement"])], placeholder="All", key="nd_gov")
    kind = d[1].multiselect("Stakeholder type", sorted(people["stakeholder_type"].unique()), placeholder="All", key="nd_kind")
    scope = d[2].multiselect("Scope relevance", ["Direct", "Contextual"], placeholder="All", key="nd_scope")
    span = d[3].date_input("First reported", (ev["first_reported_date"].min(), ev["first_reported_date"].max()), key="nd_dates")

out = feed.pick(feed.search(ev, q), place, domain, lens)
for col, chosen in (("implementation_stage", stage), ("significance_category", sig), ("sector", sector),
                    ("evidence_confidence", tier), ("government_involvement", role), ("scope_relevance", scope)):
    if chosen:
        out = out[out[col].isin(chosen)]
if acts:
    out = out[has_any(out["activity_types"], acts)]
if kind:
    out = out[out["event_id"].isin(people[people["stakeholder_type"].isin(kind)]["event_id"])]
if len(span) == 2:
    out = out[out["first_reported_date"].dt.date.between(*span)]

left, right = st.columns([3, 1.3], vertical_alignment="bottom")
order = left.segmented_control("Order", ["Newest", "Most significant"], default="Newest", key="nd_order")
with right:
    feed.export(out, "nd_export")
keys = ["significance_score", "first_reported_date"] if order == "Most significant" else ["first_reported_date", "event_id"]
feed.rows(out.sort_values(keys, ascending=False), "nd", per_page=15, count=True)
