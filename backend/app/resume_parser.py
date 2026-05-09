from io import BytesIO

import docx
import fitz
import pdfplumber

from .utils import normalize_text, validate_file_extension


def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    try:
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")
    except Exception:
        text_parts = []

    text = "\n".join(text_parts).strip()
    if text:
        return normalize_text(text)

    document = fitz.open(stream=file_bytes, filetype="pdf")
    try:
        return normalize_text("\n".join(page.get_text() for page in document))
    finally:
        document.close()


def extract_text_from_docx(file_bytes: bytes) -> str:
    document = docx.Document(BytesIO(file_bytes))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    table_text = []
    for table in document.tables:
        for row in table.rows:
            table_text.extend(cell.text for cell in row.cells)
    return normalize_text("\n".join(paragraphs + table_text))


def extract_text_from_upload(filename: str, file_bytes: bytes) -> str:
    extension = validate_file_extension(filename)
    if extension == ".pdf":
        text = extract_text_from_pdf(file_bytes)
    elif extension == ".docx":
        text = extract_text_from_docx(file_bytes)
    else:
        text = file_bytes.decode("utf-8", errors="ignore")

    text = normalize_text(text)
    if not text:
        raise ValueError(f"No readable text found in {filename}")
    return text

