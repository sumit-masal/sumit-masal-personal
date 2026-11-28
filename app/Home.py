
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Pop Culture Pulse",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Application header
st.title("📡 Pop Culture Pulse")
st.caption("The internet's reaction to entertainment's biggest moments.")

st.divider()

# Introduction
st.subheader("Explore what's capturing the internet's attention")

st.write(
    """
    Pop Culture Pulse tracks and compares public attention around
    movies, games, and entertainment releases using multiple data sources.

    Explore audience interest, media coverage, and community discussions
    through one interactive platform.
    """
)

# Initial dashboard placeholders
st.subheader("Today's Pulse")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Titles Tracked",
        value="2",
        help="Initial featured titles",
    )

with col2:
    st.metric(
        label="Data Sources",
        value="3",
        help="Planned sources: Wikipedia, GDELT and TMDB",
    )

with col3:
    st.metric(
        label="Latest Data",
        value="Not connected",
        help="Live ingestion is not implemented yet",
    )

st.divider()

# Featured comparison
st.subheader("Featured Showdown")

left, right = st.columns(2)

with left:
    st.markdown("### 🏜️ Dune: Part Three")
    st.write("Explore interest surrounding the next chapter of Dune.")

with right:
    st.markdown("### 🦸 Avengers: Doomsday")
    st.write("Explore attention around Marvel's upcoming ensemble film.")

st.info(
    "This is the initial application shell. "
    "Metrics and data sources will become dynamic as we build the pipeline."
)

st.caption("Pop Culture Pulse | Built as an open-source data engineering project")
