from pydantic import BaseModel

class Roadmap(BaseModel):
    current_position: str
    target_goal: str
    one_year_plan: str
    three_year_plan: str
    five_year_plan: str
