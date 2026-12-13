import io
import re
from pypdf import PdfReader
from docx import Document

from app.models import Education, ParsedResume
from app.skills import SKILLS


def extract_text(filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if lower.endswith(".docx"):
        document = Document(io.BytesIO(content))
        parts = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    if lower.endswith(".txt"):
        return content.decode("utf-8", errors="replace")
    raise ValueError("Unsupported resume format. Use PDF, DOCX, or TXT.")


def extract_skills(text: str) -> list[str]:
    lowered = text.lower()
    found = []
    for skill in SKILLS:
        if re.search(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", lowered):
            found.append(skill)
    return sorted(set(found))


def extract_experience(text: str) -> float:
    lowered = text.lower()
    durations = re.findall(
        r"\b(\d+(?:\.\d+)?)\s*(year|years|yr|yrs|month|months|mos?)\b",
        lowered,
    )
    months = sum(
        float(number) * (12 if unit.startswith(("year", "yr")) else 1)
        for number, unit in durations
    )
    if months:
        return round(months / 12, 1)

    years = re.findall(
        r"(?:from\s+)?(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)?\s*"
        r"(20\d{2})\s*(?:-|to)\s*(20\d{2}|present|current)",
        lowered,
    )
    spans = []
    import datetime
    current_year = datetime.datetime.now().year
    for start, end in years:
        spans.append(max(0, (current_year if end in {"present", "current"} else int(end)) - int(start)))
    return round(max(spans, default=0.0), 1)


def extract_education(text: str) -> Education:
    lowered = text.lower()
    degree_patterns = [
        ("phd", ["phd", "doctor of"]),
        ("master", ["m.tech", "mtech", "m.sc", "msc", "master", "mba", "mca"]),
        ("bachelor", ["b.tech", "btech", "b.e.", "be ", "bachelor", "b.sc", "bsc", "bca"]),
        ("associate", ["associate"]),
    ]
    degree = ""
    for label, terms in degree_patterns:
        if any(term in lowered for term in terms):
            degree = label
            break

    field = ""
    for candidate in ("computer science", "data science", "information technology",
                      "software engineering", "business", "artificial intelligence"):
        if candidate in lowered:
            field = candidate
            break

    institution = ""
    institution_patterns = re.findall(
        r"\b(?:university|institute|college)\b[^\n,.]{0,60}", lowered
    )
    if institution_patterns:
        institution = institution_patterns[0].strip()

    return Education(degree=degree, field=field, institution=institution)


def extract_name(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return "Unknown Candidate"
    first = lines[0]
    if len(first) <= 80 and not re.search(r"[@:/]|resume|curriculum", first.lower()):
        return first
    email_match = re.search(r"[\w.+-]+@[\w.-]+\.\w+", text)
    if email_match:
        return email_match.group(0).split("@")[0].replace(".", " ").title()
    return "Unknown Candidate"


def parse_resume(filename: str, content: bytes) -> ParsedResume:
    text = extract_text(filename, content).strip()
    if len(text) < 20:
        raise ValueError("Text extraction failed or the resume has too little text.")
    return ParsedResume(
        candidate_name=extract_name(text),
        raw_text=text,
        skills=extract_skills(text),
        experience_years=extract_experience(text),
        education=extract_education(text),
        source_file_ref=filename,
    )
