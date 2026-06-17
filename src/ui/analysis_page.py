import streamlit as st
import time
from src.ui.components import show_header, show_error
from src.agents.mustaqbil_agent import run_future_navigator

def show_analysis_page():
    """
    Renders the analysis page, runs the multi-agent workflow automatically,
    updates the loading timeline, and routes to results or handles errors.
    """
    show_header()
    show_error()

    st.markdown("### 🤖 Advisory Board Analysis in Progress...")
    st.write("Our specialized AI agents are collaborating to map out your career roadmap and find the best opportunities.")

    # Placeholders for status text and the timeline
    status_placeholder = st.empty()
    progress_placeholder = st.empty()

    agents_list = [
        "Citizen Analyst",
        "Opportunity Hunter",
        "Career Strategist",
        "Risk & Gap Analyzer",
        "Future Self Agent",
        "Action Planner"
    ]
    
    status_messages = {
        "Citizen Analyst": "Citizen Analyst is understanding the user's profile...",
        "Opportunity Hunter": "Opportunity Hunter is searching for scholarships and programs...",
        "Career Strategist": "Career Strategist is building a roadmap...",
        "Risk & Gap Analyzer": "Risk Analyzer is identifying gaps...",
        "Future Self Agent": "Future Self Agent is generating scenarios...",
        "Action Planner": "Action Planner is creating an execution plan..."
    }

    def render_timeline(active_agent=None, completed=[]):
        html = "<div style='margin-bottom: 20px; font-family: monospace; font-size: 1.1em;'>"
        for agent in agents_list:
            if agent in completed:
                status_icon = "✅"
                color = "#16A34A"  # Green
            elif agent == active_agent:
                status_icon = "⏳"
                color = "#2563EB"  # Blue
            else:
                status_icon = "⚪"
                color = "#6B7280"  # Grey
            html += f"<div style='color: {color}; margin-bottom: 8px; font-size: 1.15em;'>{status_icon} <b>{agent}</b></div>"
        html += "</div>"
        progress_placeholder.markdown(html, unsafe_allow_html=True)

    # Initial render: all pending
    render_timeline()

    # Callback function called by run_future_navigator
    def ui_progress_callback(agent_name):
        msg = status_messages.get(agent_name, f"Executing {agent_name}...")
        status_placeholder.info(f"**Current Task:** {msg}")
        
        idx = agents_list.index(agent_name)
        completed = agents_list[:idx]
        
        render_timeline(active_agent=agent_name, completed=completed)
        time.sleep(0.5)

    # Trigger analysis automatically
    if "triggered" not in st.session_state:
        st.session_state.triggered = True
        
        with st.spinner("Orchestrating agents and compiling data..."):
            try:
                # Execute the workflow
                report = run_future_navigator(st.session_state.profile, progress_callback=ui_progress_callback)
                
                # Mark all completed
                render_timeline(completed=agents_list)
                status_placeholder.success("Workflow completed successfully! Redirecting to report...")
                time.sleep(1.0)
                
                # Save to session state
                st.session_state.analysis = report
                st.session_state.report = report
                st.session_state.stage = "results"
                
                # Clean up trigger state
                if "triggered" in st.session_state:
                    del st.session_state.triggered
                    
                st.rerun()
                
            except Exception as e:
                # Handle failure gracefully without losing profile
                st.session_state.error = f"Workflow failed: {str(e)}"
                st.session_state.stage = "onboarding"
                
                if "triggered" in st.session_state:
                    del st.session_state.triggered
                    
                st.rerun()
