import io
import re
from pypdf import PdfReader
from docx import Document

from app.models import ParsedJob
from app.skills import SKILLS
from app.parsers.resume_parser import extract_skills


def extract_job_text(raw_text: str = "", filename: str = "", content: bytes = b"") -> str:
    if raw_text:
        return raw_text.strip()
    if not filename:
        raise ValueError("Provide raw_text or an uploaded job file.")
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if filename.lower().endswith(".docx"):
        document = Document(io.BytesIO(content))
        return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()
    if filename.lower().endswith(".txt"):
        return content.decode("utf-8", errors="replace").strip()
    raise ValueError("Unsupported job format. Use PDF, DOCX, TXT, or pasted text.")


def parse_job(raw_text: str = "", filename: str = "", content: bytes = b"") -> ParsedJob:
    text = extract_job_text(raw_text, filename, content)
    if len(text) < 20:
        raise ValueError("The job description has too little text.")

    lowered = text.lower()
    all_skills = extract_skills(text)
    preferred_section = re.split(r"\b(?:preferred|nice.?to.?have|bonus)\b", lowered, maxsplit=1)
    required_skills = all_skills
    preferred_skills = []
    if len(preferred_section) > 1:
        required_skills = extract_skills(preferred_section[0])
        preferred_skills = [s for s in extract_skills(preferred_section[1]) if s not in required_skills]

    experience_match = re.search(
        r"(?:minimum|at least|minimum of)?\s*(\d+(?:\.\d+)?)\s*(?:\+)?\s*(?:years?|yrs?)",
        lowered,
    )
    min_experience = float(experience_match.group(1)) if experience_match else 0.0

    education = ""
    for term in ("phd", "master", "mba", "bachelor", "b.sc", "b.tech", "m.tech", "bca", "mca"):
        if term in lowered:
            education = term
            break

    title = ""
    title_match = re.search(r"(?:job title|position|role)\s*[:\-]\s*(.+)", text, re.I)
    if title_match:
        title = title_match.group(1).strip().splitlines()[0]
    else:
        title = next((line.strip() for line in text.splitlines() if line.strip()), "")[:100]

    return ParsedJob(
        raw_text=text,
        title=title,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        min_experience_years=min_experience,
        required_education=education,
    )
