import streamlit as st

from dashboard.components import charts, feed
from dashboard.components.data import PLACES, load
from dashboard.components.theme import note, plot, section
from pipeline.classify import DOMAINS, LENS


def render():
    ev, _, people, _ = load()
    note("Developments by research area, and by the Assessment, Development and Control lens.")
    a, b = st.columns([2, 1])
    domain = a.selectbox("Domain", ["All domains", *DOMAINS.values()], 1, key="rd_domain")
    lens = b.multiselect("SAFL lens", list(LENS.values()), placeholder="Any", key="rd_lens",
                         help="Assessment: testing and auditing AI. Development: building it safely. Control: rules, oversight and "
                              "accountability once it is in use. One development can have several.")
    secondary = st.toggle("Include developments where this is a secondary domain", key="rd_sec")
    d = feed.pick(ev, [], [], lens)
    if domain != "All domains":
        d = d[(d["primary_domain"] == domain) | (secondary & d["secondary_domains"].map(lambda x: domain in x))]
    st.html(f'<p class="note">{len(d)} developments, {d["evidence_confidence"].isin(["E1", "E2"]).sum()} with an official source.</p>')
    if domain != "All domains" and len(d) < 5:
        st.html('<p class="warn">Very few records. That may reflect how little is reported in English, not how little is being done.</p>')
    left, right = st.columns(2, gap="large")
    with left:
        section("Over time")
        plot(charts.trend(d["first_reported_date"], "developments"), "rd_trend")
        section("Organisations named most", "Governments are left out.")
        orgs = people[people["event_id"].isin(d["event_id"]) & ~people["stakeholder_name"].str.startswith("Government of")]
        plot(charts.bars(orgs["stakeholder_name"].value_counts().head(8)), "rd_orgs")
    with right:
        section("Where, and how far")
        st.html(charts.legend(d))
        plot(charts.phases(d, order=PLACES), "rd_phase")
    section("The developments")
    feed.rows(d.sort_values("significance_score", ascending=False), "rd", per_page=8)
