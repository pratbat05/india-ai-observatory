import streamlit as st

from dashboard.components import charts, feed
from dashboard.components.data import PLACES, load, organisations
from dashboard.components.theme import page, plot, section

ev, _, people, _ = load()
page("Who's involved", "Who works on AI governance, safety and policy in India, and who is named in the developments recorded here.")
directory = organisations()
section("Directory", "A starting list, not a complete one. Being listed is not an endorsement.")
a, b = st.columns(2)
kinds = a.multiselect("Kind", list(directory["type"].unique()), placeholder="All kinds", key="st_dkind")
themes = b.multiselect("Theme", sorted(directory["theme"].unique()), placeholder="All themes", key="st_theme")
shown = directory[directory["type"].isin(kinds or directory["type"]) & directory["theme"].isin(themes or directory["theme"])]
for name, group in shown.groupby("type", sort=False):
    st.subheader(f"{name} ({len(group)})", anchor=False)
    st.html('<div class="orgs">' + "".join(
        f'<div>{feed.link(r["source_url"], r["name"])}<span>{feed.esc(r["base"])} · {feed.esc(r["theme"])} · {feed.esc(r["basis"]).lower()}</span>'
        f'{feed.esc(r["what_they_do"])}</div>' for _, r in group.iterrows()) + "</div>")
st.html('<p class="note">"Official release read" means the description comes from a government release that was read, and "Website read" that it comes from their own site. "Search listing" means it comes '
        "from a web search and the page itself was not opened, so check it before relying on it.</p>")

section("Named in the developments", "A link is recorded only when a source names the organisation in that development.")
govs = people["stakeholder_name"].str.startswith("Government of")
a, b = st.columns(2)
kind = a.multiselect("Type", sorted(people["stakeholder_type"].unique()), placeholder="All types", key="st_kind")
place = b.multiselect("Place", PLACES, placeholder="All places", key="st_place")
p = people[~govs]
if kind:
    p = p[p["stakeholder_type"].isin(kind)]
if place:
    p = p[p["state_or_national_scope"].isin(place)]
table = p.groupby("stakeholder_name").agg(
    Type=("stakeholder_type", "first"), Developments=("event_id", "nunique"),
    Roles=("stakeholder_role", lambda r: ", ".join(sorted(set(r)))),
    Places=("state_or_national_scope", lambda r: ", ".join(sorted(set(r))))).sort_values("Developments", ascending=False)
left, right = st.columns([1, 1.5], gap="large")
with left:
    section("Named most often")
    plot(charts.bars(table["Developments"].head(12)), "st_bar")
with right:
    section("All organisations", f"{len(table)} organisations match.")
    st.dataframe(table.reset_index(names="Organisation"), hide_index=True, width="stretch", height=440)
if len(table):
    section("One organisation's record")
    who = st.selectbox("Organisation", list(table.index), key="st_who", label_visibility="collapsed")
    ids = people[people["stakeholder_name"] == who]["event_id"]
    partners = people[people["event_id"].isin(ids) & (people["stakeholder_name"] != who)]["stakeholder_name"].value_counts()
    if len(partners):
        st.html(f'<p class="note">Named alongside: {", ".join(f"{feed.esc(n)} ({c})" for n, c in partners.head(8).items())}. '
                "Being named together does not by itself mean a partnership.</p>")
    feed.rows(ev[ev["event_id"].isin(ids)].sort_values("first_reported_date", ascending=False), "st", per_page=6)
