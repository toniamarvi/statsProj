from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    database_url: str = f"sqlite:///{BACKEND_DIR / 'statsproj.db'}"
    cors_origins: list[str] = ["http://localhost:5173"]

    # AI: "auto" uses Gemini when GEMINI_API_KEY is set, otherwise sample (demo) output.
    ai_mode: str = "auto"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"

    # Media: uploaded clips live here only until analyzed; evidence stills stay.
    media_dir: Path = BACKEND_DIR / "media"
    max_clip_seconds: float = 75.0  # "about 60 seconds", with some slack
    max_clip_mb: int = 300
    frames_per_clip: int = 8

    # NBA stats via nba_api (NBA.com). Season like "2026-27"; empty means the current season.
    nba_season: str = ""
    nba_timeout_sec: int = 30

    # Built frontend served at / when it exists (npm run build), for sharing one link.
    frontend_dist: Path = BACKEND_DIR.parent / "frontend" / "dist"


settings = Settings()
