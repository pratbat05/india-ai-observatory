import streamlit as st

from dashboard.components import charts, feed
from dashboard.components.data import CORE, PLACES, STATES, featured, load, organisations, run_stats
from dashboard.components.insights import observations
from dashboard.components.theme import CSS, plot, section
from pipeline.classify import DOMAINS, LENS

ev_all, ar, people, _ = load()
stats = run_stats()
FULL = {short: full for full, short in charts.SHORT.items()}


def first_point(event):
    points = event.selection.points if event and event.selection else []
    return points[0] if points else {}


def from_map():
    """A click on the map sets the place menu, so the two never disagree."""
    data = first_point(st.session_state["ov_map"]).get("customdata")
    data = data[0] if isinstance(data, list) else data
    if data:
        st.session_state["ov_focus"] = data


def ranked(d):
    """Better-supported records first, then by significance."""
    return d.assign(ok=d["verification_status"] != "Pending verification").sort_values(
        ["ok", "significance_score", "first_reported_date"], ascending=False)


def highlight(d):
    return ranked(d).iloc[0]


def lines(d, key):
    for _, e in d.iterrows():
        text, button = st.columns([3.2, 1], vertical_alignment="center")
        text.html(f'<div class="ev"><p class="t" style="font-size:1rem">{feed.esc(e["event_summary"])}</p>'
                  f'<p class="m">{feed.day(e["first_reported_date"])} · {feed.link(*feed.best_source(e))}</p></div>')
        if button.button("Details", key=f"{key}_{e['event_id']}", width="stretch"):
            feed.detail(e["event_id"])


# The filters sit lower on the page but shape everything, so read their current values first.
place, domain, lens = (st.session_state.get(k, []) for k in ("ov_place", "ov_domain", "ov_lens"))
ev = feed.pick(ev_all, place, domain, lens)

st.html(CSS)
st.html('<h1 class="front">India AI Policy Observatory</h1><p class="lede">What India\'s states and Union government did on AI in 2026, '
        "how far each step got, and what evidence supports it.</p>")


def show(name):
    st.session_state["ov_focus"] = name


focus = st.session_state.get("ov_focus", "All places")
d = ev if focus == "All places" else ev[ev["state"] == focus]
running = (ev["phase"] == "Under way or operating").sum()
left, right = st.columns([1.08, 1], gap="large")
with left:
    plot(charts.india_map(ev, focus, 590), "ov_map", on_select=from_map, selection_mode="points")
    st.html(charts.map_key() + f'<p class="note">Developments recorded, by state. Select a number to read more. {", ".join(CORE[:-1])} and {CORE[-1]} '
            "were searched in depth. The others had fewer searches, so a low number there does not mean little is happening.</p>")
with right:
    st.selectbox("Show", ["All places", *PLACES], key="ov_focus", help="Or select a state on the map. Union means national action.")
    if focus == "All places":
        st.html('<p class="note">The leading development in each place. Scroll for more, or select a name to open it.</p>' + charts.legend(ev))
        with st.container(height=545, border=False):
            for name in sorted(featured(ev, 4 if len(ev) > 60 else 1), key=lambda p: p == "Union"):
                mine = ev[ev["state"] == name]
                top = highlight(mine)
                head, strip = st.columns([1, 1.4], vertical_alignment="center")
                head.button(f"{name} ({len(mine)})", key=f"ov_go_{name}", type="tertiary", on_click=show, args=(name,))
                strip.html(charts.strip(mine))
                st.html(f'<p class="hl">{feed.esc(top["event_summary"])} {feed.link(*feed.best_source(top))}</p>')
    else:
        sourced = d["verification_status"].isin(["Verified", "Partially verified"]).sum()
        st.html(f'<div class="big"><div><b>{len(d)}</b><span>developments tracked</span></div><div><b>{sourced}</b><span>verified or reported '
                f'by two established outlets</span></div><div><b>{d["safl_lens"].map(bool).sum()}</b><span>on assessing, safely building or '
                "controlling AI</span></div></div>")
        st.html(charts.legend(d) + charts.strip(d, tall=True))
        st.subheader("Most significant", anchor=False)
        lines(ranked(d).head(3), "ov_best")
        st.subheader("Latest", anchor=False)
        lines(d[~d["event_id"].isin(ranked(d).head(3)["event_id"])].sort_values("first_reported_date", ascending=False).head(2), "ov_latest")
