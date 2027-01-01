import streamlit as st

from dashboard.components.theme import page
from dashboard.views import domains, states, timeline

page("Compare", "Put two states side by side, follow one theme, or see how the year unfolded.")
VIEWS = {"States": states, "Themes": domains, "Timeline": timeline}
view = st.segmented_control("Compare by", list(VIEWS), default="States", key="cm_view", label_visibility="collapsed") or "States"
VIEWS[view].render()
