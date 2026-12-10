from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    required_experience: Optional[float] = Field(default=None, ge=0, le=40)
    required_education: Optional[str] = None

    @field_validator("description")
    @classmethod
    def enough_text(cls, v: str) -> str:
        if len(v.split()) < 15:
            raise ValueError("Job description is too short (minimum 15 words).")
        return v.strip()


class JobOut(BaseModel):
    id: int
    title: str
    description: str
    required_skills: List[str]
    preferred_skills: List[str]
    required_experience: float
    required_education: str = ""
    created_at: datetime
    candidate_count: int = 0
    model_config = {"from_attributes": True}


class SkillExtractRequest(BaseModel):
    text: str


class SkillExtractOut(BaseModel):
    required_skills: List[str]
    preferred_skills: List[str]
    required_experience: float
    required_education: str


class CandidateSummary(BaseModel):
    id: int
    rank: int
    name: str
    email: str
    resume_filename: str
    experience_years: float
    matching_score: float
    category: str
    matched_skills: List[str]
    missing_skills: Dict[str, List[str]]
    score_breakdown: Dict[str, float]


class CandidateDetail(BaseModel):
    id: int
    job_id: int
    rank: int
    total_candidates: int
    name: str
    email: str
    phone: str
    resume_filename: str
    skills: List[str]
    education: List[Dict[str, str]]
    experience: Dict[str, Any]
    certifications: List[str]
    projects: List[str]
    matching_score: float
    category: str
    score_breakdown: Dict[str, Any]
    matched_skills: List[str]
    missing_skills: Dict[str, List[str]]
    explanation: str
    extracted_text: str
    created_at: datetime


class FileResult(BaseModel):
    filename: str
    status: str  # processed | duplicate | error
    detail: str = ""
    candidate_id: Optional[int] = None


class AnalyzeOut(BaseModel):
    job_id: int
    processed: int
    failed: int
    duplicates: int
    embedding_backend: str
    results: List[FileResult]


class DashboardStats(BaseModel):
    total_candidates: int
    average_score: float
    highly_matched: int
    needs_review: int
    top_candidate: Optional[CandidateSummary] = None
