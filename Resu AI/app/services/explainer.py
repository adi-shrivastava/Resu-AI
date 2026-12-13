import httpx

from app.config import settings


class ExplanationService:
    def explain(self, candidate_name: str, result: dict) -> tuple[str, str]:
        context = (
            f"Candidate: {candidate_name}\n"
            f"Composite score: {result['composite_score']:.3f}\n"
            f"Semantic: {result['semantic_score']:.3f}\n"
            f"Skills: {result['skills_score']:.3f}\n"
            f"Experience: {result['experience_score']:.3f}\n"
            f"Education: {result['education_score']:.3f}\n"
            f"Matched skills: {', '.join(result['matched_skills']) or 'None'}\n"
            f"Missing skills: {', '.join(result['missing_skills']) or 'None'}"
        )
        try:
            if settings.openai_api_key:
                text = self._openai(context)
                if text:
                    return text, "llm"
            if settings.gemini_api_key:
                text = self._gemini(context)
                if text:
                    return text, "llm"
        except Exception:
            pass
        return self._template(context, result), "fallback"

    @staticmethod
    def _openai(context: str) -> str:
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": settings.llm_model,
                "messages": [
                    {"role": "system", "content": "Explain resume-job fit using only the supplied score context."},
                    {"role": "user", "content": context},
                ],
                "temperature": 0.2,
            },
            timeout=15,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()

    @staticmethod
    def _gemini(context: str) -> str:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.llm_model}:generateContent"
        )
        response = httpx.post(
            url,
            params={"key": settings.gemini_api_key},
            json={"contents": [{"parts": [{"text": context}]}]},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    @staticmethod
    def _template(context: str, result: dict) -> str:
        score = result["composite_score"]
        band = "strong" if score >= 0.75 else "moderate" if score >= 0.50 else "weak"
        matched = ", ".join(result["matched_skills"]) or "No required skills"
        missing = ", ".join(result["missing_skills"]) or "No major required skills missing"
        return (
            f"This is a {band} fit. Matched skills: {matched}. "
            f"Missing skills: {missing}. "
            f"The score reflects semantic similarity ({result['semantic_score']:.2f}), "
            f"skills ({result['skills_score']:.2f}), experience "
            f"({result['experience_score']:.2f}), and education "
            f"({result['education_score']:.2f})."
        )
