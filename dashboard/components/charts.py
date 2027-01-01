"""Every chart. Each takes events and returns a Plotly figure, including for empty data."""
import pandas as pd
import plotly.graph_objects as go

from pipeline.classify import DOMAINS
from pipeline.config import SETTINGS

from .data import PHASES, PLACES, featured, outlines
from .theme import AMBER, GREEN, INK, PAPER, RAMP, RULE, SOFT, layout

MAP_IDS = {v["map_id"]: k for k, v in SETTINGS["states"].items() if v.get("map_id")}
# Where a name goes when it does not fit inside its state: offset from the count, in map units. None means hover only.
BESIDE = {"Kerala": (-46, -4), "Goa": (-28, 2), "West Bengal": (46, -14), "Punjab": (-46, 6), "Haryana": None, "Delhi": None, "Himachal Pradesh": None,
          "Uttarakhand": None, "Chandigarh": None, "Puducherry": None, "Andhra Pradesh": (78, -26), "Tamil Nadu": (72, -6), "Odisha": (70, -22),
          "Maharashtra": (-98, 6), "Karnataka": (-84, -22), "Chhattisgarh": None}
NUDGE = {"Telangana": (2, -18), "Odisha": (-4, 2), "Gujarat": (4, -4), "Maharashtra": (-22, 4), "Karnataka": (-6, 0), "Andhra Pradesh": (-22, -14), "Uttar Pradesh": (0, -8),
         "Jammu and Kashmir": (-6, -20), "West Bengal": (2, -22), "Assam": (-6, 2), "Madhya Pradesh": (-4, -9), "Kerala": (2, 0)}
TINY = {"Puducherry", "Chandigarh"}  # too small to hold a number
BANDS = [(1, "1 to 3"), (4, "4 to 9"), (10, "10 to 19"), (20, "20 to 34"), (35, "35 or more")]
SCALE = ["#e2ebe3", "#c3d6c9", "#93b29e", "#5e7d6a", "#1c3a2c"]
PHASE_COLOURS = dict(zip(PHASES, RAMP + [AMBER]))
SHORT = {"Technical AI governance": "AI governance", "AI safety and security": "Safety and security",
         "AI evaluation and assurance": "Evaluation", "AI development and infrastructure": "Infrastructure",
         "Economic impacts": "Economic impacts", "Psycho-social impacts": "Psycho-social impacts",
         "AI policy and institutional capacity": "Policy and institutions", "AI talent and research ecosystem": "Talent and research"}


def _empty(height):
    return layout(go.Figure(), height, xaxis_visible=False, yaxis_visible=False,
                  annotations=[dict(text="No records match these filters", showarrow=False, font_color=SOFT)])


def shade(n):
    return SCALE[sum(n >= low for low, _ in BANDS) - 1] if n else "#eff1ec"


def map_key():
    return '<p class="key">' + "".join(f'<span><i style="background:{c}"></i>{t}</span>' for c, (_, t) in zip(SCALE, BANDS)) + "</p>"


def _middle(rings):
    """Centre of a state's largest outline, by area."""
    def area(r):
        return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2
    r = max(rings, key=lambda r: abs(area(r)))
    a = area(r)
    pairs = list(zip(r, r[1:] + r[:1]))
    return (sum((p[0] + q[0]) * (p[0] * q[1] - q[0] * p[1]) for p, q in pairs) / (6 * a),
            sum((p[1] + q[1]) * (p[0] * q[1] - q[0] * p[1]) for p, q in pairs) / (6 * a), abs(a))


