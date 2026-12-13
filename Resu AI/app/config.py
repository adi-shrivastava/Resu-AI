from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_provider: str = "openai"
    openai_api_key: str = ""
    gemini_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    database_path: str = "data/resumatch.db"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_upload_mb: int = 10
    semantic_weight: float = 0.45
    skills_weight: float = 0.30
    experience_weight: float = 0.15
    education_weight: float = 0.10
    bias_delta_threshold: float = 0.02


settings = Settings()
