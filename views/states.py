import pandas as pd
import streamlit as st

from dashboard.components import charts, feed
from dashboard.components.data import STATES, load
from dashboard.components.theme import note, plot, section


def render():
    ev, ar, _, _ = load()
    note("Two states side by side. This is not a ranking: the record counts depend on how much English-language "
                           "news each state gets.")
    pick = st.columns(2, gap="large")
    chosen = [pick[0].selectbox("First state", STATES, 1, key="se_a"), pick[1].selectbox("Second state", STATES, 3, key="se_b")]
    data = [ev[ev["state"] == s] for s in chosen]


    def facts(state, d):
        reports = ar[ar["event_id"].isin(d["event_id"])]
        return {"Developments": len(d), "News reports behind them": len(reports), "Different publishers": reports["publisher"].nunique(),
                "With an official source": d["evidence_confidence"].isin(["E1", "E2"]).sum(),
                "Approved or funded": (d["phase"] == "Approved or funded").sum(),
                "New bodies, policies or rules": d["activity_types"].map(lambda a: bool({"Institutional establishment", "Policy formulation",
                                                                                         "Regulation and legislation"} & set(a))).sum(),
                "High significance": (d["significance_category"] == "High").sum()}


    section("At a glance")
    st.table(pd.DataFrame({s: facts(s, d) for s, d in zip(chosen, data)}))
    blocks = [("How far things have got", lambda d, k: plot(charts.bars(d["phase"].value_counts()), k)),
              ("What it is about", lambda d, k: plot(charts.domains(d), k)),
              ("What kind of action", lambda d, k: plot(charts.bars(d["activity_types"].explode().value_counts().head(7)), k)),
              ("When", lambda d, k: plot(charts.trend(d["first_reported_date"], "developments", height=220), k)),
              ("Most significant", lambda d, k: feed.rows(d.sort_values("significance_score", ascending=False).head(4), k, narrow=True))]
    for i, (title, draw) in enumerate(blocks):
        section(title)
        for col, state, d in zip(st.columns(2, gap="large"), chosen, data):
            with col:
                st.subheader(state, anchor=False)
                draw(d, f"se_{i}_{chosen.index(state)}_{id(col)}" if chosen[0] == chosen[1] else f"se_{i}_{state}")
    section("All places by domain", "Places with four or more records. Primary domain only. Blank means no record was found, not that nothing happened.")
    plot(charts.heat(ev), "se_heat")
