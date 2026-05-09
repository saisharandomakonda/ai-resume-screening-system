from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from .. import models, schemas
from ..analyzer import analyze_resume
from ..database import get_db
from ..resume_parser import extract_text_from_upload
from ..utils import infer_candidate_name, join_csv, split_csv, validate_file_extension

router = APIRouter(tags=["Resumes"])


def _latest_job_description(db: Session):
    return db.query(models.JobDescription).order_by(models.JobDescription.created_at.desc()).first()


def _to_list_item(candidate: models.Candidate, analysis: models.ResumeAnalysis | None, rank: int | None = None):
    return schemas.CandidateListItem(
        id=candidate.id,
        candidate_name=candidate.candidate_name,
        file_name=candidate.file_name,
        file_type=candidate.file_type,
        match_score=analysis.final_score if analysis else 0.0,
        matched_skills=split_csv(analysis.matched_skills if analysis else ""),
        missing_skills=split_csv(analysis.missing_skills if analysis else ""),
        ranking_position=rank,
        recommendation=analysis.recommendation if analysis else "Not Analyzed",
    )


@router.post("/upload-resumes", response_model=schemas.UploadResponse)
async def upload_resumes(files: list[UploadFile] = File(...), db: Session = Depends(get_db)):
    if not files:
        raise HTTPException(status_code=400, detail="Upload at least one resume file.")

    job_description = _latest_job_description(db)
    uploaded_candidates = []

    for file in files:
        try:
            extension = validate_file_extension(file.filename or "")
            file_bytes = await file.read()
            resume_text = extract_text_from_upload(file.filename or "resume", file_bytes)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not parse {file.filename}: {exc}") from exc

        candidate_name = infer_candidate_name(file.filename or "resume", resume_text)
        candidate = models.Candidate(
            candidate_name=candidate_name,
            file_name=file.filename or "resume",
            file_type=extension.lstrip("."),
            resume_text=resume_text,
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)

        analysis = None
        if job_description:
            analysis_data = analyze_resume(candidate.candidate_name, resume_text, job_description.description)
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
            db.refresh(analysis)

        uploaded_candidates.append(_to_list_item(candidate, analysis))

    return schemas.UploadResponse(uploaded_count=len(uploaded_candidates), candidates=uploaded_candidates)


@router.get("/candidates", response_model=list[schemas.CandidateListItem])
def get_candidates(db: Session = Depends(get_db)):
    job_description = _latest_job_description(db)
    candidates = db.query(models.Candidate).order_by(models.Candidate.created_at.desc()).all()
    rows = []
    for candidate in candidates:
        analysis = None
        if job_description:
            analysis = (
                db.query(models.ResumeAnalysis)
                .filter_by(candidate_id=candidate.id, job_description_id=job_description.id)
                .first()
            )
        rows.append((candidate, analysis))

    rows.sort(key=lambda item: item[1].final_score if item[1] else 0.0, reverse=True)
    return [_to_list_item(candidate, analysis, index + 1) for index, (candidate, analysis) in enumerate(rows)]


@router.get("/candidates/{candidate_id}", response_model=schemas.CandidateAnalysisOut)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(models.Candidate).filter_by(id=candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    job_description = _latest_job_description(db)
    analysis = None
    if job_description:
        analysis = (
            db.query(models.ResumeAnalysis)
            .filter_by(candidate_id=candidate.id, job_description_id=job_description.id)
            .first()
        )

    ranked = get_candidates(db)
    rank_lookup = {item.id: item.ranking_position for item in ranked}

    return schemas.CandidateAnalysisOut(
        id=candidate.id,
        candidate_name=candidate.candidate_name,
        file_name=candidate.file_name,
        file_type=candidate.file_type,
        created_at=candidate.created_at,
        resume_text=candidate.resume_text,
        job_description=job_description,
        similarity_score=analysis.similarity_score if analysis else 0.0,
        skill_score=analysis.skill_score if analysis else 0.0,
        final_score=analysis.final_score if analysis else 0.0,
        matched_skills=split_csv(analysis.matched_skills if analysis else ""),
        missing_skills=split_csv(analysis.missing_skills if analysis else ""),
        summary=analysis.summary if analysis else "Upload a job description to analyze this candidate.",
        recommendation=analysis.recommendation if analysis else "Not Analyzed",
        ranking_position=rank_lookup.get(candidate.id),
    )

