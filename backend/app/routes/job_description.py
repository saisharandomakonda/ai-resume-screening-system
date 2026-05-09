from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..analyzer import analyze_resume
from ..database import get_db
from ..utils import join_csv

router = APIRouter(prefix="/job-description", tags=["Job Description"])


@router.post("", response_model=schemas.JobDescriptionOut)
def create_job_description(payload: schemas.JobDescriptionCreate, db: Session = Depends(get_db)):
    job_description = models.JobDescription(title=payload.title.strip(), description=payload.description.strip())
    db.add(job_description)
    db.commit()
    db.refresh(job_description)

    candidates = db.query(models.Candidate).all()
    for candidate in candidates:
        analysis_data = analyze_resume(candidate.candidate_name, candidate.resume_text, job_description.description)
        analysis = models.ResumeAnalysis(
            candidate_id=candidate.id,
            job_description_id=job_description.id,
            similarity_score=analysis_data["similarity_score"],
            skill_score=analysis_data["skill_score"],
            final_score=analysis_data["final_score"],
            matched_skills=join_csv(analysis_data["matched_skills"]),
            missing_skills=join_csv(analysis_data["missing_skills"]),
            summary=analysis_data["summary"],
            recommendation=analysis_data["recommendation"],
        )
        db.add(analysis)
    db.commit()
    return job_description


@router.get("", response_model=schemas.JobDescriptionOut)
def get_latest_job_description(db: Session = Depends(get_db)):
    job_description = db.query(models.JobDescription).order_by(models.JobDescription.created_at.desc()).first()
    if not job_description:
        raise HTTPException(status_code=404, detail="No job description has been added yet.")
    return job_description

