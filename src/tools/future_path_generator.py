import json
import re
from openai import OpenAI
from src.config.settings import OPENAI_API_KEY, MODEL_NAME

def generate_future_path(profile: dict) -> dict:
    """
    Generates a personalized future roadmap (1, 3, 5 year plans) based on citizen profile.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    system_prompt = (
        "You are an AI assistant that generates personalized future roadmaps.\n"
        "Generate a roadmap JSON object based on the user's profile.\n"
        "Return ONLY a raw JSON object. Do not include markdown code blocks, explanations, or code fences.\n"
        "The JSON object MUST follow this exact structure:\n"
        "{\n"
        '  "target_goal": "",\n'
        '  "one_year_plan": [],\n'
        '  "three_year_plan": [],\n'
        '  "five_year_plan": [],\n'
        '  "required_skills": [],\n'
        '  "key_milestones": [],\n'
        '  "potential_risks": []\n'
        "}"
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
        raise RuntimeError(f"OpenAI API call failed in future_path_generator: {e}") from e

    cleaned_content = content.strip()
    match = re.search(r"\{.*\}", cleaned_content, re.DOTALL)
    if match:
        cleaned_content = match.group(0).strip()
    elif cleaned_content.startswith("```"):
        cleaned_content = re.sub(r"^```(?:json)?\n", "", cleaned_content)
        cleaned_content = re.sub(r"\n```$", "", cleaned_content)
        cleaned_content = cleaned_content.strip()

    try:
        roadmap = json.loads(cleaned_content)
    except Exception as e:
        raise ValueError(
            f"Failed to parse roadmap LLM response as JSON.\n"
            f"Error: {e}\n"
            f"Raw model response:\n{content}"
        ) from e

    # Print log message showing the target goal identified
    target_goal = roadmap.get("target_goal", "Unknown Goal")
    print(f"Personalized future path generated. Target Goal: {target_goal}")
    
    return roadmap
