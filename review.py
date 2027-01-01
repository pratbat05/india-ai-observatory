"""Local tool for checking records. Run with: streamlit run review.py

Decisions are written to data/annotations.csv. Nothing is marked checked unless a person presses
the button after ticking that they opened the source. Do not put this online: it edits files.
"""
import csv
import subprocess
import sys

import streamlit as st

from dashboard.components.data import load
from dashboard.components.feed import day, esc, link
from dashboard.components.theme import page
from pipeline.classify import DOMAINS, LENS
from pipeline.config import DATA

PATH = DATA / "annotations.csv"
STAGES = ["proposed", "announced", "signed", "approved", "funded", "under development", "operational", "launched", "expanded", "completed", "discontinued"]


def read():
    with open(PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(index, **changes):
    rows = read()
    rows[index].update(changes)
    with open(PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


st.set_page_config(page_title="Review records", layout="centered")
ev, ar, _, _ = load()
rows = read()
page("Review records", "Open the source, compare it with the record, then decide.")
done = sum(r["review_status"] != "ai_first_pass" for r in rows)
st.progress(done / len(rows), f"{done} of {len(rows)} decided")

where = {(r["state"], r["summary"]): i for i, r in enumerate(rows) if r["review_status"] == "ai_first_pass"}
rank = {"Pending verification": 0, "Partially verified": 1, "Verified": 2}
order = ev.assign(rank=ev["verification_status"].map(rank)).sort_values(["significance_score", "rank"], ascending=[False, True])
queue = [(e, where[(e["state"], e["event_summary"])]) for _, e in order.iterrows() if (e["state"], e["event_summary"]) in where]
skipped = st.session_state.setdefault("skipped", set())
queue = [q for q in queue if q[1] not in skipped]
if not queue:
    st.html('<p class="lede">Nothing left in this queue. Rebuild the dataset to see your changes on the site.</p>')
else:
    e, i = queue[0]
    row = rows[i]
    st.subheader(e["event_summary"], anchor=False)
    st.html(f'<p class="note">{day(e["first_reported_date"])} · {esc(e["state"])} · {esc(e["verification_status"])} · '
            f'significance {e["significance_score"]} · {e["event_id"]}</p><p class="quote">{esc(e["supporting_evidence_excerpt"])}</p>')
    for a in ar[ar["event_id"] == e["event_id"]].sort_values("source_tier").head(8).itertuples():
        st.html(f'<p class="note src">{day(a.publication_date)} · {a.source_tier} · {link(a.source_url, a.publisher)}: {esc(a.headline)}</p>')
    with st.form(f"f{i}"):
        summary = st.text_area("Summary", row["summary"])
        a, b, c = st.columns(3)
        domain = a.selectbox("Domain", list(DOMAINS), list(DOMAINS).index(row["domain"]), format_func=DOMAINS.get)
        stage = b.selectbox("Stage", STAGES, STAGES.index(row["stage"]))
        lens = c.multiselect("SAFL lens", list(LENS), list(row["lens"]), format_func=LENS.get)
        opened = st.checkbox("I opened at least one source and it supports this record")
        ok, reject, skip = st.columns(3)
        if ok.form_submit_button("Confirm", type="primary", width="stretch"):
            if opened:
                save(i, summary=" ".join(summary.split()), domain=domain, stage=stage, lens="".join(sorted(lens)), review_status="human_verified")
                st.rerun()
            st.warning("Open a source and tick the box first.")
        if reject.form_submit_button("Reject", width="stretch"):
            save(i, review_status="rejected")
            st.rerun()
        if skip.form_submit_button("Skip for now", width="stretch"):
            skipped.add(i)
            st.rerun()

st.divider()
if st.button("Rebuild the dataset"):
    result = subprocess.run([sys.executable, "-m", "pipeline.export"], cwd=DATA.parent, capture_output=True, text=True)
    st.success("Rebuilt. The dashboard now shows your changes.") if result.returncode == 0 else st.error(result.stderr[-600:])
