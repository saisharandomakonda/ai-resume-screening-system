from io import StringIO

import pandas as pd
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..routes.resumes import get_candidates

router = APIRouter(tags=["Rankings"])


@router.get("/rankings", response_model=list[schemas.CandidateListItem])
def get_rankings(db: Session = Depends(get_db)):
    return get_candidates(db)


@router.get("/export-csv")
def export_csv(db: Session = Depends(get_db)):
    rankings = get_candidates(db)
    rows = [
        {
            "Ranking Position": item.ranking_position,
            "Candidate Name": item.candidate_name,
            "File Name": item.file_name,
            "Match Score": item.match_score,
            "Matched Skills": ", ".join(item.matched_skills),
            "Missing Skills": ", ".join(item.missing_skills),
            "Recommendation": item.recommendation,
        }
        for item in rankings
    ]
    buffer = StringIO()
    pd.DataFrame(rows).to_csv(buffer, index=False)
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=resume_rankings.csv"},
    )

