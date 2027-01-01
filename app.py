"""India AI Policy Observatory. Run with: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="India AI Policy Observatory", page_icon=":material/monitoring:", layout="wide")
P = "dashboard/pages/"
st.navigation([
    st.Page(P + "overview.py", title="Overview", default=True),
    st.Page(P + "developments.py", title="Developments"),
    st.Page(P + "states.py", title="Compare states"),
    st.Page(P + "domains.py", title="Domains"),
    st.Page(P + "stakeholders.py", title="Institutions"),
    st.Page(P + "timeline.py", title="Timeline"),
    st.Page(P + "data.py", title="Download"),
    st.Page(P + "methodology.py", title="Method"),
], position="top").run()
