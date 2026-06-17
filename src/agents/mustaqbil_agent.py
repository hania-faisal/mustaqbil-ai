import json
import re
from datetime import datetime
from openai import OpenAI
from src.config.settings import OPENAI_API_KEY, MODEL_NAME
from src.tools.tool_registry import TOOL_DEFINITIONS, execute_tool

def execute_agent(
    agent_name: str,
    system_prompt: str,
    user_prompt: str,
    state: dict,
    progress_callback=None
) -> dict:
    """
    Executes a single agent step with a loop to support tool execution.
    Each OpenAI completion call (including those for tools) increments the state's global iteration count.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    print(f"[{datetime.now().isoformat()}] Agent execution: Starting Agent '{agent_name}'")
    if progress_callback:
        try:
            progress_callback(agent_name)
        except Exception:
            pass

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    max_iterations = 20
    
    while True:
        state["iterations"] += 1
        if state["iterations"] > max_iterations:
            raise RuntimeError(f"Workflow exceeded maximum iteration limit of {max_iterations}.")
        
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOL_DEFINITIONS,
                temperature=0.2
            )
        except Exception as e:
            raise RuntimeError(f"OpenAI API call failed during agent '{agent_name}' execution: {e}") from e
            
        message = response.choices[0].message
        
        # Check if the model wants to call tools
        if message.tool_calls:
            messages.append(message)
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                
                try:
                    tool_args = json.loads(tool_call.function.arguments)
                except Exception as e:
                    print(f"[{datetime.now().isoformat()}] Error parsing tool arguments: {e}")
                    tool_args = {}
                
                print(f"[{datetime.now().isoformat()}] Tool call: Agent '{agent_name}' calling tool '{tool_name}' with arguments: {tool_args}")
                print(f"[{datetime.now().isoformat()}] Retrieval operation: Accessing RAG knowledge base via '{tool_name}'...")
                
                try:
                    result_str = execute_tool(tool_name, tool_args)
                    print(f"[{datetime.now().isoformat()}] Retrieval operation: Successfully retrieved results from '{tool_name}'.")
                except Exception as e:
                    error_msg = f"Retrieval operation failed for tool '{tool_name}': {e}"
                    print(f"[{datetime.now().isoformat()}] Error: {error_msg}")
                    result_str = json.dumps({"error": error_msg})
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": result_str
                })
            continue
        
        # Parse final direct content
        content = message.content or ""
        cleaned = content.strip()
        
        match = re.search(r"(\{.*\}|\[.*\])", cleaned, re.DOTALL)
        if match:
            cleaned = match.group(1).strip()
        elif cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\n", "", cleaned)
            cleaned = re.sub(r"\n```$", "", cleaned)
            cleaned = cleaned.strip()
            
        try:
            output_dict = json.loads(cleaned)
            print(f"[{datetime.now().isoformat()}] Agent execution: Agent '{agent_name}' completed successfully.")
            return output_dict
        except Exception as e:
            raise ValueError(
                f"Failed to parse JSON response from agent '{agent_name}'.\n"
                f"Error: {e}\n"
                f"Raw content:\n{content}"
            ) from e


def run_future_navigator(user_profile: dict, progress_callback=None) -> dict:
    """
    Validates user profile and runs the 6-agent sequential workflow.
    """
    # 1. Validation
    required_fields = [
        "name", "age", "location", "education", "income_level",
        "current_status", "skills", "interests", "goals"
    ]
    
    # Handle Pydantic models or dicts
    if hasattr(user_profile, "model_dump"):
        profile_dict = user_profile.model_dump()
    elif hasattr(user_profile, "dict"):
        profile_dict = user_profile.dict()
    elif isinstance(user_profile, dict):
        profile_dict = user_profile
    else:
        raise ValueError("user_profile must be a dictionary or a Pydantic model.")

    for field in required_fields:
        if field not in profile_dict or profile_dict[field] is None:
            raise ValueError(f"Required field '{field}' is missing from user profile.")

    # Shared state
    state = {
        "iterations": 0,
        "shared_memory": {
            "user_profile": profile_dict
        }
    }
    
    print(f"[{datetime.now().isoformat()}] Starting Future Navigator workflow for {profile_dict['name']}...")
    
    # 1. Citizen Analyst
    citizen_system = (
        "You are the Citizen Analyst Agent.\n"
        "Analyze the user's profile and build a structured understanding of the person.\n"
        "Identify strengths, weaknesses, educational background, career interests, current resources, barriers to success, and growth opportunities.\n"
        "You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "profile_summary": "string",\n'
        '  "strengths": ["string"],\n'
        '  "challenges": ["string"],\n'
        '  "opportunities": ["string"],\n'
        '  "recommended_focus_areas": ["string"]\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    citizen_user = f"User Profile:\n{json.dumps(profile_dict, indent=2)}"
    
    citizen_output = execute_agent("Citizen Analyst", citizen_system, citizen_user, state, progress_callback)
    state["shared_memory"]["citizen_analyst"] = citizen_output
    
    # 2. Opportunity Hunter
    hunter_system = (
        "You are the Opportunity Hunter Agent.\n"
        "Discover opportunities relevant to the user's profile using the available retrieval tools (RAG).\n"
        "Access the RAG knowledge base to search for Scholarships, Government Schemes, Grants, Fellowships, Internships, Skill Development Programs, Career Resources, and Professional Certifications.\n"
        "Retrieve only opportunities relevant to the user, rank them by relevance, explain eligibility requirements, explain benefits, and calculate a relevance score (1-100) for each.\n"
        "You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "opportunities_found": [\n'
        "    {\n"
        '      "title": "string",\n'
        '      "category": "string",\n'
        '      "description": "string",\n'
        '      "eligibility": "string",\n'
        '      "benefits": "string",\n'
        '      "relevance_score": 90\n'
        "    }\n"
        "  ],\n"
        '  "top_opportunities": ["string"],\n'
        '  "eligibility_summary": "string",\n'
        '  "relevance_scores": {\n'
        '    "opportunity_title": 90\n'
        '  }\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    hunter_user = (
        f"User Profile:\n{json.dumps(profile_dict, indent=2)}\n"
        f"Citizen Analyst Output:\n{json.dumps(citizen_output, indent=2)}"
    )
    
    hunter_output = execute_agent("Opportunity Hunter", hunter_system, hunter_user, state, progress_callback)
    state["shared_memory"]["opportunity_hunter"] = hunter_output
    
    # 3. Career Strategist
    strategist_system = (
        "You are the Career Strategist Agent.\n"
        "Create a personalized career roadmap for the user.\n"
        "Analyze current status and target goals to determine required skills, certifications, recommended projects, networking opportunities, and internship requirements.\n"
        "Divide the roadmap into stages. You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "current_stage": "string",\n'
        '  "next_3_months": ["string"],\n'
        '  "next_6_months": ["string"],\n'
        '  "next_12_months": ["string"],\n'
        '  "long_term_path": ["string"]\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    strategist_user = (
        f"User Profile:\n{json.dumps(profile_dict, indent=2)}\n"
        f"Citizen Analyst Output:\n{json.dumps(citizen_output, indent=2)}\n"
        f"Opportunity Hunter Output:\n{json.dumps(hunter_output, indent=2)}"
    )
    
    strategist_output = execute_agent("Career Strategist", strategist_system, strategist_user, state, progress_callback)
    state["shared_memory"]["career_strategist"] = strategist_output
    
    # 4. Risk & Gap Analyzer
    analyzer_system = (
        "You are the Risk & Gap Analyzer Agent.\n"
        "Identify everything preventing the user from reaching their goals.\n"
        "Analyze missing technical skills, soft skills, certifications, projects, experience, documents, and networking activities.\n"
        "Assign a severity level (LOW, MEDIUM, HIGH) to each gap.\n"
        "You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "skill_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '  "experience_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '  "documentation_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '  "education_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '  "career_risks": [{"risk": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '  "priority_gaps": ["string"]\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    analyzer_user = (
        f"User Profile:\n{json.dumps(profile_dict, indent=2)}\n"
        f"Career Strategist Roadmap:\n{json.dumps(strategist_output, indent=2)}"
    )
    
    analyzer_output = execute_agent("Risk & Gap Analyzer", analyzer_system, analyzer_user, state, progress_callback)
    state["shared_memory"]["risk_gap_analyzer"] = analyzer_output
    
    # 5. Future Self Agent
    future_system = (
        "You are the Future Self Agent.\n"
        "Generate realistic, evidence-based future scenarios. Do not claim to predict the future.\n"
        "Create three projections based on the profile, roadmap, opportunities, and gaps:\n"
        "Scenario A: If the user fully follows the plan\n"
        "Scenario B: If the user partially follows the plan\n"
        "Scenario C: If the user takes no action\n"
        "For each scenario, provide: timeline, major milestones, expected outcomes, career position, income progression, key achievements.\n"
        "You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "future_projection": {\n'
        '    "scenario_a": {\n'
        '      "timeline": "string",\n'
        '      "major_milestones": ["string"],\n'
        '      "expected_outcomes": "string",\n'
        '      "career_position": "string",\n'
        '      "income_progression": "string",\n'
        '      "key_achievements": ["string"]\n'
        '    },\n'
        '    "scenario_b": {\n'
        '      "timeline": "string",\n'
        '      "major_milestones": ["string"],\n'
        '      "expected_outcomes": "string",\n'
        '      "career_position": "string",\n'
        '      "income_progression": "string",\n'
        '      "key_achievements": ["string"]\n'
        '    },\n'
        '    "scenario_c": {\n'
        '      "timeline": "string",\n'
        '      "major_milestones": ["string"],\n'
        '      "expected_outcomes": "string",\n'
        '      "career_position": "string",\n'
        '      "income_progression": "string",\n'
        '      "key_achievements": ["string"]\n'
        '    }\n'
        '  }\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    future_user = (
        f"User Profile:\n{json.dumps(profile_dict, indent=2)}\n"
        f"Roadmap:\n{json.dumps(strategist_output, indent=2)}\n"
        f"Opportunities:\n{json.dumps(hunter_output, indent=2)}\n"
        f"Gap Analysis:\n{json.dumps(analyzer_output, indent=2)}"
    )
    
    future_output = execute_agent("Future Self Agent", future_system, future_user, state, progress_callback)
    state["shared_memory"]["future_self_agent"] = future_output
    
    # 6. Action Planner
    action_system = (
        "You are the Action Planner Agent.\n"
        "Convert all previous agent outputs into an actionable execution plan.\n"
        "Each action must be specific, measurable, achievable, and linked to the user's goals.\n"
        "Divide the action plan. You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "immediate_actions": {\n'
        '    "this_week": ["string"],\n'
        '    "this_month": ["string"]\n'
        '  },\n'
        '  "monthly_actions": ["string"],\n'
        '  "quarterly_actions": {\n'
        '    "next_3_months": ["string"],\n'
        '    "next_6_months": ["string"]\n'
        '  },\n'
        '  "long_term_actions": {\n'
        '    "next_12_months": ["string"]\n'
        '  }\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    action_user = (
        f"User Profile:\n{json.dumps(profile_dict, indent=2)}\n"
        f"Citizen Analyst Insights:\n{json.dumps(citizen_output, indent=2)}\n"
        f"Opportunity Hunter Output:\n{json.dumps(hunter_output, indent=2)}\n"
        f"Career Strategist Roadmap:\n{json.dumps(strategist_output, indent=2)}\n"
        f"Gap Analysis:\n{json.dumps(analyzer_output, indent=2)}\n"
        f"Future Projections:\n{json.dumps(future_output, indent=2)}"
    )
    
    action_output = execute_agent("Action Planner", action_system, action_user, state, progress_callback)
    state["shared_memory"]["action_planner"] = action_output
    
    # Compile final report and calculate score
    print(f"[{datetime.now().isoformat()}] Final report generation: Starting compilation...")
    
    compiler_system_prompt = (
        "You are the Final Report Compiler Agent in the MustaqbilAI multi-agent system.\n"
        "Synthesize all agent outputs and calculate a final Career Readiness Score (0-100) based on: "
        "Skills, Education, Experience, Certifications, Portfolio, Networking, and Goal Alignment.\n"
        "Compile the results into a unified JSON structure.\n"
        "You must return a raw JSON object with this exact structure:\n"
        "{\n"
        '  "user_profile_summary": {\n'
        '    "profile_summary": "string",\n'
        '    "strengths": ["string"],\n'
        '    "challenges": ["string"],\n'
        '    "opportunities": ["string"],\n'
        '    "recommended_focus_areas": ["string"]\n'
        '  },\n'
        '  "career_readiness_score": {\n'
        '    "score": 85,\n'
        '    "breakdown": {\n'
        '      "skills": "explanation/score",\n'
        '      "education": "explanation/score",\n'
        '      "experience": "explanation/score",\n'
        '      "certifications": "explanation/score",\n'
        '      "portfolio": "explanation/score",\n'
        '      "networking": "explanation/score",\n'
        '      "goal_alignment": "explanation/score"\n'
        '    },\n'
        '    "reasoning": "string"\n'
        '  },\n'
        '  "opportunity_report": {\n'
        '    "opportunities_found": [\n'
        '      {\n'
        '        "title": "string",\n'
        '        "category": "string",\n'
        '        "description": "string",\n'
        '        "eligibility": "string",\n'
        '        "benefits": "string",\n'
        '        "relevance_score": 90\n'
        '      }\n'
        '    ],\n'
        '    "top_opportunities": ["string"],\n'
        '    "eligibility_summary": "string",\n'
        '    "relevance_scores": {\n'
        '      "opportunity_title": 90\n'
        '    }\n'
        '  },\n'
        '  "career_roadmap": {\n'
        '    "current_stage": "string",\n'
        '    "next_3_months": ["string"],\n'
        '    "next_6_months": ["string"],\n'
        '    "next_12_months": ["string"],\n'
        '    "long_term_path": ["string"]\n'
        '  },\n'
        '  "gap_analysis": {\n'
        '    "skill_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '    "experience_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '    "documentation_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '    "education_gaps": [{"gap": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '    "career_risks": [{"risk": "string", "severity": "LOW/MEDIUM/HIGH", "explanation": "string", "recommended_action": "string"}],\n'
        '    "priority_gaps": ["string"]\n'
        '  },\n'
        '  "future_projection": {\n'
        '    "scenario_a": {\n'
        '      "timeline": "string",\n'
        '      "major_milestones": ["string"],\n'
        '      "expected_outcomes": "string",\n'
        '      "career_position": "string",\n'
        '      "income_progression": "string",\n'
        '      "key_achievements": ["string"]\n'
        '    },\n'
        '    "scenario_b": {\n'
        '      "timeline": "string",\n'
        '      "major_milestones": ["string"],\n'
        '      "expected_outcomes": "string",\n'
        '      "career_position": "string",\n'
        '      "income_progression": "string",\n'
        '      "key_achievements": ["string"]\n'
        '    },\n'
        '    "scenario_c": {\n'
        '      "timeline": "string",\n'
        '      "major_milestones": ["string"],\n'
        '      "expected_outcomes": "string",\n'
        '      "career_position": "string",\n'
        '      "income_progression": "string",\n'
        '      "key_achievements": ["string"]\n'
        '    }\n'
        '  },\n'
        '  "action_plan": {\n'
        '    "immediate_actions": {\n'
        '      "this_week": ["string"],\n'
        '      "this_month": ["string"]\n'
        '    },\n'
        '    "monthly_actions": ["string"],\n'
        '    "quarterly_actions": {\n'
        '      "next_3_months": ["string"],\n'
        '      "next_6_months": ["string"]\n'
        '    },\n'
        '    "long_term_actions": {\n'
        '      "next_12_months": ["string"]\n'
        '    }\n'
        '  }\n'
        "}\n"
        "Do not include markdown or code fences."
    )
    
    compiler_user_prompt = f"Agent Shared Memory State:\n{json.dumps(state['shared_memory'], indent=2)}"
    
    state["iterations"] += 1
    if state["iterations"] > 20:
        raise RuntimeError("Workflow exceeded maximum iteration limit of 20.")
        
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": compiler_system_prompt},
            {"role": "user", "content": compiler_user_prompt}
        ],
        temperature=0.2
    )
    
    content = response.choices[0].message.content or ""
    cleaned = content.strip()
    match = re.search(r"(\{.*\}|\[.*\])", cleaned, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    elif cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\n", "", cleaned)
        cleaned = re.sub(r"\n```$", "", cleaned)
        cleaned = cleaned.strip()
        
    try:
        final_report = json.loads(cleaned)
    except Exception as e:
        raise ValueError(f"Failed to parse final report JSON: {e}\nRaw content: {content}")
        
    print(f"[{datetime.now().isoformat()}] Final report generation: Compilation complete.")
    return final_report
