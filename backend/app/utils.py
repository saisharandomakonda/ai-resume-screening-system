import re
from pathlib import Path
from typing import Iterable, List


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


SKILLS = [
    "Python",
    "Java",
    "C++",
    "SQL",
    "Machine Learning",
    "Deep Learning",
    "NLP",
    "React",
    "Node.js",
    "FastAPI",
    "Flask",
    "Django",
    "AWS",
    "Docker",
    "Git",
    "HTML",
    "CSS",
    "JavaScript",
    "TypeScript",
    "Cybersecurity",
    "Data Analysis",
    "Pandas",
    "NumPy",
    "TensorFlow",
    "PyTorch",
    "Linux",
]


def normalize_text(text: str) -> str:
    text = text.replace("\x00", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    text = "\n".join(line for line in lines if line)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def validate_file_extension(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported file format '{suffix}'. Allowed formats: {allowed}")
    return suffix


def split_csv(value: str | None) -> List[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def join_csv(values: Iterable[str]) -> str:
    return ", ".join(values)


def infer_candidate_name(filename: str, resume_text: str) -> str:
    lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
    for line in lines[:5]:
        if len(line.split()) <= 5 and not any(char.isdigit() for char in line):
            cleaned = re.sub(r"[^A-Za-z .'-]", "", line).strip()
            if cleaned and len(cleaned) >= 3:
                return cleaned
    return Path(filename).stem.replace("_", " ").replace("-", " ").title()
