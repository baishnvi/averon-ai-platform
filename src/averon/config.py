"""Application configuration loaded from environment / .env."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings. All paths are resolved relative to the project root."""

    model_config = SettingsConfigDict(
        env_prefix="AVERON_",
        env_file=".env",
        extra="ignore",
    )

    data_dir: str = "data"
    log_level: str = "INFO"
    generator_backend: str = "stub"
    ollama_model: str = "llama3.2:3b"
    ollama_url: str = "http://localhost:11434"

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]

    @property
    def data_path(self) -> Path:
        p = Path(self.data_dir)
        if not p.is_absolute():
            p = self.project_root / p
        return p


def get_settings() -> Settings:
    return Settings()