if focus == "All places":
    st.html('<p class="note">Each highlight is the highest-scoring development with an official source or two established '
            'outlets behind it, or the best available where there is none. Places with fewer than four records are on the map only. '
            "Bars show how far that place's developments have got.</p>")

section("Narrow the whole page")
a, b, c = st.columns(3)
a.multiselect("Place", PLACES, placeholder="All places", key="ov_place")
b.multiselect("Research domain", list(DOMAINS.values()), placeholder="All domains", key="ov_domain")
c.multiselect("SAFL lens", list(LENS.values()), placeholder="Any", key="ov_lens")
orgs = people[people["event_id"].isin(ev["event_id"])]["stakeholder_id"].nunique()
kpis = [(len(ev), "developments tracked"), (ev.loc[ev["state"].isin(STATES), "state"].nunique(), "states and territories"),
        ((ev["significance_category"] == "High").sum(), "rated high significance"),
        (ev["evidence_confidence"].isin(["E1", "E2"]).sum(), "with an official source"),
        (running, "reported under way or operating"), (orgs, "institutions named")]
st.html('<div class="kpis">' + "".join(f"<div><b>{n}</b><span>{t}</span></div>" for n, t in kpis) + "</div>")

left, right = st.columns(2, gap="large")
with left:
    section("What they are about", "Select a bar to read its records.")
    bar = first_point(plot(charts.domains(ev), "ov_domains", on_select="rerun", selection_mode="points"))
with right:
    section("What stands out")
    st.html("".join(f'<p class="insight">{o}</p>' for o in observations(ev)) or '<p class="note">Too few records to summarise.</p>')
chosen = FULL.get(str(bar.get("y", "")).strip())
if chosen:
    section(chosen)
    feed.rows(ev[ev["primary_domain"] == chosen].sort_values("significance_score", ascending=False), "ov_bar", per_page=5, count=True)

directory = organisations()
section("Who is working on AI governance and safety", "Government bodies, regulators, independent groups, research centres and startups. The full directory is under Who's involved.")
for col, kind in zip(st.columns(4, gap="medium"), ("Government", "Independent", "Research", "Startup or company")):
    group = directory[directory["type"] == kind]
    col.html(f'<p class="grp">{kind} <span>{len(group)}</span></p>' + "".join(
        f'<p class="org">{feed.link(r.source_url, r.name_)}<br><span>{feed.esc(r.theme)}</span></p>' for r in group.rename(columns={"name": "name_"}).head(6).itertuples()))

section("When it happened")
unit = st.segmented_control("Count", ["Developments", "News reports"], default="Developments", key="ov_unit", label_visibility="collapsed") or "Developments"
dates = ev["first_reported_date"] if unit == "Developments" else ar[ar["event_id"].isin(ev["event_id"])]["publication_date"]
plot(charts.trend(dates, unit.lower()), "ov_trend")

section("Priority developments", "Highest scores first. The score is a fixed rubric for reading order, explained under Data and method.")
feed.rows(ev.sort_values(["significance_score", "first_reported_date"], ascending=False).head(6), "ov_top")

section("Search everything")
q = st.text_input("Search", placeholder="e.g. police, university, RBI", key="ov_q", label_visibility="collapsed")
feed.rows(feed.search(ev, q).sort_values("first_reported_date", ascending=False), "ov_new", per_page=8, count=True)
st.html(f'<p class="note">Last collected {stats["collected"]}. {stats["human_verified"]} of {len(ev_all)} records have been checked by a person. '
        "The rest are AI-labelled first drafts.</p>")
