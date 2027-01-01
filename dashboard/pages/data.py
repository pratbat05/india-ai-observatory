import streamlit as st

from dashboard.components.theme import page
from dashboard.views import download, methodology

page("Data and method", "Take the data with you, and see how it was made and where it falls short.")
VIEWS = {"Download": download, "Method and limits": methodology}
view = st.segmented_control("Show", list(VIEWS), default="Download", key="dm_view", label_visibility="collapsed") or "Download"
VIEWS[view].render()
