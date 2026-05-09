import re
from collections import Counter
from typing import Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .utils import SKILLS, normalize_text


def calculate_text_similarity(resume_text: str, job_description: str) -> float:
    resume_text = normalize_text(resume_text)
    job_description = normalize_text(job_description)
    if not resume_text or not job_description:
        return 0.0

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    matrix = vectorizer.fit_transform([resume_text, job_description])
    tfidf_score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)

    jd_terms = _important_terms(job_description)
    resume_terms = _important_terms(resume_text)
    if not jd_terms:
        return round(tfidf_score, 2)

    covered_terms = sum(min(resume_terms.get(term, 0), count) for term, count in jd_terms.items())
    coverage_score = (covered_terms / sum(jd_terms.values())) * 100
    blended_score = (0.65 * tfidf_score) + (0.35 * coverage_score)

    # TF-IDF cosine values for short resumes rarely approach 100. Calibrate the
    # blended text score so it remains useful on an HR-facing 0-100 scale.
    calibrated_score = min((blended_score / 35) * 100, 100)
    return round(calibrated_score, 2)


def _important_terms(text: str) -> Counter:
    stop_words = {
        "and",
        "are",
        "for",
        "the",
        "with",
        "using",
        "include",
        "includes",
        "candidate",
        "experience",
        "responsibilities",
        "preferred",
        "strong",
        "role",
        "job",
        "build",
        "building",
        "services",
    }
    tokens = re.findall(r"[a-zA-Z][a-zA-Z+#.]{2,}", text.lower())
    return Counter(token for token in tokens if token not in stop_words)


def extract_skills(text: str) -> List[str]:
    normalized = f" {text.lower()} "
    found = []
    for skill in SKILLS:
        skill_lower = skill.lower()
        if re.search(rf"(?<![a-z0-9+#.]){re.escape(skill_lower)}(?![a-z0-9+#.])", normalized):
            found.append(skill)
    return found


def calculate_skill_score(resume_skills: List[str], jd_skills: List[str]) -> float:
    if not jd_skills:
        return 100.0 if resume_skills else 0.0
    return (len(set(resume_skills) & set(jd_skills)) / len(set(jd_skills))) * 100


def recommendation_from_score(score: float) -> str:
    if score >= 75:
        return "Strong Fit"
    if score >= 50:
        return "Moderate Fit"
    return "Weak Fit"


def generate_summary(
    candidate_name: str,
    final_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    similarity_score: float,
) -> str:
    recommendation = recommendation_from_score(final_score)
    top_matches = ", ".join(matched_skills[:8]) if matched_skills else "no direct listed skills"
    missing = ", ".join(missing_skills[:8]) if missing_skills else "no major listed skills"

    strong_point = (
        f"{candidate_name} shows alignment with the role through {top_matches}."
        if matched_skills
        else f"{candidate_name} has limited direct overlap with the predefined job skills."
    )
    gap = (
        f"Important gaps include {missing}."
        if missing_skills
        else "The resume covers the listed skills found in the job description."
    )
    fit = (
        f"Overall fit is {recommendation.lower()} with a final score of {final_score:.1f}/100 "
        f"and text similarity of {similarity_score:.1f}/100."
    )
    return f"Strong points: {strong_point}\nMissing skills: {gap}\nOverall fit: {fit}"


def analyze_resume(candidate_name: str, resume_text: str, job_description: str) -> Dict[str, object]:
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)
    matched_skills = sorted(set(resume_skills) & set(jd_skills), key=SKILLS.index)
    missing_skills = sorted(set(jd_skills) - set(resume_skills), key=SKILLS.index)

    similarity_score = calculate_text_similarity(resume_text, job_description)
    skill_score = calculate_skill_score(resume_skills, jd_skills)
    final_score = (0.70 * similarity_score) + (0.30 * skill_score)

    return {
        "similarity_score": round(similarity_score, 2),
        "skill_score": round(skill_score, 2),
        "final_score": round(final_score, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "summary": generate_summary(candidate_name, final_score, matched_skills, missing_skills, similarity_score),
        "recommendation": recommendation_from_score(final_score),
    }
