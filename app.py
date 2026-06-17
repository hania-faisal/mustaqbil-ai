import streamlit as st
from src.ui.home_page import show_home_page
from src.ui.onboarding_page import show_onboarding_page
from src.ui.analysis_page import show_analysis_page
from src.ui.roadmap_page import show_roadmap_page

st.set_page_config(
    page_title="MustaqbilAI",
    page_icon="🧭",
    layout="centered"
)

# Initialize Streamlit session state values
if "stage" not in st.session_state:
    st.session_state.stage = "home"
if "profile" not in st.session_state:
    st.session_state.profile = None
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "recommendations" not in st.session_state:
    st.session_state.recommendations = []
if "roadmap" not in st.session_state:
    st.session_state.roadmap = None
if "error" not in st.session_state:
    st.session_state.error = None

# Routing based on stage
if st.session_state.stage == "home":
    show_home_page()
elif st.session_state.stage == "profile":
    show_onboarding_page()
elif st.session_state.stage == "analysis":
    show_analysis_page()
elif st.session_state.stage in ["roadmap", "results"]:
    show_roadmap_page()
