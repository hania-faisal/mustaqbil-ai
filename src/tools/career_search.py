import json
import re
from openai import OpenAI
from src.config.settings import OPENAI_API_KEY, MODEL_NAME

def search_careers(profile: dict, max_results: int = 5) -> list:
    """
    Find matching career recommendations based on the citizen profile.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    system_prompt = (
        "You are an AI assistant that maps out suitable career paths, internships, entry-level roles, "
        "growth opportunities, and emerging industries based on the user's profile.\n"
        "Generate a JSON list of career recommendations.\n"
        "Return ONLY a raw JSON list. Do not include markdown code blocks, explanations, or code fences.\n"
        "Each recommendation in the list MUST follow this JSON structure:\n"
        "{\n"
        '  "role": "",\n'
        '  "industry": "",\n'
        '  "description": "",\n'
        '  "required_skills": "",\n'
        '  "growth_potential": "",\n'
        '  "next_steps": "",\n'
        '  "relevance_score": 85\n'
        "}\n"
        "The relevance_score MUST be an integer between 1 and 100.\n"
        f"Return at most {max_results} recommendations."
    )
    
    user_prompt = f"Profile:\n{json.dumps(profile, indent=2)}"
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2
        )
        content = response.choices[0].message.content
    except Exception as e:
        raise RuntimeError(f"OpenAI API call failed in career_search: {e}") from e

    cleaned_content = content.strip()
    match = re.search(r"\[\s*\{.*\}\s*\]", cleaned_content, re.DOTALL)
    if match:
        cleaned_content = match.group(0).strip()
    elif cleaned_content.startswith("```"):
        cleaned_content = re.sub(r"^```(?:json)?\n", "", cleaned_content)
        cleaned_content = re.sub(r"\n```$", "", cleaned_content)
        cleaned_content = cleaned_content.strip()

    try:
        recommendations = json.loads(cleaned_content)
        if not isinstance(recommendations, list):
            if isinstance(recommendations, dict):
                recommendations = [recommendations]
            else:
                recommendations = []
    except Exception as e:
        print(f"Warning: Failed to parse career recommendations JSON. Error: {e}")
        recommendations = []

    valid_recommendations = []
    for rec in recommendations:
        if not isinstance(rec, dict):
            continue
        valid_rec = {
            "role": rec.get("role", "Unknown Role"),
            "industry": rec.get("industry", "Unknown Industry"),
            "description": rec.get("description", ""),
            "required_skills": rec.get("required_skills", ""),
            "growth_potential": rec.get("growth_potential", ""),
            "next_steps": rec.get("next_steps", ""),
            "relevance_score": int(rec.get("relevance_score", 50))
        }
        valid_recommendations.append(valid_rec)

    valid_recommendations.sort(key=lambda x: x["relevance_score"], reverse=True)
    valid_recommendations = valid_recommendations[:max_results]

    if not valid_recommendations:
        print("Warning: No career recommendations found matching the criteria.")
        
    print(f"Career search found {len(valid_recommendations)} career recommendations.")
    
    return valid_recommendations
