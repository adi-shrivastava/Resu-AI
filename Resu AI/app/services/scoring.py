import json

from app.config import settings
from app.services.embedding import cosine_similarity


def skills_score(candidate_skills: list[str], required_skills: list[str]) -> tuple[float, list[str], list[str]]:
    if not required_skills:
        return 1.0, [], []
    candidate_set = {skill.lower() for skill in candidate_skills}
    required_set = {skill.lower() for skill in required_skills}
    matched = sorted(candidate_set & required_set)
    missing = sorted(required_set - candidate_set)
    return round(len(matched) / len(required_set), 6), matched, missing


def experience_score(candidate_years: float, required_years: float) -> float:
    if required_years <= 0:
        return 1.0
    return round(min(candidate_years / required_years, 1.0), 6)


def education_score(candidate_education: dict, required_education: str) -> float:
    if not required_education:
        return 1.0
    required = required_education.lower()
    candidate = str(candidate_education).lower()
    ranks = {"associate": 1, "bachelor": 2, "master": 3, "phd": 4}
    required_rank = ranks.get(required, 0)
    candidate_rank = 0
    for label, rank in ranks.items():
        if label in candidate:
            candidate_rank = rank
    if required_rank == 0:
        return 1.0 if required in candidate else 0.5
    if candidate_rank >= required_rank:
        return 1.0
    if candidate_rank > 0:
        return 0.6
    return 0.0


def composite_score(
    semantic: float,
    skill: float,
    experience: float,
    education: float,
) -> float:
    total = (
        semantic * settings.semantic_weight
        + skill * settings.skills_weight
        + experience * settings.experience_weight
        + education * settings.education_weight
    )
    return round(total, 6)


def rank_candidates(db, job_id: int) -> list[dict]:
    job = db.get_job(job_id)
    if not job:
        raise LookupError("Job not found")

    job_embedding = json.loads(job["embedding"])
    required_skills = json.loads(job["required_skills"])
    preferred_skills = json.loads(job["preferred_skills"])
    candidates = db.list_candidates()
    results = []

    for candidate in candidates:
        candidate_embedding = json.loads(candidate["embedding"])
        semantic = cosine_similarity(candidate_embedding, job_embedding)
        candidate_skills = json.loads(candidate["skills"])
        skill, matched, missing = skills_score(candidate_skills, required_skills)
        if preferred_skills:
            preferred_matches = sum(
                1 for skill in preferred_skills
                if skill in candidate_skills
            )
            skill = round(skill * 0.85 + (preferred_matches / len(preferred_skills)) * 0.15, 6)
        experience = experience_score(
            candidate["experience_years"], job["min_experience_years"]
        )
        education = education_score(
            json.loads(candidate["education"]), job["required_education"]
        )
        composite = composite_score(semantic, skill, experience, education)
        results.append({
            "candidate_id": candidate["id"],
            "candidate_name": candidate["name"],
            "semantic_score": semantic,
            "skills_score": skill,
            "experience_score": experience,
            "education_score": education,
            "composite_score": composite,
            "matched_skills": matched,
            "missing_skills": missing,
        })

    results.sort(key=lambda row: row["composite_score"], reverse=True)
    for rank, row in enumerate(results, start=1):
        row["rank"] = rank
    return results
