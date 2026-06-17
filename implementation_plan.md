# Multi-Agent Workflow Implementation Plan

We will build the multi-agent workflow in `src/agents/mustaqbil_agent.py` and configure the Streamlit application to correctly integrate and display it.

## User Review Required

> [!IMPORTANT]
> - The multi-agent workflow runs through a sequence of 6 agents: Citizen Analyst, Opportunity Hunter, Career Strategist, Risk & Gap Analyzer, Future Self Agent, Action Planner.
> - An agent execution loop will be implemented. Each agent run can execute retrieval tools (e.g. `scheme_search`, `scholarship_search`, `career_search`) using OpenAI function calling.
> - The global iteration limit is set to 20. Each LLM call (and subsequent tool call response) counts as one iteration. If it exceeds 20, a `RuntimeError` is raised.

## Open Questions

None at this stage. The requirements are clear.

## Proposed Changes

### Multi-Agent Backend

#### [MODIFY] [mustaqbil_agent.py](file:///c:/Users/hania/.gemini/antigravity/scratch/mustaqbil_ai/src/agents/mustaqbil_agent.py)

We will modify `run_future_navigator` to:
1. Validate all required user profile fields: `name`, `age`, `location`, `education`, `income_level`, `current_status`, `skills`, `interests`, `goals`.
2. Implement a unified agent loop with a maximum iteration limit of 20:
   - For each agent in the sequence:
     - Initialize message list with the agent's system prompt and the user profile, along with outputs of previous agents stored in shared memory.
     - Call the LLM with `tools=TOOL_DEFINITIONS`.
     - Handle tool calls (retrieval / RAG) in a loop, calling `execute_tool` from `src.tools.tool_registry`.
     - Log all agent execution, retrieval operations, tool calls, and final report compilation.
     - Catch tool execution errors, log them, and continue execution.
     - Once the agent finishes, parse the output as JSON and store it in shared memory.
3. Calculate a final Career Readiness Score (0-100) considering: Skills, Education, Experience, Certifications, Portfolio, Networking, Goal Alignment.
4. Compile the outputs into a final report structured as:
   ```json
   {
     "user_profile_summary": {},
     "career_readiness_score": {},
     "opportunity_report": {},
     "career_roadmap": {},
     "gap_analysis": {},
     "future_projection": {},
     "action_plan": {}
   }
   ```
5. Ensure only structured JSON is returned.

### User Interface / Integration

#### [MODIFY] [app.py](file:///c:/Users/hania/.gemini/antigravity/scratch/mustaqbil_ai/app.py)
- Update routing logic to support the `"results"` stage (or `"roadmap"`) correctly so that after analysis completes, the user is redirected to a results/roadmap visualization page.
- Ensure onboarding page collects all 9 required fields and is correctly routed.

#### [MODIFY] [roadmap_page.py](file:///c:/Users/hania/.gemini/antigravity/scratch/mustaqbil_ai/src/ui/roadmap_page.py)
- Create a beautiful, premium visual interface displaying the multi-agent final report.
- Visualize the Career Readiness Score, the career roadmap (divided into stages), opportunities found, identified risk & gaps (categorized by severity), future projections (three scenarios: A, B, C), and the action plan.

## Verification Plan

### Automated/Manual Verification
- Run the Streamlit application using `streamlit run app.py` and access it through the browser.
- Fill out the onboarding form and verify all fields validate successfully.
- Observe the collaborative multi-agent workflow execute in sequence.
- Check stdout console logs to ensure agent execution, tool calls, and RAG retrieval are clearly logged.
- Verify the final visual output displays the comprehensive report.
