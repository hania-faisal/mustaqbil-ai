import streamlit as st
from src.ui.components import show_header, show_error

def show_onboarding_page():
    """
    Renders the onboarding page containing the user profile collection form.
    """
    show_header()
    show_error()

    st.markdown("### 📋 Set Up Your Profile")
    st.write("Please provide your details below. This profile will be analyzed by our multi-agent expert board.")

    # Initialize form session state variables safely
    if "form_name" not in st.session_state: st.session_state.form_name = ""
    if "form_age" not in st.session_state: st.session_state.form_age = 22
    if "form_location" not in st.session_state: st.session_state.form_location = ""
    if "form_education" not in st.session_state: st.session_state.form_education = ""
    if "form_current_status" not in st.session_state: st.session_state.form_current_status = ""
    if "form_income_level" not in st.session_state: st.session_state.form_income_level = ""
    if "form_skills" not in st.session_state: st.session_state.form_skills = ""
    if "form_interests" not in st.session_state: st.session_state.form_interests = ""
    if "form_goals" not in st.session_state: st.session_state.form_goals = ""

    # Build Onboarding Form
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name", value=st.session_state.form_name, key="form_name", placeholder="e.g. John Doe")
        age = st.number_input("Age", min_value=1, max_value=120, value=st.session_state.form_age, key="form_age")
        location = st.text_input("Location (City, Country)", value=st.session_state.form_location, key="form_location", placeholder="e.g. Lahore, Pakistan")
        
        education_options = ["", "High School", "Associate Degree", "Bachelor's Degree", "Master's Degree", "Ph.D.", "Other"]
        education = st.selectbox("Education Level", options=education_options, index=education_options.index(st.session_state.form_education) if st.session_state.form_education in education_options else 0, key="form_education")
        
    with col2:
        status_options = ["", "Student", "Employed (Full-time)", "Employed (Part-time)", "Unemployed", "Self-employed / Freelancer", "Intern"]
        current_status = st.selectbox("Current Occupation or Status", options=status_options, index=status_options.index(st.session_state.form_current_status) if st.session_state.form_current_status in status_options else 0, key="form_current_status")
        
        income_options = ["", "No Income", "Under $10,000", "$10,000 - $30,000", "$30,000 - $50,000", "$50,000 - $100,000", "Above $100,000"]
        income_level = st.selectbox("Income Range", options=income_options, index=income_options.index(st.session_state.form_income_level) if st.session_state.form_income_level in income_options else 0, key="form_income_level")
        
        skills = st.text_input("Skills (comma-separated)", value=st.session_state.form_skills, key="form_skills", placeholder="e.g. Python, SQL, Communication")
        interests = st.text_input("Interests (comma-separated)", value=st.session_state.form_interests, key="form_interests", placeholder="e.g. Artificial Intelligence, Data Science, Writing")

    goals = st.text_area("Career Goals & Aspirations", value=st.session_state.form_goals, key="form_goals", placeholder="Describe your short-term and long-term career goals...")

    # Calculate profile completeness
    fields = {
        "Full Name": name.strip(),
        "Age": age,
        "Location": location.strip(),
        "Education Level": education,
        "Current Status": current_status,
        "Income Range": income_level,
        "Skills": skills.strip(),
        "Interests": interests.strip(),
        "Career Goals": goals.strip()
    }
    
    missing_fields = [k for k, v in fields.items() if not v or (isinstance(v, int) and v <= 0)]
    total_fields = len(fields)
    completed_fields = total_fields - len(missing_fields)
    completeness = int((completed_fields / total_fields) * 100)

    # Show completeness indicator
    st.markdown(f"**Profile Completeness: {completeness}%**")
    st.progress(completeness / 100.0)

    # Disable continue button if fields are missing
    if missing_fields:
        st.info(f"Please fill in the remaining fields to proceed: **{', '.join(missing_fields)}**")
        st.button("Continue to Analysis", disabled=True, key="continue_disabled_btn")
    else:
        st.success("All required fields completed! You can now proceed.")
        if st.button("Continue to Analysis", key="continue_enabled_btn"):
            # Prepare profile dictionary
            skills_list = [s.strip() for s in skills.split(",") if s.strip()]
            interests_list = [i.strip() for i in interests.split(",") if i.strip()]
            
            st.session_state.profile = {
                "name": name.strip(),
                "age": int(age),
                "location": location.strip(),
                "education": education.strip(),
                "income_level": income_level.strip(),
                "current_status": current_status.strip(),
                "skills": skills_list,
                "interests": interests_list,
                "goals": goals.strip()
            }
            # Route to analysis
            st.session_state.stage = "analysis"
            st.rerun()