def india_map(ev, chosen=None, height=560):
    """Every state shaded by number of developments. The counts are the click targets; hovering gives the name."""
    counts = ev["state"].value_counts()
    fig, spots = go.Figure(), []
    for loc in outlines():
        name = MAP_IDS.get(loc["id"])
        n = int(counts.get(name, 0)) if name else 0
        xs, ys = [], []
        for ring in loc["rings"]:
            xs += [p[0] for p in ring] + [None]
            ys += [p[1] for p in ring] + [None]
        picked = name and name == chosen
        fig.add_scatter(x=xs, y=ys, mode="lines", fill="toself", hoverinfo="skip", fillcolor=shade(n),
                        line=dict(color=INK if picked else "#fff" if n else "#d2ddd4", width=2.4 if picked else .8))
        if n:
            x, y, size = _middle(loc["rings"])
            dx, dy = NUDGE.get(name, (0, 0))
            spots.append((name, x + dx, y + dy, n, size, shade(n) in SCALE[3:]))
    names = [(s, BESIDE.get(s[0], "inside")) for s in spots if s[4] > 1900 or s[0] in BESIDE]
    for s, where in names:
        if where:
            dx, dy = (0, 11) if where == "inside" else where
            fig.add_annotation(x=s[1] + dx, y=s[2] + dy, text=s[0].replace(" ", "<br>") if where != "inside" else s[0],
                               showarrow=False, font=dict(size=10 if s[0] in ("Telangana", "Uttar Pradesh", "Madhya Pradesh") else 11, color="#fff" if s[5] and where == "inside" else INK), yanchor="bottom" if where == "inside" else "middle")
    fig.add_scatter(x=[s[1] for s in spots], y=[s[2] for s in spots], mode="markers+text", text=["" if s[0] in TINY else f"<b>{s[3]}</b>" for s in spots],
                    marker=dict(size=[36 if s[4] > 1900 else 15 for s in spots], color="rgba(0,0,0,0.004)"), customdata=[s[0] for s in spots], hovertext=[f"{s[0]}: {s[3]}" for s in spots],
                    textfont=dict(size=[15 if s[4] > 1900 else 11 for s in spots], color=["#fff" if s[5] else INK for s in spots]),
                    hovertemplate="%{hovertext}<extra></extra>",
                    selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)))
    layout(fig, height, clickmode="event+select", dragmode=False, margin=dict(l=0, r=0, t=0, b=0))
    fig.update_xaxes(visible=False)
    return fig.update_yaxes(visible=False, scaleanchor="x")


def trend(dates, unit, freq="M", height=270):
    """Counts per month or week for a series of dates."""
    dates = pd.Series(dates).dropna()
    if dates.empty:
        return _empty(height)
    if freq == "M":
        x = pd.date_range("2026-01-01", "2026-12-01", freq="MS")
        y = dates.dt.to_period("M").dt.to_timestamp().value_counts().reindex(x, fill_value=0)
        hover, width = "%{x|%B}: %{y} " + unit, None
    else:
        y = dates.dt.to_period("W").dt.start_time.value_counts().sort_index()
        y = y.reindex(pd.date_range("2025-12-29", "2026-12-28", freq="7D"), fill_value=0)
        hover, width = "Week of %{x|%d %b}: %{y} " + unit, None
    fig = go.Figure(go.Bar(x=y.index, y=y.values, marker_color=GREEN, width=width, hovertemplate=hover + "<extra></extra>"))
    if freq == "M":
        fig.update_traces(text=y.values, textposition="outside", cliponaxis=False)
    layout(fig, height)
    fig.update_xaxes(tickformat="%b", dtick="M1")
    return fig.update_yaxes(visible=freq != "M", showgrid=True, gridcolor=RULE)


