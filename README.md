# AI Resume Screening System

A complete local web application for screening and ranking resumes against a job description. HR users can paste or upload a job description, upload multiple resumes, view ranked candidates, inspect explainable score details, and export results as CSV.

No paid API is required. The system uses local Python NLP with TF-IDF cosine similarity and rule-based skill extraction.

## Features

- Paste or upload a job description
- Upload multiple resumes in PDF, DOCX, or TXT format
- Extract text from resumes using `pdfplumber`, `PyMuPDF`, and `python-docx`
- Store job descriptions, candidates, and resume analysis in SQLite
- Rank candidates using a transparent weighted formula
- Extract matched and missing skills from a predefined skill list
- Generate rule-based candidate summaries
- Filter candidates by minimum score and skill
- View candidate detail pages with resume text, job description, score breakdown, skills, and recommendation
- Export ranked results as CSV
- FastAPI backend with documented endpoints
- Streamlit frontend dashboard

## Tech Stack

- Backend: Python, FastAPI
- Frontend: Streamlit
- NLP: scikit-learn TF-IDF cosine similarity
- Resume parsing: PyMuPDF, pdfplumber, python-docx
- Database: SQLite
- ORM: SQLAlchemy
- Export: pandas CSV

## Folder Structure

```text
ai-resume-screening-system/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── resume_parser.py
│   │   ├── analyzer.py
│   │   ├── utils.py
│   │   └── routes/
│   │       ├── job_description.py
│   │       ├── resumes.py
│   │       └── rankings.py
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── streamlit_app.py
│   ├── api_client.py
│   └── requirements.txt
├── sample_data/
│   ├── sample_job_description.txt
│   └── sample_resumes/
├── README.md
└── .gitignore
```

## Scoring Formula

The final score is calculated from two explainable parts:

```text
Final Score = (0.70 * Text Similarity Score) + (0.30 * Skill Match Percentage)
```

- Text similarity score: TF-IDF cosine similarity blended with important job-term coverage, then calibrated to a practical 0-100 screening scale.
- Skill match percentage: percentage of job-description skills also found in the resume.
- Recommendation:
  - `Strong Fit`: score >= 75
  - `Moderate Fit`: score >= 50
  - `Weak Fit`: score < 50

## Predefined Skills

Python, Java, C++, SQL, Machine Learning, Deep Learning, NLP, React, Node.js, FastAPI, Flask, Django, AWS, Docker, Git, HTML, CSS, JavaScript, TypeScript, Cybersecurity, Data Analysis, Pandas, NumPy, TensorFlow, PyTorch, Linux

## Installation on Windows PowerShell

Open PowerShell in the folder that contains `ai-resume-screening-system`.

### 1. Create and activate backend virtual environment

```powershell
cd ai-resume-screening-system\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Run FastAPI backend

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL: `http://127.0.0.1:8000`

API docs: `http://127.0.0.1:8000/docs`

### 3. Open a second PowerShell window for frontend

```powershell
cd ai-resume-screening-system\frontend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run Streamlit frontend

```powershell
streamlit run streamlit_app.py
```

Frontend URL is usually `http://localhost:8501`.

## Quick Test

1. Start the backend.
2. Start the frontend.
3. In Streamlit, go to `Upload Job Description`.
4. Paste content from `sample_data/sample_job_description.txt`.
5. Go to `Upload Resumes`.
6. Upload the three TXT resumes from `sample_data/sample_resumes`.
7. Open `Ranking Dashboard` to see ranked results.
8. Open `Candidate Details` to inspect score breakdown and extracted text.
9. Download the CSV from `Ranking Dashboard`.

## API Documentation

### `POST /job-description`

Stores a new job description and re-analyzes existing candidates against it.

Request body:

```json
{
  "title": "Machine Learning Engineer",
  "description": "Long job description text..."
}
```

### `GET /job-description`

Returns the latest stored job description.

### `POST /upload-resumes`

Uploads one or more resume files using multipart form data. Supported formats: PDF, DOCX, TXT.

### `GET /candidates`

Returns uploaded candidates with latest analysis summary and ranking position.

### `GET /candidates/{id}`

Returns one candidate with full resume text, job description, score breakdown, matched skills, missing skills, summary, and recommendation.

### `GET /rankings`

Returns candidates ordered by match score.

### `GET /export-csv`

Downloads ranked candidate results as `resume_rankings.csv`.

## Database Tables

### `JobDescription`

Stores job title, full job description, and creation time.

### `Candidate`

Stores candidate name, file name, file type, extracted resume text, and upload time.

### `ResumeAnalysis`

Stores candidate-job analysis including text similarity score, skill score, final score, matched skills, missing skills, summary, and recommendation.

## Final Year Project Explanation

This project demonstrates how AI and NLP can support recruitment workflows. Traditional manual resume screening is time-consuming and inconsistent when many candidates apply for a role. The system automates first-level screening by converting resumes and job descriptions into comparable text representations, extracting important skills, calculating an explainable match score, and ranking candidates.

The project is intentionally local and open-source. Instead of depending on paid LLM APIs, it uses TF-IDF and cosine similarity from scikit-learn. This makes the system easy to run in college labs and suitable for demonstration. The rule-based summary explains why a candidate is recommended by showing strong points, missing skills, and overall fit.

## Viva Questions and Answers

**Q1. What problem does this project solve?**  
It reduces manual effort in initial resume screening by ranking candidates against a job description and showing explainable results.

**Q2. Which algorithm is used for resume matching?**  
The system uses TF-IDF vectorization and cosine similarity for text matching.

**Q3. Why is the score explainable?**  
The score is based on a clear formula: 70% text similarity and 30% skill match percentage. The app also displays matched and missing skills.

**Q4. Why did you avoid paid APIs?**  
The project is designed to run locally using open-source Python libraries, which makes it affordable and easy to reproduce.

**Q5. How are skills extracted?**  
Skills are extracted by matching resume and job description text against a predefined skills list.

**Q6. What database is used?**  
SQLite is used because it is lightweight, file-based, and easy to set up for local projects.

**Q7. What are the limitations?**  
TF-IDF does not understand deep semantic meaning like modern large language models. Skill extraction is rule-based and depends on the predefined skill list.

**Q8. How can this project be improved?**  
It can be improved with sentence-transformers, advanced entity extraction, authentication, duplicate detection, richer analytics, and deployment to a cloud platform.

## Future Improvements

- Add sentence-transformers semantic embeddings as an optional scoring engine
- Add authentication for HR users
- Add duplicate resume detection
- Add candidate email and phone extraction
- Add advanced skill taxonomy and synonyms
- Add charts for score distribution
- Add deployment using Docker Compose
- Add unit tests and integration tests
