import json
import re
from openai import OpenAI
from src.config.settings import OPENAI_API_KEY, MODEL_NAME
from src.agents.profile_collector import collect_profile
from src.memory.profile_store import save_profile
from src.memory.recommendation_store import save_recommendations

def analyze_profile(cleaned_profile: dict) -> dict:
    """
    Sends the profile to GPT-4o, gets a structured JSON response,
    cleans, parses, and returns the analysis dictionary.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)

    system_prompt = (
        "You are an expert AI Career and Education Advisor. Analyze the user's profile and return a JSON object.\n"
        "Your response MUST be only a raw JSON object. Do not include markdown, explanations, or code fences.\n"
        "The JSON object must follow this exact structure:\n"
        "{\n"
        '  "profile_summary": {\n'
        '    "education_status": "",\n'
        '    "career_stage": "",\n'
        '    "strengths": [],\n'
        '    "opportunities": [],\n'
        '    "potential_challenges": []\n'
        "  },\n"
        '  "recommended_focus_areas": [],\n'
        '  "recommended_skill_categories": [],\n'
        '  "recommended_industries": [],\n'
        '  "recommended_career_paths": []\n'
        "}"
    )

    user_prompt = f"Analyze this profile:\n{json.dumps(cleaned_profile, indent=2)}"

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.0
        )
        content = response.choices[0].message.content
    except Exception as e:
        raise RuntimeError(f"OpenAI API call failed: {e}") from e

    # Clean potential markdown formatting (accidental markdown code block markers)
    cleaned_content = content.strip()
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned_content, re.DOTALL)
    if match:
        cleaned_content = match.group(1).strip()

    try:
        analysis_dict = json.loads(cleaned_content)
    except Exception as e:
        raise ValueError(
            f"Failed to parse LLM response as JSON.\n"
            f"Error: {e}\n"
            f"Raw model response:\n{content}"
        ) from e

    # Print a short log message showing how many career paths were identified
    career_paths = analysis_dict.get("recommended_career_paths", [])
    print(f"Analyzed profile. Identified {len(career_paths)} career paths.")

    return analysis_dict


def ingest(form_data: dict) -> dict:
    """
    Main ingest function:
    1. Calls the profile collector to clean/validate the profile.
    2. Calls the profile analyzer to get LLM insights.
    3. Saves the profile to profile_store.
    4. Saves the analysis results to recommendation_store.
    5. Returns the final analysis dictionary.
    """
    # 1. Calls the profile collector
    cleaned_profile = collect_profile(form_data)

    # 2. Calls the profile analyzer
    analysis_results = analyze_profile(cleaned_profile)

    # 3. Saves the profile to profile_store
    save_profile(cleaned_profile)

    # 4. Saves the analysis results to recommendation_store
    save_recommendations(analysis_results)

    # 5. Returns the final analysis dictionary
    return analysis_results
