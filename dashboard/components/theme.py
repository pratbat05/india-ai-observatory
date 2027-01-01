"""Colours, page CSS and the shared Plotly look."""
import plotly.graph_objects as go
import streamlit as st

INK, SOFT, RULE, PAPER = "#1d2320", "#56625c", "#d5ddd6", "#f8f9f5"
GREEN, AMBER = "#4b6656", "#a8571c"
RAMP = ["#cfdfd3", "#93b29e", "#5e7d6a", "#1c3a2c"]  # one hue, light to dark, for ordered stages
SERIF = "Libre Baskerville, Georgia, serif"
FONT = "Source Sans, Source Sans Pro, Helvetica Neue, Arial, sans-serif"

CSS = f"""<style>
.block-container {{max-width:1240px;padding-top:5.2rem;padding-bottom:5rem}}
[data-testid="stHeader"] {{background:#fff;height:3.6rem;border-bottom:1px solid {RULE}}}
[data-testid="stHeader"] a {{background:transparent!important;border-radius:0!important}}
[data-testid="stHeader"] a span, [data-testid="stHeader"] button, [data-testid="stHeader"] button span {{color:{INK}!important;font-size:1rem}}
[data-testid="stHeader"] a[aria-current="page"] {{box-shadow:inset 0 -3px 0 {GREEN}}}
[data-testid="stHeader"] a[aria-current="page"] span {{color:{GREEN}!important;font-weight:600}}
h1.front {{font-size:2.15rem!important;margin:0;padding:0 0 .2rem!important}}
.strip {{display:flex;gap:2px;height:1.15rem;width:100%}} .strip.tall {{height:1.7rem;margin:.5rem 0 .2rem}}
.strip i {{font-style:normal;font-size:.8rem;display:flex;align-items:center;justify-content:center;min-width:4px;overflow:hidden}}
.orgs {{display:grid;grid-template-columns:repeat(3,1fr);gap:0 2rem}} .orgs>div {{border-top:1px solid {RULE};padding:.6rem 0 .7rem;line-height:1.4}}
.orgs a {{color:{GREEN};font-weight:600}} .orgs span {{color:{SOFT};font-size:.88rem;display:block}}
.hl {{margin:-.75rem 0 0;padding:0 0 .5rem;border-bottom:1px solid {RULE};line-height:1.35;font-size:.95rem}} .hl a {{color:{GREEN};white-space:nowrap}}
[class*="st-key-ov_go_"] button {{padding:0!important;min-height:1.6rem}} [class*="st-key-ov_go_"] button p {{font-weight:600;font-size:1.02rem}}
.grp {{font-weight:600;border-top:2px solid {INK};padding:.5rem 0 0;margin:0 0 .5rem}} .grp span, .org span {{color:{SOFT};font-weight:400;font-size:.88rem}}
.org {{margin:0 0 .55rem;line-height:1.35}} .org a {{color:{GREEN}}}
.big {{display:flex;gap:2.2rem;margin:.5rem 0 .2rem}} .big b {{display:block;font-size:1.7rem;line-height:1.15;font-variant-numeric:tabular-nums}} .big span {{font-size:.9rem;color:{SOFT}}}
h1, h2 {{font-family:{SERIF}!important;font-weight:400!important}}
h1 {{font-size:2.15rem!important;letter-spacing:-.01em;line-height:1.25!important;padding-bottom:.2rem!important}}
h2 {{font-size:1.32rem!important;padding-top:1.9rem!important;padding-bottom:0!important}}
h3 {{font-size:1.05rem!important;padding-bottom:0!important}}
.lede {{font-size:1.1rem;max-width:70ch;margin:0 0 .3rem;line-height:1.5}}
.note {{color:{SOFT};font-size:.94rem;max-width:80ch;margin:0 0 .4rem;line-height:1.45}}
.kpis {{display:grid;grid-template-columns:repeat(6,1fr);border-top:2px solid {INK};border-bottom:1px solid {RULE};margin:.8rem 0 .4rem}}
.kpis div {{padding:.65rem .9rem .75rem 0}}
.kpis b {{display:block;font-size:1.85rem;line-height:1.15;font-weight:600;font-variant-numeric:tabular-nums}}
.kpis span {{font-size:.88rem;color:{SOFT};line-height:1.25;display:block}}
.ev {{padding:.15rem 0 .1rem}}
.ev .t {{font-size:1.05rem;font-weight:600;line-height:1.35;margin:0}}
.ev .m {{color:{SOFT};font-size:.9rem;margin:.18rem 0 0;line-height:1.45}}
.ev .m a,.src a {{color:{GREEN}}}
.tag {{white-space:nowrap}}
.warn {{color:{AMBER};font-weight:600}} .ok {{color:{GREEN};font-weight:600}}
.insight {{border-top:1px solid {RULE};padding:.7rem 0;margin:0;line-height:1.45;max-width:80ch}}
.facts {{display:grid;grid-template-columns:11rem 1fr;gap:.35rem 1rem;font-size:.97rem;margin:.4rem 0!important;padding:0!important}}
.facts dt {{color:{SOFT}}} .facts dd {{margin:0}}
.quote {{border-top:1px solid {RULE};border-bottom:1px solid {RULE};padding:.6rem 0;margin:.5rem 0;line-height:1.5}}
.key {{display:flex;flex-wrap:wrap;gap:.2rem 1.1rem;font-size:.92rem;margin:.2rem 0 0}}
.key i {{display:inline-block;width:.75rem;height:.75rem;margin-right:.4rem}}
.step {{display:grid;grid-template-columns:6.5rem 8.5rem 1fr;gap:.9rem;border-top:1px solid {RULE};padding:.55rem 0;line-height:1.4}}
.step span {{color:{SOFT}}}
hr {{margin:.55rem 0!important;border-color:{RULE}!important}}
@media (max-width:1100px) {{[data-testid="stHorizontalBlock"]:has(.js-plotly-plot) {{flex-wrap:wrap}}
[data-testid="stHorizontalBlock"]:has(.js-plotly-plot)>[data-testid="stColumn"] {{min-width:100%}}}}
@media (max-width:900px) {{.orgs {{grid-template-columns:1fr}} .kpis {{grid-template-columns:repeat(3,1fr)}} .step {{grid-template-columns:5rem 1fr}} .step p {{grid-column:1/-1}}}}
@media (max-width:560px) {{.big {{gap:1.1rem}} .kpis {{grid-template-columns:repeat(2,1fr)}} .facts {{grid-template-columns:1fr;gap:0}} .facts dd {{margin-bottom:.5rem}}}}
</style>"""


def page(title, lede):
    st.html(CSS)
    st.title(title, anchor=False)
    st.html(f'<p class="lede">{lede}</p>')


def note(text):
    st.html(f'<p class="note">{text}</p>')


def section(title, note=""):
    st.header(title, anchor=False)
    if note:
        st.html(f'<p class="note">{note}</p>')


def layout(fig: go.Figure, height=320, **kw):
    fig.update_layout(height=height, margin=dict(l=4, r=12, t=10, b=4), paper_bgcolor=PAPER, plot_bgcolor=PAPER,
                      font=dict(family=FONT, size=14, color=INK), bargap=.32, showlegend=False,
                      hoverlabel=dict(bgcolor="#fff", bordercolor=RULE, font=dict(family=FONT, size=14, color=INK)),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None, traceorder="normal"))
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=RULE, tickfont_color=SOFT, title_font_color=SOFT, fixedrange=True, automargin=True)
    fig.update_yaxes(showgrid=False, zeroline=False, fixedrange=True, title_font_color=SOFT, automargin=True)
    return fig.update_layout(**kw)


def plot(fig, key, **kw):
    return st.plotly_chart(fig, width="stretch", key=key, theme=None, config={"displayModeBar": False}, **kw)
