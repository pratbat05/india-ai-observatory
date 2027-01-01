"""India AI Policy Observatory. Run with: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="India AI Policy Observatory", page_icon=":material/monitoring:", layout="wide")
P = "dashboard/pages/"
st.navigation([
    st.Page(P + "overview.py", title="Overview", default=True),
    st.Page(P + "developments.py", title="Developments"),
    st.Page(P + "compare.py", title="Compare"),
    st.Page(P + "stakeholders.py", title="Who's involved"),
    st.Page(P + "data.py", title="Data and method"),
], position="top").run()
