from __future__ import annotations

import pandas as pd
import streamlit as st

from api_client import ApiError, ResumeScreeningApi


st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


def get_api() -> ResumeScreeningApi:
    return ResumeScreeningApi(st.session_state.get("api_base_url", "http://127.0.0.1:8000"))


def render_header(title: str, caption: str | None = None):
    st.title(title)
    if caption:
        st.caption(caption)


def score_badge(score: float) -> str:
    if score >= 75:
        return "Strong Fit"
    if score >= 50:
        return "Moderate Fit"
    return "Weak Fit"


def candidates_dataframe(rows: list[dict]) -> pd.DataFrame:
    data = []
    for row in rows:
        data.append(
            {
                "Ranking Position": row.get("ranking_position"),
                "Candidate Name": row.get("candidate_name"),
                "File Name": row.get("file_name"),
                "Match Score": row.get("match_score", 0),
                "Matched Skills": ", ".join(row.get("matched_skills") or []),
                "Missing Skills": ", ".join(row.get("missing_skills") or []),
                "Recommendation": row.get("recommendation"),
                "Candidate ID": row.get("id"),
            }
        )
    return pd.DataFrame(data)


with st.sidebar:
    st.header("AI Resume Screening")
    st.session_state["api_base_url"] = st.text_input(
        "Backend API URL",
        value=st.session_state.get("api_base_url", "http://127.0.0.1:8000"),
    )
    page = st.radio(
        "Navigation",
        [
            "Home",
            "Upload Job Description",
            "Upload Resumes",
            "Ranking Dashboard",
            "Candidate Details",
            "About Project",
        ],
    )

api = get_api()

try:
    api.health()
    backend_ok = True
except Exception:
    backend_ok = False

if not backend_ok:
    st.warning("Backend API is not reachable. Start FastAPI before using the dashboard.")

if page == "Home":
    render_header("AI Resume Screening System", "Local, explainable resume ranking for HR teams.")
    col1, col2, col3 = st.columns(3)
    try:
        jd = api.get_job_description()
        candidates = api.get_candidates()
    except Exception:
        jd = None
        candidates = []

    col1.metric("Active Job Description", "Yes" if jd else "No")
    col2.metric("Uploaded Candidates", len(candidates))
    top_score = max([candidate.get("match_score", 0) for candidate in candidates], default=0)
    col3.metric("Top Match Score", f"{top_score:.1f}")

    st.subheader("Workflow")
    st.write("1. Add a job description. 2. Upload PDF, DOCX, or TXT resumes. 3. Review ranked results and candidate details. 4. Export CSV.")

    if candidates:
        st.subheader("Top Candidates")
        st.dataframe(candidates_dataframe(candidates).head(5), use_container_width=True, hide_index=True)

elif page == "Upload Job Description":
    render_header("Upload Job Description", "Paste the role details and required skills.")
    default_text = ""
    title = st.text_input("Job Title", value="Machine Learning Engineer")
    description = st.text_area("Job Description", value=default_text, height=320)
    uploaded_jd = st.file_uploader("Or upload a TXT job description", type=["txt"])
    if uploaded_jd is not None:
        description = uploaded_jd.getvalue().decode("utf-8", errors="ignore")
        st.text_area("Uploaded Description Preview", value=description, height=220)

    if st.button("Save Job Description", type="primary"):
        if len(description.strip()) < 20:
            st.error("Please enter a meaningful job description.")
        else:
            try:
                saved = api.create_job_description(title.strip() or "Untitled Job", description.strip())
                st.success(f"Saved job description: {saved['title']}")
            except ApiError as exc:
                st.error(str(exc))

elif page == "Upload Resumes":
    render_header("Upload Resumes", "Upload multiple PDF, DOCX, or TXT resumes for analysis.")
    files = st.file_uploader("Resume Files", type=["pdf", "docx", "txt"], accept_multiple_files=True)
    if st.button("Analyze Uploaded Resumes", type="primary"):
        if not files:
            st.error("Select at least one resume.")
        else:
            try:
                result = api.upload_resumes(files)
                st.success(f"Uploaded and analyzed {result['uploaded_count']} resume(s).")
                st.dataframe(candidates_dataframe(result["candidates"]), use_container_width=True, hide_index=True)
            except ApiError as exc:
                st.error(str(exc))

