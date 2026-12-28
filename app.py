from pathlib import Path

import streamlit as st

import landing
import tools
import ui

st.set_page_config(
    page_title="Vector Lab Linear Engineering",
    page_icon=":material/function:",
    layout="wide",
)
ui.inject()

pages = [
    st.Page(landing.render_home, title="Home", icon=":material/home:", url_path="home", default=True),
    st.Page(tools.page_vectors, title="Vector Operations", icon=":material/call_made:", url_path="vector-operations"),
    st.Page(tools.page_transform, title="Geometric Transformations", icon=":material/transform:",
            url_path="geometric-transformations"),
]
st.navigation(pages, position="top").run()
pdf = Path(__file__).parent / "docs" / "VectorLab-User-Guide.pdf"
st.sidebar.download_button("Download User Guide (PDF)", pdf.read_bytes(), "VectorLab-User-Guide.pdf", "application/pdf", icon=":material/download:")
