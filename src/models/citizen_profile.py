from pydantic import BaseModel

class CitizenProfile(BaseModel):
    name: str
    age: int
    location: str
    education_level: str
    occupation: str
    interests: str
    goals: str
