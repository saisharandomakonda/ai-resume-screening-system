from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routes import job_description, rankings, resumes

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Resume Screening System API",
    description="Local AI/NLP resume screening backend built with FastAPI.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(job_description.router)
app.include_router(resumes.router)
app.include_router(rankings.router)


@app.get("/")
def health_check():
    return {"status": "ok", "message": "AI Resume Screening System API is running."}

