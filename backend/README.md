# Backend README

FastAPI backend for the AI Resume Screening System.

## Run Locally

```powershell
cd ai-resume-screening-system\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will run at `http://127.0.0.1:8000`.

## API Docs

Open `http://127.0.0.1:8000/docs` after starting the backend.

## Database

SQLite database file is created automatically at `backend/data/resume_screening.db`.

