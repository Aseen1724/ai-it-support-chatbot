"""Application configuration loaded from environment variables or defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    """Immutable runtime configuration for the IT support chatbot."""

    llm_provider: str = "offline"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    runbooks_dir: Path = _project_root() / "data" / "runbooks"
    feedback_db_path: Path = _project_root() / "data" / "feedback.db"
    eval_cases_path: Path = _project_root() / "eval" / "test_cases.json"
    retrieval_top_k: int = 3
    min_confidence_threshold: float = 0.45
    max_history_turns: int = 8
    app_host: str = "127.0.0.1"
    app_port: int = 8000


def get_settings(env_file: str | Path | None = None) -> Settings:
    """Load settings from environment variables (and optional .env file)."""
    if env_file is not None:
        load_dotenv(env_file, override=False)
    else:
        default_env = _project_root() / ".env"
        if default_env.exists():
            load_dotenv(default_env, override=False)

    root = _project_root()

    def _resolve_path(env_key: str, default_rel: Path) -> Path:
        raw = os.getenv(env_key, "").strip()
        if not raw:
            return default_rel
        p = Path(raw)
        return p if p.is_absolute() else root / p

    return Settings(
        llm_provider=os.getenv("LLM_PROVIDER", "offline").strip().lower(),
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip(),
        ollama_model=os.getenv("OLLAMA_MODEL", "llama3.1").strip(),
        runbooks_dir=_resolve_path("RUNBOOKS_DIR", root / "data" / "runbooks"),
        feedback_db_path=_resolve_path("FEEDBACK_DB_PATH", root / "data" / "feedback.db"),
        eval_cases_path=_resolve_path("EVAL_CASES_PATH", root / "eval" / "test_cases.json"),
        retrieval_top_k=int(os.getenv("RETRIEVAL_TOP_K", "3")),
        min_confidence_threshold=float(os.getenv("MIN_CONFIDENCE_THRESHOLD", "0.45")),
        max_history_turns=int(os.getenv("MAX_HISTORY_TURNS", "8")),
        app_host=os.getenv("APP_HOST", "127.0.0.1").strip(),
        app_port=int(os.getenv("APP_PORT", "8000")),
    )
