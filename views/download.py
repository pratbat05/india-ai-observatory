from calendar import month_abbr, month_name

import streamlit as st

from dashboard.components import feed
from dashboard.components.data import LISTS, PLACES, TIERS, has_any, load, organisations
from dashboard.components.theme import note, section
from pipeline.classify import DOMAINS, LENS, STAGES


def render():
    ev, ar, people, _ = load()

    KINDS = {"Developments": "One row per development, with its labels, score and sources.",
             "News articles": "One row per article found in scope, including those not yet tied to a development.",
             "Organisations": "One row per organisation named in a development."}
    kind = st.segmented_control("What each row is", list(KINDS), default="Developments", key="da_kind") or "Developments"
    note(KINDS[kind])
    PLACE_COLUMN = {"Developments": "state", "News articles": "state_scope", "Organisations": "state_or_national_scope"}[kind]
    table = {"Developments": ev, "News articles": ar, "Organisations": people}[kind]
    SLUG = {"Developments": "developments", "News articles": "articles", "Organisations": "organisations"}[kind]

    def to_csv(df):
        out = df.drop(columns=["phase", "month"], errors="ignore").copy()
        for c in set(LISTS) & set(out.columns):
            out[c] = out[c].map("; ".join)
        return out.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8-sig")  # the mark lets Excel show ₹ and ī

    section("Filter, then download", "Choose any mix of state, theme and month. Leave everything empty for the full dataset.")
    c = st.columns(3)
    places = c[0].multiselect("State", PLACES, placeholder="All, including Union", key="da_place")
    domain = c[1].multiselect("Theme", list(DOMAINS.values()), placeholder="All themes", key="da_domain")
    months = c[2].multiselect("Month", list(range(1, 13)), format_func=lambda m: f"{month_name[m]} 2026", placeholder="All of 2026", key="da_month")
    with st.expander("More filters"):
        c = st.columns(3)
        stage = c[0].multiselect("Stage reached", [s for s in STAGES if s in set(ev["implementation_stage"])], placeholder="All", key="da_stage")
        sig = c[1].multiselect("Significance", ["High", "Medium", "Low"], placeholder="All", key="da_sig")
        tier = c[2].multiselect("Evidence", list(TIERS), format_func=TIERS.get, placeholder="All", key="da_tier")
        acts = c[0].multiselect("Activity type", sorted(ev["activity_types"].explode().unique()), placeholder="All", key="da_act")
        lens = c[1].multiselect("SAFL lens", list(LENS.values()), placeholder="Any", key="da_lens")
        q = c[2].text_input("Contains the words", placeholder="e.g. police", key="da_q")

    match = ev
    for column, chosen in (("primary_domain", domain), ("implementation_stage", stage), ("significance_category", sig), ("evidence_confidence", tier)):
        if chosen:
            match = match[match[column].isin(chosen)]
    if acts:
        match = match[has_any(match["activity_types"], acts)]
    if lens:
        match = match[has_any(match["safl_lens"], lens)]
    by_record = bool(domain or stage or sig or acts or tier or lens)

    def in_month(dates):
        return dates.dt.month.isin(months or range(1, 13))

    if kind == "Developments":
        out = feed.search(match, q)
        out = out[in_month(out["first_reported_date"])]
    elif kind == "News articles":
        out = ar[ar["event_id"].isin(match["event_id"])] if by_record else ar
        out = out[in_month(out["publication_date"])]
        if q.strip():
            out = out[(out["headline"] + " " + out["publisher"]).str.contains(q.strip(), case=False, regex=False)]
    else:
        match = match[in_month(match["first_reported_date"])]
        out = people[people["event_id"].isin(feed.search(match, q)["event_id"])]
    if places:
        out = out[out[PLACE_COLUMN].isin(places)]
    filtered = len(out) < len(table)

    left, middle, right = st.columns([1.5, 1, 1], vertical_alignment="center")
    extra = " Articles not yet tied to a development carry no labels, so these filters leave them out." if kind == "News articles" and by_record else ""
    left.html(f'<p class="note">{len(out):,} of {len(table):,} rows match.{extra}</p>')
    tag = "_".join([p.lower().replace(" ", "-") for p in places[:3]] + [month_abbr[m].lower() for m in sorted(months)[:3]]) or "filtered"
    middle.download_button(f"Download these {len(out):,} rows", to_csv(out), f"india_ai_{SLUG}_{tag}.csv", "text/csv", key="da_filtered",
                           disabled=out.empty or not filtered, type="primary", width="stretch")
    right.download_button(f"Download full dataset ({len(table):,})", to_csv(table), f"india_ai_{SLUG}_all.csv", "text/csv", key="da_all", width="stretch")
    SHOW = {"Developments": ["first_reported_date", "state", "event_summary", "primary_domain", "implementation_stage", "significance_category",
                             "evidence_confidence", "verification_status"],
            "News articles": ["publication_date", "state_scope", "headline", "publisher", "source_tier", "event_id", "source_url"],
            "Organisations": ["stakeholder_name", "stakeholder_type", "stakeholder_role", "state_or_national_scope", "event_id"]}[kind]
    names = {"event_summary": "Summary", "state_scope": "Place", "state": "Place", "state_or_national_scope": "Place", "event_id": "Record"}
    config = {k: names.get(k, k.replace("stakeholder_", "").replace("_", " ").capitalize()) for k in SHOW}
    for k in ("first_reported_date", "publication_date"):
        config[k] = st.column_config.DateColumn("Reported", format="D MMM YYYY")
    config["source_url"] = st.column_config.LinkColumn("Link", display_text="Open")
    st.dataframe(out[SHOW], hide_index=True, width="stretch", height=420, column_config=config)

    section("Directory of organisations", "Government bodies, regulators, independent groups, research centres and startups working on AI.")
    st.download_button("Download the directory", to_csv(organisations()), "india_ai_directory.csv", "text/csv", key="da_directory")
