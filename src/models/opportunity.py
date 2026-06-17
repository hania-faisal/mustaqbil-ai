from pydantic import BaseModel

class Opportunity(BaseModel):
    title: str
    category: str
    description: str
    eligibility: str
    benefits: str
    relevance_score: float
