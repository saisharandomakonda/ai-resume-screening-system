from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class JobDescriptionCreate(BaseModel):
    title: str = Field(default="Untitled Job", max_length=255)
    description: str = Field(..., min_length=20)


class JobDescriptionOut(BaseModel):
    id: int
    title: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateBase(BaseModel):
    id: int
    candidate_name: str
    file_name: str
    file_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateAnalysisOut(CandidateBase):
    resume_text: str
    job_description: Optional[JobDescriptionOut] = None
    similarity_score: float
    skill_score: float
    final_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    summary: str
    recommendation: str
    ranking_position: Optional[int] = None


class CandidateListItem(BaseModel):
    id: int
    candidate_name: str
    file_name: str
    file_type: str
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    ranking_position: Optional[int] = None
    recommendation: str


class UploadResponse(BaseModel):
    uploaded_count: int
    candidates: List[CandidateListItem]

