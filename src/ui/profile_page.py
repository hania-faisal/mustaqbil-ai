import streamlit as st
from src.models.citizen_profile import CitizenProfile

def show_profile_page():
    st.title("Citizen Profile")
    st.write("Please fill in your details to help us personalize your future roadmap.")

    with st.form("profile_form"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1, max_value=120, value=25)
        location = st.text_input("Location")
        education_level = st.text_input("Education Level")
        occupation = st.text_input("Current Occupation")
        interests = st.text_area("Interests (comma separated)")
        goals = st.text_area("Long-term Goals")
        
        submitted = st.form_submit_button("Submit & Analyze")
        if submitted:
            profile = CitizenProfile(
                name=name,
                age=age,
                location=location,
                education_level=education_level,
                occupation=occupation,
                interests=interests,
                goals=goals
            )
            st.session_state.profile = profile
            st.session_state.stage = "analysis"
            st.rerun()
