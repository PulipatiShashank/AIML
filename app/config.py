from __future__ import annotations

from functools import lru_cache
from typing import List, Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = Field(default="Legal Guide (Constitution of India)")

    # Server
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    reload: bool = Field(default=False)

    # CORS
    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost", "http://localhost:8000"]) 
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = Field(default_factory=lambda: ["GET", "POST", "OPTIONS"]) 
    cors_allow_headers: List[str] = Field(default_factory=lambda: ["*"])

    # Paths
    data_dir: str = Field(default="data")
    chroma_subdir: str = Field(default="chroma")
    models_subdir: str = Field(default="models")

    # Uploads
    max_upload_mb: int = Field(default=25)

    # Models
    local_model_filename: str = Field(default="Phi-3-mini-4k-instruct.Q4_0.gguf")
    model_max_tokens: int = Field(default=700)
    model_temperature: float = Field(default=0.1)
    model_threads: int = Field(default=4)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _parse_cors(cls, v: Any) -> Any:
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg] 