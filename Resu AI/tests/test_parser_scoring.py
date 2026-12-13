from app.parsers.resume_parser import parse_resume
from app.parsers.job_parser import parse_job
from app.services.scoring import skills_score, experience_score, education_score, composite_score


def test_resume_pdf_parser_rejects_small_file():
    try:
        parse_resume("resume.txt", b"short")
    except ValueError as exc:
        assert "too little text" in str(exc)
    else:
        raise AssertionError("Small resume text should be rejected")


def test_resume_parser_extracts_skills_and_experience():
    content = (
        b"Alex Candidate\nPython developer with Flask, SQL, and Docker.\n"
        b"Software Engineer\nWorked for 3 years and 6 months.\n"
        b"B.Tech in Computer Science"
    )
    parsed = parse_resume("resume.txt", content)
    assert "python" in parsed.skills
    assert "sql" in parsed.skills
    assert parsed.experience_years >= 3


def test_job_parser_separates_required_and_preferred_skills():
    parsed = parse_job(
        raw_text=(
            "Python Backend Developer\nRequired: Python, FastAPI, PostgreSQL. "
            "Minimum 2 years experience. Nice-to-have: Docker and Kubernetes."
        )
    )
    assert "python" in parsed.required_skills
    assert "docker" in parsed.preferred_skills
    assert parsed.min_experience_years == 2


def test_scoring_components_and_composite():
    skill, matched, missing = skills_score(
        ["python", "sql"], ["python", "sql", "docker"]
    )
    assert round(skill, 2) == 0.67
    assert matched == ["python", "sql"]
    assert missing == ["docker"]
    assert experience_score(5, 3) == 1.0
    assert education_score({"degree": "master"}, "bachelor") == 1.0
    composite = composite_score(0.8, 0.67, 1.0, 1.0)
    assert 0 <= composite <= 1