elif page == "Ranking Dashboard":
    render_header("Ranking Dashboard", "Filter, sort, and export candidate rankings.")
    try:
        candidates = api.get_rankings()
        df = candidates_dataframe(candidates)
    except ApiError as exc:
        st.error(str(exc))
        df = pd.DataFrame()

    if df.empty:
        st.info("No candidates available yet.")
    else:
        min_score = st.slider("Minimum Score", 0, 100, 0)
        all_skills = sorted(
            {
                skill.strip()
                for value in df["Matched Skills"].dropna().tolist()
                for skill in value.split(",")
                if skill.strip()
            }
        )
        skill_filter = st.selectbox("Skill Filter", ["All Skills"] + all_skills)
        sort_desc = st.toggle("Sort by score descending", value=True)

        filtered = df[df["Match Score"] >= min_score]
        if skill_filter != "All Skills":
            filtered = filtered[filtered["Matched Skills"].str.contains(skill_filter, case=False, na=False)]
        filtered = filtered.sort_values("Match Score", ascending=not sort_desc)

        st.dataframe(filtered, use_container_width=True, hide_index=True)
        try:
            csv_bytes = api.export_csv()
            st.download_button("Download Ranked CSV", csv_bytes, "resume_rankings.csv", "text/csv")
        except ApiError as exc:
            st.error(str(exc))

elif page == "Candidate Details":
    render_header("Candidate Details", "Inspect explainable analysis for one candidate.")
    try:
        candidates = api.get_candidates()
    except ApiError as exc:
        st.error(str(exc))
        candidates = []

    if not candidates:
        st.info("Upload resumes first.")
    else:
        label_to_id = {
            f"#{row.get('ranking_position')} - {row.get('candidate_name')} ({row.get('match_score', 0):.1f})": row["id"]
            for row in candidates
        }
        selected = st.selectbox("Candidate", list(label_to_id.keys()))
        detail = api.get_candidate(label_to_id[selected])

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Final Score", f"{detail['final_score']:.1f}")
        col2.metric("Text Similarity", f"{detail['similarity_score']:.1f}")
        col3.metric("Skill Score", f"{detail['skill_score']:.1f}")
        col4.metric("Recommendation", detail["recommendation"])

        st.subheader(detail["candidate_name"])
        st.write(f"File: `{detail['file_name']}`")
        st.write(f"Ranking Position: `{detail.get('ranking_position')}`")

        skills_col, missing_col = st.columns(2)
        skills_col.subheader("Matched Skills")
        skills_col.write(", ".join(detail["matched_skills"]) or "None")
        missing_col.subheader("Missing Skills")
        missing_col.write(", ".join(detail["missing_skills"]) or "None")

        st.subheader("Candidate Summary")
        st.text(detail["summary"])

        with st.expander("Score Breakdown"):
            st.write("Final score = 70% TF-IDF text similarity + 30% skill match percentage.")
            st.progress(min(int(detail["final_score"]), 100))

        with st.expander("Extracted Resume Text"):
            st.text_area("Resume Text", value=detail["resume_text"], height=360)

        with st.expander("Job Description"):
            jd = detail.get("job_description")
            st.text_area("Job Description Text", value=jd["description"] if jd else "", height=260)

elif page == "About Project":
    render_header("About Project")
    st.write(
        """
        This application ranks resumes against a job description using local NLP techniques.
        It extracts resume text, detects predefined skills, calculates TF-IDF cosine similarity,
        combines similarity and skill scores, and stores explainable results in SQLite.
        """
    )
    st.subheader("Scoring Formula")
    st.code("Final Score = (0.70 * Text Similarity) + (0.30 * Skill Match Percentage)")
    st.subheader("Backend Endpoints")
    st.write("POST /job-description, GET /job-description, POST /upload-resumes, GET /candidates, GET /candidates/{id}, GET /rankings, GET /export-csv")

