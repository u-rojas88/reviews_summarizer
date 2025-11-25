from __future__ import annotations
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import json


def _split_origins(value: str | List[str]) -> List[str]:
    if isinstance(value, list):
        return value
    v = value.strip()
    # Try JSON array first, e.g. ["http://localhost:5173"]
    if v.startswith("[") and v.endswith("]"):
        try:
            parsed = json.loads(v)
            if isinstance(parsed, list):
                return [str(x).strip() for x in parsed if str(x).strip()]
        except Exception:
            pass
    # Fallback to comma-separated list
    return [item.strip() for item in v.split(",") if item.strip()]


class Settings(BaseSettings):
    # Hugging Face Model (for local inference)
    hf_model_id: str = Field(
        default="Falconsai/text_summarization",
        alias="HF_MODEL_ID",
    )

    # CORS
    backend_cors_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost:5173"], alias="BACKEND_CORS_ORIGINS"
    )

    # Database
    database_url: str = Field(default="sqlite:////app/data/reviews.db", alias="DATABASE_URL")

    # Logging
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    # Local dataset
    dataset_url: str = Field(default="/app/backend/app/Gift_Cards_test.jsonl")

    def model_post_init(self, __context: dict) -> None:  # type: ignore[override]
        self.backend_cors_origins = _split_origins(self.backend_cors_origins)

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