def bars(series, height=None, colour=GREEN, unit="developments"):
    """Horizontal bars, largest first, labelled directly."""
    s = series[series > 0].sort_values()
    if s.empty:
        return _empty(200)
    fig = go.Figure(go.Bar(x=s.values, y=[str(i) for i in s.index], orientation="h", marker_color=colour, text=s.values,
                           textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x} " + unit + "<extra></extra>"))
    layout(fig, height or 34 * len(s) + 30)
    fig.update_layout(clickmode="event+select", dragmode=False)
    fig.update_traces(selected_marker_opacity=1, unselected_marker_opacity=.35)
    fig.update_xaxes(visible=False)
    return fig.update_yaxes(ticksuffix="  ")


def domains(ev, secondary=False):
    s = ev["primary_domain"].value_counts()
    if secondary:
        s = s.add(ev["secondary_domains"].explode().value_counts(), fill_value=0).astype(int)
    return bars(s.reindex(DOMAINS.values(), fill_value=0).rename(SHORT))


def legend(ev):
    """Stage key as HTML, which wraps on narrow screens without covering the chart."""
    present = set(ev["phase"])
    return '<p class="key">' + "".join(f'<span><i style="background:{c}"></i>{p}</span>' for p, c in PHASE_COLOURS.items() if p in present) + "</p>"


def strip(ev, tall=False):
    """One place's stages as a single bar, drawn in HTML so a list of them stays light."""
    counts = ev["phase"].value_counts()
    parts = [(p, c, counts[p]) for p, c in PHASE_COLOURS.items() if counts.get(p)]
    label = ", ".join(f"{p}: {n}" for p, _, n in parts)
    return f'<div class="strip{" tall" if tall else ""}" role="img" aria-label="{label}" title="{label}">' + "".join(
        f'<i style="flex:{n};background:{c};color:{INK if c in RAMP[:2] else "#fff"}">{n if n > 1 else ""}</i>' for _, c, n in parts) + "</div>"


def phases(ev, by="state", order=None, height=None):
    """How far developments have got, as counts stacked by phase."""
    if ev.empty:
        return _empty(260)
    table = pd.crosstab(ev[by], ev["phase"]).reindex(columns=list(PHASES), fill_value=0)
    table = table.reindex([o for o in (order or table.index) if o in table.index][::-1])
    fig = go.Figure()
    for phase, colour in PHASE_COLOURS.items():
        v = table[phase]
        if v.sum():
            fig.add_bar(y=[SHORT.get(i, i) for i in table.index], x=v, name=phase, orientation="h",
                        marker=dict(color=colour, line=dict(color=PAPER, width=2)),
                        text=[n if n > 1 else "" for n in v], textposition="inside", insidetextanchor="middle", textangle=0,
                        textfont_color=INK if colour in RAMP[:2] else "#fff",
                        hovertemplate=f"%{{y}}<br>{phase}: %{{x}}<extra></extra>")
    layout(fig, height or 42 * len(table) + 20, barmode="stack")
    fig.update_xaxes(visible=False)
    return fig.update_yaxes(ticksuffix="  ")


def heat(ev):
    """Place by domain, primary domain only, for places with enough records."""
    rows = featured(ev)
    if not rows:
        return _empty(300)
    t = pd.crosstab(ev["state"], ev["primary_domain"]).reindex(index=rows, columns=list(DOMAINS.values()), fill_value=0)
    top = t.values.max()
    fig = go.Figure(go.Heatmap(z=t.values, x=[SHORT[c].replace(" and ", " and<br>") for c in t.columns], y=[i + "  " for i in t.index],
                               xgap=3, ygap=3, showscale=False, zmin=0, hovertemplate="%{y}, %{x}: %{z}<extra></extra>",
                               colorscale=[[0, "#f1f3ee"], [.01, SCALE[0]], [.4, SCALE[2]], [1, SCALE[4]]]))
    for i, row in enumerate(t.values):
        for j, n in enumerate(row):
            if n:
                fig.add_annotation(x=j, y=i, text=str(n), showarrow=False, font=dict(color="#fff" if n / top > .35 else INK, size=14))
    layout(fig, 32 * len(rows) + 60)
    fig.update_xaxes(side="top", showline=False, tickfont_color=INK, ticks="")
    return fig.update_yaxes(autorange="reversed", ticks="")


def lanes(ev):
    """One dot per development, in a lane per place. Size is the significance category."""
    if ev.empty:
        return _empty(300)
    few = "All other places"
    main = [p for p in PLACES if p in featured(ev)]
    lane = ev["state"].where(ev["state"].isin(main), few)
    order = (main + [few] if (lane == few).any() else main)[::-1]
    fig, size = go.Figure(), {"Low": 8, "Medium": 12, "High": 18}
    for phase, colour in PHASE_COLOURS.items():
        d = ev[ev["phase"] == phase]
        if d.empty:
            continue
        jitter = d.groupby([lane[d.index], "first_reported_date"]).cumcount() * .16
        fig.add_scatter(x=d["first_reported_date"], y=[order.index(s) for s in lane[d.index]] + jitter.values, mode="markers", name=phase,
                        marker=dict(size=d["significance_category"].map(size), color=colour, opacity=.9, line=dict(color=PAPER, width=1.5)),
                        customdata=list(zip(d["event_summary"].str.wrap(58).str.replace("\n", "<br>"), d["implementation_stage"], d["state"])),
                        hovertemplate="%{x|%d %b %Y}, %{customdata[2]}<br>%{customdata[0]}<br>%{customdata[1]}<extra></extra>")
    layout(fig, 38 * len(order) + 60)
    fig.update_xaxes(tickformat="%b", dtick="M1", range=["2025-12-25", "2027-01-07"])
    return fig.update_yaxes(tickvals=list(range(len(order))), ticktext=[p + "  " for p in order], range=[-.5, len(order) - .2],
                            showgrid=True, gridcolor=RULE)


def tiers(ev):
    names = {"E1": "E1 official document", "E2": "E2 official announcement", "E3": "E3 independent reporting", "E4": "E4 weak or preliminary"}
    s = ev["evidence_confidence"].value_counts().reindex(names, fill_value=0)[::-1]
    fig = go.Figure(go.Bar(x=s.values, y=[names[i] + "  " for i in s.index], orientation="h", text=s.values, textposition="outside",
                           marker_color=[AMBER, RAMP[1], RAMP[3], RAMP[3]], cliponaxis=False, hovertemplate="%{y}: %{x}<extra></extra>"))
    layout(fig, 180)
    return fig.update_xaxes(visible=False)
