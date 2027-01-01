"""Event rows, the detail dialog and the shared filters."""
import html

import pandas as pd
import streamlit as st

from .data import DATA, PLACES, TIERS, csv_bytes, has_any, load

STATUS_CLASS = {"Verified": "ok", "Partially verified": "", "Pending verification": "warn"}
esc = lambda s: html.escape(str(s))
day = lambda d: f"{d.day} {d:%b %Y}" if pd.notna(d) else "not stated"


def link(url, text):
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(text)}</a>'


def best_source(e):
    """(url, label) for an event: the official source if there is one."""
    if isinstance(e["primary_source_url"], str):
        return e["primary_source_url"], "Official source"
    return e["supporting_source_urls"][0], "News report"


def summary_html(e):
    url, label = best_source(e)
    status = e["verification_status"]
    bits = [day(e["first_reported_date"]), esc(e["state"]), esc(e["primary_domain"]), esc(e["implementation_stage"]),
            f"{esc(e['significance_category'])} significance",
            f'<span class="{STATUS_CLASS.get(status, "")}">{esc(e["evidence_confidence"])}, {esc(status.lower())}</span>',
            link(url, label)]
    return (f'<div class="ev"><p class="t">{esc(e["event_summary"])}</p>'
            f'<p class="m">{" · ".join(f"<span class=tag>{b}</span>" for b in bits)}</p></div>')


@st.dialog("Development record", width="large")
def detail(event_id):
    ev, ar, people, _ = load()
    e = ev.set_index("event_id", drop=False).loc[event_id]
    st.subheader(e["event_summary"], anchor=False)
    if e["human_review_required"]:
        st.html('<p class="warn">Labelled by AI and not yet checked by a person.</p>')
    amount = ""
    if pd.notna(e["funding_amount"]):
        sign = "₹" if e["funding_currency"] == "INR" else "$"
        value = f"{e['funding_amount'] / 1e7:,.0f} crore" if sign == "₹" else f"{e['funding_amount'] / 1e9:,.1f} billion"
        amount = f"{sign}{value} ({e['funding_status'].lower()})"
    facts = [("Where", e["where_it_happened"]), ("First reported", day(e["first_reported_date"])),
             ("Date in official source", day(e["event_date"])), ("Latest report", day(e["latest_update_date"])),
             ("Stage", e["implementation_stage"]), ("Government role", e["government_involvement"]),
             ("Domain", e["primary_domain"]), ("Also relates to", ", ".join(e["secondary_domains"])),
             ("SAFL lens", ", ".join(e["safl_lens"])), ("Activity", ", ".join(e["activity_types"])), ("Sector", e["sector"]),
             ("Money", amount), ("Stated reason", "Not stated in the sources read"),
             ("Evidence", f"{TIERS[e['evidence_confidence']]}. {e['verification_status']}."), ("Record ID", event_id)]
    st.html('<dl class="facts">' + "".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in facts if v) + "</dl>")
    st.subheader("Who is involved", anchor=False)
    st.html('<dl class="facts">' + "".join(f"<dt>{esc(p.stakeholder_role)}</dt><dd>{esc(p.stakeholder_name)}, {esc(p.stakeholder_type.lower())}</dd>"
                                          for p in people[people["event_id"] == event_id].itertuples()) + "</dl>")
    st.subheader("Evidence", anchor=False)
    st.html(f'<p class="quote">{esc(e["supporting_evidence_excerpt"])}</p>')
    rows = ar[ar["event_id"] == event_id].sort_values(["source_tier", "publication_date"])
    st.html('<div class="src">' + "".join(
        f'<p class="note">{day(r.publication_date)} · {r.source_tier} · {link(r.source_url, r.publisher)}: {esc(r.headline)}</p>'
        for r in rows.itertuples()) + "</div>")
    st.subheader(f"Why it ranks {e['significance_category'].lower()} ({e['significance_score']} of 100)", anchor=False)
    st.html(f'<p class="note">{esc(e["significance_rationale"])} This is a reading-order aid, not a measure of policy quality.</p>')
    if isinstance(e["initiative"], str):
        thread = ev[ev["initiative"] == e["initiative"]].sort_values("first_reported_date")
        if len(thread) > 1:
            st.subheader(f"Part of: {e['initiative']}", anchor=False)
            st.html(steps(thread))


def steps(thread):
    return "".join(f'<div class="step"><span>{day(r.first_reported_date)}</span><b>{esc(r.implementation_stage)}</b>'
                   f'<p style="margin:0">{esc(r.event_summary)}</p></div>' for r in thread.itertuples())


def rows(ev, key, per_page=10, narrow=False, count=False):
    """Event rows with a button that opens the full record."""
    if ev.empty:
        st.html('<p class="note">No records match. Remove a filter to see more.</p>')
        return
    pages = -(-len(ev) // per_page)
    n = 1
    if pages > 1:
        left, right = st.columns([5, 1.2], vertical_alignment="bottom")
        n = right.number_input(f"Page (of {pages})", 1, pages, key=f"{key}_page")
        left.html(f'<p class="note">{len(ev)} records, showing {(n - 1) * per_page + 1} to {min(n * per_page, len(ev))}</p>')
    elif count:
        st.html(f'<p class="note">{len(ev)} record{"s" if len(ev) != 1 else ""}</p>')
    for _, e in ev.iloc[(n - 1) * per_page:n * per_page].iterrows():
        text, button = st.columns([3, 1.15] if narrow else [7, 1], vertical_alignment="center")
        text.html(summary_html(e))
        if button.button("Details", key=f"{key}_{e['event_id']}", width="stretch"):
            detail(e["event_id"])
        st.divider()


def search(ev, text):
    if not text.strip():
        return ev
    hay = ev["event_summary"] + " " + ev["event_title"] + " " + ev["who_is_involved"].map(" ".join) + " " + ev["event_id"]
    return ev[hay.str.contains(text.strip(), case=False, regex=False)]


def export(ev, key, label="Download these records (CSV)"):
    st.download_button(label, csv_bytes(ev), "events_filtered.csv", "text/csv", key=key)


def raw_file(name, label):
    st.download_button(label, (DATA / name).read_bytes(), name, "text/csv", key=f"dl_{name}")


def pick(ev, place, domain, lens=None):
    if place:
        ev = ev[ev["state"].isin(place)]
    if domain:
        ev = ev[ev["primary_domain"].isin(domain)]
    if lens:
        ev = ev[has_any(ev["safl_lens"], lens)]
    return ev
