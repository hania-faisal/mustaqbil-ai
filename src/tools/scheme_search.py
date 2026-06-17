import json
import re
from openai import OpenAI
from src.config.settings import OPENAI_API_KEY, MODEL_NAME

def search_schemes(profile: dict, category: str, max_results: int = 5) -> list:
    """
    Find matching government schemes, grants, youth programs,
    financial assistance, and welfare programs matching the citizen profile.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    system_prompt = (
        "You are an AI assistant that finds matching government schemes, grants, youth programs, "
        "financial assistance programs, startup support initiatives, and public welfare opportunities.\n"
        "Generate a JSON list of matching opportunities based on the user's profile and requested category.\n"
        "Return ONLY a raw JSON list. Do not include markdown code blocks, explanations, or code fences.\n"
        "Each opportunity in the list MUST follow this JSON structure:\n"
        "{\n"
        '  "title": "",\n'
        '  "category": "",\n'
        '  "description": "",\n'
        '  "eligibility": "",\n'
        '  "benefits": "",\n'
        '  "application_steps": "",\n'
        '  "relevance_score": 85\n'
        "}\n"
        "The relevance_score MUST be an integer between 1 and 100.\n"
        f"Return at most {max_results} opportunities."
    )
    
    user_prompt = f"Profile:\n{json.dumps(profile, indent=2)}\nRequested Category: {category}"
    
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
        raise RuntimeError(f"OpenAI API call failed in scheme_search: {e}") from e

    cleaned_content = content.strip()
    match = re.search(r"\[\s*\{.*\}\s*\]", cleaned_content, re.DOTALL)
    if match:
        cleaned_content = match.group(0).strip()
    elif cleaned_content.startswith("```"):
        cleaned_content = re.sub(r"^```(?:json)?\n", "", cleaned_content)
        cleaned_content = re.sub(r"\n```$", "", cleaned_content)
        cleaned_content = cleaned_content.strip()

    try:
        opportunities = json.loads(cleaned_content)
        if not isinstance(opportunities, list):
            if isinstance(opportunities, dict):
                opportunities = [opportunities]
            else:
                opportunities = []
    except Exception as e:
        print(f"Warning: Failed to parse government schemes JSON. Error: {e}")
        opportunities = []

    valid_opportunities = []
    for opp in opportunities:
        if not isinstance(opp, dict):
            continue
        valid_opp = {
            "title": opp.get("title", "Unknown Scheme"),
            "category": opp.get("category", category),
            "description": opp.get("description", ""),
            "eligibility": opp.get("eligibility", ""),
            "benefits": opp.get("benefits", ""),
            "application_steps": opp.get("application_steps", ""),
            "relevance_score": int(opp.get("relevance_score", 50))
        }
        valid_opportunities.append(valid_opp)

    # Sort opportunities by relevance_score descending
    valid_opportunities.sort(key=lambda x: x["relevance_score"], reverse=True)
    valid_opportunities = valid_opportunities[:max_results]

    if not valid_opportunities:
        print("Warning: No government opportunities found matching the criteria.")
    
    print(f"Government schemes search found {len(valid_opportunities)} opportunities.")
    
    return valid_opportunities
