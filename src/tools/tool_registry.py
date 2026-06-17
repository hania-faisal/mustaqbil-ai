from datetime import datetime
import json
from src.tools.scheme_search import search_schemes
from src.tools.scholarship_search import search_scholarships
from src.tools.career_search import search_careers
from src.tools.future_path_generator import generate_future_path

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "scheme_search",
            "description": "Identify government schemes, grants, financial assistance, and welfare programs matching the citizen profile and a category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "profile": {
                        "type": "object",
                        "description": "The cleaned citizen profile dictionary containing name, age, location, education_level, occupation, interests, goals.",
                        "properties": {
                            "name": {"type": "string"},
                            "age": {"type": "integer"},
                            "location": {"type": "string"},
                            "education_level": {"type": "string"},
                            "occupation": {"type": "string"},
                            "interests": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "goals": {"type": "string"}
                        },
                        "required": ["name", "age", "location", "education_level", "occupation", "interests", "goals"]
                    },
                    "category": {
                        "type": "string",
                        "description": "The specific category of schemes to search for (e.g., startup support, welfare, student aid)."
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "The maximum number of matching schemes to return."
                    }
                },
                "required": ["profile", "category"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "scholarship_search",
            "description": "Identify scholarships, educational grants, fellowships, certifications, and training programs matching the citizen profile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "profile": {
                        "type": "object",
                        "description": "The cleaned citizen profile dictionary containing name, age, location, education_level, occupation, interests, goals.",
                        "properties": {
                            "name": {"type": "string"},
                            "age": {"type": "integer"},
                            "location": {"type": "string"},
                            "education_level": {"type": "string"},
                            "occupation": {"type": "string"},
                            "interests": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "goals": {"type": "string"}
                        },
                        "required": ["name", "age", "location", "education_level", "occupation", "interests", "goals"]
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "The maximum number of scholarships to return."
                    }
                },
                "required": ["profile"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "career_search",
            "description": "Identify career paths, internships, entry-level roles, growth opportunities, and emerging industries matching the citizen profile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "profile": {
                        "type": "object",
                        "description": "The cleaned citizen profile dictionary containing name, age, location, education_level, occupation, interests, goals.",
                        "properties": {
                            "name": {"type": "string"},
                            "age": {"type": "integer"},
                            "location": {"type": "string"},
                            "education_level": {"type": "string"},
                            "occupation": {"type": "string"},
                            "interests": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "goals": {"type": "string"}
                        },
                        "required": ["name", "age", "location", "education_level", "occupation", "interests", "goals"]
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "The maximum number of recommendations to return."
                    }
                },
                "required": ["profile"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "future_path_generator",
            "description": "Generate a personalized future roadmap (1-year, 3-year, and 5-year plans) based on the citizen profile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "profile": {
                        "type": "object",
                        "description": "The cleaned citizen profile dictionary containing name, age, location, education_level, occupation, interests, goals.",
                        "properties": {
                            "name": {"type": "string"},
                            "age": {"type": "integer"},
                            "location": {"type": "string"},
                            "education_level": {"type": "string"},
                            "occupation": {"type": "string"},
                            "interests": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "goals": {"type": "string"}
                        },
                        "required": ["name", "age", "location", "education_level", "occupation", "interests", "goals"]
                    }
                },
                "required": ["profile"]
            }
        }
    }
]

def execute_tool(tool_name: str, args: dict) -> str:
    """
    Executes the matched tool with arguments and returns JSON string results.
    """
    timestamp = datetime.now().isoformat()
    try:
        if tool_name == "scheme_search":
            profile = args["profile"]
            category = args["category"]
            max_results = args.get("max_results", 5)
            result = search_schemes(profile, category, max_results)
            status = "SUCCESS"
            log_msg = f"Tool {tool_name} executed successfully."
            
        elif tool_name == "scholarship_search":
            profile = args["profile"]
            max_results = args.get("max_results", 5)
            result = search_scholarships(profile, max_results)
            status = "SUCCESS"
            log_msg = f"Tool {tool_name} executed successfully."
            
        elif tool_name == "career_search":
            profile = args["profile"]
            max_results = args.get("max_results", 5)
            result = search_careers(profile, max_results)
            status = "SUCCESS"
            log_msg = f"Tool {tool_name} executed successfully."
            
        elif tool_name == "future_path_generator":
            profile = args["profile"]
            result = generate_future_path(profile)
            status = "SUCCESS"
            log_msg = f"Tool {tool_name} executed successfully."
            
        else:
            status = "FAILED"
            log_msg = f"Unknown tool name: {tool_name}"
            result = {"error": log_msg}

    except Exception as e:
        status = "FAILED"
        log_msg = f"Execution error in {tool_name}: {e}"
        result = {"error": log_msg}
        
    # Print a log message every time a tool is executed
    print(f"[{timestamp}] Tool: {tool_name} | Status: {status} | Detail: {log_msg}")
    
    return json.dumps(result)
