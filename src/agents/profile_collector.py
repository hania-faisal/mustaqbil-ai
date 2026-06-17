def collect_profile(form_data: dict) -> dict:
    """
    Accepts a dictionary submitted from the Streamlit profile form.
    Validates, trims, normalizes, and returns a clean citizen profile dictionary.
    """
    required_fields = ["name", "age", "location", "education_level", "occupation", "interests", "goals"]
    
    # Validate that all required fields are present
    for field in required_fields:
        if field not in form_data or form_data[field] is None:
            raise ValueError(f"Required field '{field}' is missing.")

    cleaned = {}

    # Validate and clean name
    name = str(form_data["name"]).strip()
    if not name:
        raise ValueError("Field 'name' cannot be empty or only whitespace.")
    cleaned["name"] = name

    # Validate and convert age to integer
    try:
        age_val = form_data["age"]
        cleaned["age"] = int(age_val)
    except (ValueError, TypeError) as e:
        raise ValueError(f"Field 'age' must be a valid integer, got '{form_data['age']}'.") from e

    # Validate and clean location
    location = str(form_data["location"]).strip()
    if not location:
        raise ValueError("Field 'location' cannot be empty or only whitespace.")
    cleaned["location"] = location

    # Normalize education_level (trim and lowercase)
    education_level = str(form_data["education_level"]).strip().lower()
    if not education_level:
        raise ValueError("Field 'education_level' cannot be empty.")
    cleaned["education_level"] = education_level

    # Normalize occupation (trim and lowercase)
    occupation = str(form_data["occupation"]).strip().lower()
    if not occupation:
        raise ValueError("Field 'occupation' cannot be empty.")
    cleaned["occupation"] = occupation

    # Normalize goals (trim and lowercase)
    goals = str(form_data["goals"]).strip().lower()
    if not goals:
        raise ValueError("Field 'goals' cannot be empty.")
    cleaned["goals"] = goals

    # Convert and normalize interests (into a list of trimmed, lowercase strings)
    raw_interests = form_data["interests"]
    if isinstance(raw_interests, str):
        # Convert interests into a list if provided as a comma-separated string
        interests_list = [item.strip().lower() for item in raw_interests.split(",") if item.strip()]
    elif isinstance(raw_interests, list):
        interests_list = [str(item).strip().lower() for item in raw_interests if str(item).strip()]
    else:
        raise ValueError("Field 'interests' must be a list or a comma-separated string.")

    if not interests_list:
        raise ValueError("Field 'interests' cannot be empty.")
    cleaned["interests"] = interests_list

    # Print a short log message showing the user's name and location
    print(f"Collected profile for {cleaned['name']} from {cleaned['location']}.")

    return cleaned
