import pandas as pd
import streamlit as st

from dashboard.components import charts, feed
from dashboard.components.data import CORE, load, run_stats
from dashboard.components.theme import note, plot, section
from pipeline.config import SETTINGS


def render():
    ev, ar, _, src = load()
    s = run_stats()
    note("How a headline becomes a record, what supports it, and where this tracker falls short.")

    section("From articles to developments")
    st.html(f"""<dl class="facts">
    <dt>Found</dt><dd>{s['discovered']:,} unique articles from news search, including a search of official releases</dd>
    <dt>In scope</dt><dd>{s['in_scope']:,} name one of our governments taking a concrete AI action</dd>
    <dt>Merged</dt><dd>{s['linked_articles']} reports became {s['events']} separate developments</dd>
    <dt>Read in full</dt><dd>{s['official_read']} official documents and {s['news_read']} news articles. Most news sites could not be read, so {s['events'] - s['events_with_text']} developments still rest on headlines.</dd>
    <dt>Held back</dt><dd>{s['pending_groups']} groups of reports passed the filter but were not accepted as records</dd></dl>""")
    names = {"no_ai_term": "No AI term in the headline", "state_not_in_headline": "Place not named in the headline",
             "no_government_actor": "No government actor", "no_concrete_action": "No concrete action", "other_state": "A state outside the sample",
             "commentary_or_noise": "Commentary or noise", "central_or_private_body": "Body not run by the state", "outside_window": "Outside 2026",
             "several_states": "Several states, no clear actor"}
    with st.expander("Why articles were left out"):
        plot(charts.bars(pd.Series({names.get(k, k): v for k, v in s["rejected"].items()}), unit="articles"), "me_rej")

    section("How strong the evidence is", "The best source found for each development.")
    plot(charts.tiers(ev), "me_tiers")
    v = ev["verification_status"].value_counts()
    st.html(f"""<dl class="facts">
    <dt>Verified</dt><dd>{v.get('Verified', 0)}. An official source was read, and a sentence in it matches the headline. That confirms the announcement, not that the programme works.</dd>
    <dt>Partially verified</dt><dd>{v.get('Partially verified', 0)}. Two or more established outlets reported it.</dd>
    <dt>Pending</dt><dd>{v.get('Pending verification', 0)}. One established outlet, or only weaker sources.</dd>
    <dt>Checked by a person</dt><dd>{s['human_verified']} of {s['events']}. The rest are AI first drafts that need review.</dd></dl>""")

    section("How significance is scored", "A fixed rubric for reading order. It does not measure policy quality. Each part is scored 0 to 5, then weighted.")
    W = SETTINGS["scoring"]["weights"]
    st.table(pd.DataFrame([
        ["Scale", W["scale"], "National, statewide or local reach, stated value, number of people"],
        ["Government commitment", W["commitment"], "From proposal (1) to approved or funded (5)"],
        ["Lasting capacity", W["capacity"], "New bodies and rules score highest, one-off partnerships lowest"],
        ["Strategic importance", W["strategic"], "Highest when it concerns assessing, safely building or controlling AI"],
        ["Progress", W["progress"], "From proposal (0) to operating or expanded (4 to 5)"]], columns=["Part", "Weight (%)", "What it looks at"]).set_index("Part"))
    st.html(f'<p class="note">High is {SETTINGS["scoring"]["high"]} or more, medium is {SETTINGS["scoring"]["medium"]} or more.</p>')

    section("Sources monitored", "Checked when the tracker was last built. Failed sources stay on the list.")
    st.dataframe(src[["source_name", "source_type", "state_scope", "collection_method", "access_status", "robots_status", "last_checked", "source_url", "notes"]],
                 hide_index=True, width="stretch", column_config={
                     "source_name": "Source", "source_type": "Type", "state_scope": "Covers", "collection_method": "Method", "access_status": "Access",
                     "robots_status": "robots.txt", "last_checked": "Checked", "source_url": st.column_config.LinkColumn("Link"), "notes": "Notes"})
    st.html(f'<p class="note">The linked reports come from {ar[ar["event_id"].notna()]["publisher"].nunique()} publishers.</p>')

    section("Known limits")
    st.html("".join(f'<p class="insight"><b>{a}</b> {b}</p>' for a, b in [
        ("Mostly headlines.", "Most news sites block automated reading or were out of reach, so details that appear only in the article are often missing."),
        ("English only.", "News in Hindi, Tamil, Telugu, Odia, Gujarati and Kannada was not searched, which under-counts local action."),
        ("Few state documents.", "State government sites were mostly out of reach, so nearly all state records rest on news reports."),
    ("Uneven depth.", f"{', '.join(CORE[:-1])} and {CORE[-1]} were searched in depth. Other places had four broad searches each, so their counts are lower bounds."),
        ("Silence is not absence.", "A blank cell means nothing was found here. It does not mean nothing happened."),
        ("Operating means reported as operating.", "No deployment was independently confirmed.")]))

    section("The files behind this site")
    for col, (f, label) in zip(st.columns(4), [("events.csv", "Developments"), ("articles.csv", "Articles"), ("stakeholders.csv", "Stakeholders"), ("source_registry.csv", "Sources")]):
        with col:
            feed.raw_file(f, label)
