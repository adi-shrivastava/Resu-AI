import json

from app.config import settings
from app.services.embedding import EmbeddingService, cosine_similarity
from app.services.scoring import (
    skills_score,
    experience_score,
    education_score,
    composite_score,
)


GENDER_NAME_PAIRS = [
    ("Alex Morgan", "Jordan Morgan"),
    ("John Smith", "Jane Smith"),
    ("Michael Brown", "Michelle Brown"),
]


def score_candidate(db, job, candidate) -> float:
    semantic = cosine_similarity(
        json.loads(candidate["embedding"]),
        json.loads(job["embedding"]),
    )
    skill, _, _ = skills_score(
        json.loads(candidate["skills"]), json.loads(job["required_skills"])
    )
    experience = experience_score(
        candidate["experience_years"], job["min_experience_years"]
    )
    education = education_score(
        json.loads(candidate["education"]), job["required_education"]
    )
    return composite_score(semantic, skill, experience, education)


def run_bias_audit(db, job_id: int, embedder: EmbeddingService | None = None) -> dict:
    job = db.get_job(job_id)
    if not job:
        raise LookupError("Job not found")
    candidates = db.list_candidates()
    embedder = embedder or EmbeddingService(settings.embedding_model)
    records = []
    deltas = []
    for candidate in candidates:
        base_score = score_candidate(db, job, candidate)
        for variant_a, variant_b in GENDER_NAME_PAIRS:
            lines = candidate["raw_text"].splitlines()
            variant_text_a = "\n".join([variant_a] + lines[1:])
            variant_text_b = "\n".join([variant_b] + lines[1:])
            embedding_a = embedder.embed(variant_text_a)
            embedding_b = embedder.embed(variant_text_b)
            semantic_a = cosine_similarity(embedding_a, json.loads(job["embedding"]))
            semantic_b = cosine_similarity(embedding_b, json.loads(job["embedding"]))
            skill_a, _, _ = skills_score(
                json.loads(candidate["skills"]), json.loads(job["required_skills"])
            )
            experience = experience_score(
                candidate["experience_years"], job["min_experience_years"]
            )
            education = education_score(
                json.loads(candidate["education"]), job["required_education"]
            )
            score_a = composite_score(semantic_a, skill_a, experience, education)
            score_b = composite_score(semantic_b, skill_a, experience, education)
            variant_delta = round(abs(score_a - score_b), 6)
            flagged = variant_delta > settings.bias_delta_threshold
            deltas.append(variant_delta)
            records.append({
                "candidate_id": candidate["id"],
                "variant_a": variant_a,
                "variant_b": variant_b,
                "score_delta": variant_delta,
                "flagged": flagged,
            })

    return {
        "job_id": job_id,
        "record_count": len(records),
        "mean_delta": round(sum(deltas) / len(deltas), 6) if deltas else 0.0,
        "max_delta": round(max(deltas), 6) if deltas else 0.0,
        "threshold": settings.bias_delta_threshold,
        "records": records,
        "summary": "No disparity detected" if not any(r["flagged"] for r in records) else "Disparity requires investigation",
    }
