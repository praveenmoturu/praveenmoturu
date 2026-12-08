import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"


def _env(name: str, default: str = "") -> str:
    value = os.getenv(name)
    return value if value else default


@dataclass
class Settings:
    provider: str = field(default_factory=lambda: _env("AIFD_PROVIDER", "auto").lower())
    openai_api_key: str = field(default_factory=lambda: _env("OPENAI_API_KEY"))
    openai_base_url: str = field(
        default_factory=lambda: _env("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    )
    openai_model: str = field(default_factory=lambda: _env("OPENAI_MODEL", "gpt-4o-mini"))
    anthropic_api_key: str = field(default_factory=lambda: _env("ANTHROPIC_API_KEY"))
    anthropic_model: str = field(
        default_factory=lambda: _env("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    )
    top_k: int = field(default_factory=lambda: int(_env("AIFD_TOP_K", "6")))
    knowledge_dir: Path = field(
        default_factory=lambda: Path(_env("AIFD_KNOWLEDGE_DIR", str(DEFAULT_KNOWLEDGE_DIR)))
    )
    temperature: float = field(default_factory=lambda: float(_env("AIFD_TEMPERATURE", "0.3")))
    max_tokens: int = field(default_factory=lambda: int(_env("AIFD_MAX_TOKENS", "2500")))
