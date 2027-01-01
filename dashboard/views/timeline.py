import streamlit as st

from dashboard.components import charts, feed
from dashboard.components.data import PHASES, PLACES, load
from dashboard.components.theme import note, plot, section
from pipeline.classify import DOMAINS


def render():
    ev, _, _, _ = load()
    note("When developments were first reported, and how the longer-running ones moved on.")
    c = st.columns(4)
    place = c[0].multiselect("Place", PLACES, placeholder="All", key="tl_place")
    domain = c[1].multiselect("Research domain", list(DOMAINS.values()), placeholder="All", key="tl_domain")
    sig = c[2].multiselect("Significance", ["High", "Medium", "Low"], placeholder="All", key="tl_sig")
    phase = c[3].multiselect("Stage", list(PHASES), placeholder="All", key="tl_phase")
    d = feed.pick(ev, place, domain)
    d = d[d["significance_category"].isin(sig or ["High", "Medium", "Low"]) & d["phase"].isin(phase or list(PHASES))]
    section("Every development", "Each dot is one development. Larger dots rate higher for significance. Hover to read one.")
    st.html(charts.legend(d))
    plot(charts.lanes(d), "tl_lanes")
    freq = st.segmented_control("Group by", ["Month", "Week"], default="Month", key="tl_freq") or "Month"
    plot(charts.trend(d["first_reported_date"], "developments", freq[0], 220), "tl_trend")

    section("Following one initiative", "Initiatives that appear in more than one development. Dates are first reports. An official "
                                        "date, where one was found, is in the record itself.")
    counts = ev["initiative"].value_counts()
    threads = [t for t in counts.index if counts[t] > 1]
    name = st.selectbox("Initiative", threads, key="tl_thread", label_visibility="collapsed")
    thread = ev[ev["initiative"] == name].sort_values("first_reported_date")
    st.html(feed.steps(thread))
    with st.expander("Open the records"):
        feed.rows(thread, "tl")
