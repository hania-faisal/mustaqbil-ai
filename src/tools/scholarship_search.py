import json
import re
from openai import OpenAI
from src.config.settings import OPENAI_API_KEY, MODEL_NAME

def search_scholarships(profile: dict, max_results: int = 5) -> list:
    """
    Find matching scholarships, fellowships, and training programs matching the citizen profile.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    system_prompt = (
        "You are an AI assistant that finds matching scholarships, educational grants, fellowships, "
        "certifications, training programs, and skill development opportunities.\n"
        "Generate a JSON list of matching opportunities based on the user's profile.\n"
        "Return ONLY a raw JSON list. Do not include markdown code blocks, explanations, or code fences.\n"
        "Each scholarship in the list MUST follow this JSON structure:\n"
        "{\n"
        '  "title": "",\n'
        '  "provider": "",\n'
        '  "description": "",\n'
        '  "eligibility": "",\n'
        '  "estimated_value": "",\n'
        '  "application_steps": "",\n'
        '  "relevance_score": 85\n'
        "}\n"
        "The relevance_score MUST be an integer between 1 and 100.\n"
        f"Return at most {max_results} opportunities."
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
        raise RuntimeError(f"OpenAI API call failed in scholarship_search: {e}") from e

    cleaned_content = content.strip()
    match = re.search(r"\[\s*\{.*\}\s*\]", cleaned_content, re.DOTALL)
    if match:
        cleaned_content = match.group(0).strip()
    elif cleaned_content.startswith("```"):
        cleaned_content = re.sub(r"^```(?:json)?\n", "", cleaned_content)
        cleaned_content = re.sub(r"\n```$", "", cleaned_content)
        cleaned_content = cleaned_content.strip()

    try:
        scholarships = json.loads(cleaned_content)
        if not isinstance(scholarships, list):
            if isinstance(scholarships, dict):
                scholarships = [scholarships]
            else:
                scholarships = []
    except Exception as e:
        print(f"Warning: Failed to parse scholarships JSON. Error: {e}")
        scholarships = []

    valid_scholarships = []
    for s in scholarships:
        if not isinstance(s, dict):
            continue
        valid_s = {
            "title": s.get("title", "Unknown Opportunity"),
            "provider": s.get("provider", "Unknown Provider"),
            "description": s.get("description", ""),
            "eligibility": s.get("eligibility", ""),
            "estimated_value": s.get("estimated_value", ""),
            "application_steps": s.get("application_steps", ""),
            "relevance_score": int(s.get("relevance_score", 50))
        }
        valid_scholarships.append(valid_s)

    valid_scholarships.sort(key=lambda x: x["relevance_score"], reverse=True)
    valid_scholarships = valid_scholarships[:max_results]

    if not valid_scholarships:
        print("Warning: No scholarships found matching the criteria.")
        
    print(f"Scholarship search found {len(valid_scholarships)} scholarship opportunities.")
    
    return valid_scholarships
