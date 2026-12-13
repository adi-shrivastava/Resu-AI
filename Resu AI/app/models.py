from pydantic import BaseModel, Field


class Education(BaseModel):
    degree: str = ""
    field: str = ""
    institution: str = ""


class ParsedResume(BaseModel):
    candidate_name: str = ""
    raw_text: str
    skills: list[str] = Field(default_factory=list)
    experience_years: float = 0.0
    education: Education = Field(default_factory=Education)
    source_file_ref: str = ""


class ParsedJob(BaseModel):
    raw_text: str
    title: str = ""
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    min_experience_years: float = 0.0
    required_education: str = ""

