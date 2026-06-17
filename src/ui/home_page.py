import streamlit as st

def show_home_page():
    st.title("MustaqbilAI 🧭")
    st.subheader("Your AI-Powered Future Navigator")
    st.write("Navigate your educational and career journey with personalized guidance from multiple AI agents.")
    if st.button("Get Started"):
        st.session_state.stage = "profile"
        st.rerun()
