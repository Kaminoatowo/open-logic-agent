"""Configuration: paths, model settings, and a tiny stdlib-only .env loader.

Paths are module attributes so tests can monkeypatch them (e.g. DB_PATH,
SESSIONS_DIR) without touching disk.
"""
import os
from pathlib import Path

# Repo root = three levels up from this file (src/ola/config.py -> repo root).
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
CORPUS_DIR = DATA_DIR / "OpenLogic"
CONTENT_DIR = CORPUS_DIR / "content"
DB_PATH = DATA_DIR / "index.db"
SESSIONS_DIR = DATA_DIR / "sessions"

OPENLOGIC_GIT = "https://github.com/OpenLogicProject/OpenLogic.git"


def _load_dotenv(path: Path) -> None:
    """Minimal .env reader; ponytail: no python-dotenv dependency for 8 lines."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip())


_load_dotenv(ROOT / ".env")

_CLAUDE_DEFAULT = "claude-opus-4-8"
_OPENAI_DEFAULT = "gpt-4o"

# Depth control: Anthropic effort, or OpenAI reasoning_effort (reasoning models only).
EFFORT = os.environ.get("OLA_EFFORT", "high")  # low | medium | high | xhigh | max
MAX_TOKENS = int(os.environ.get("OLA_MAX_TOKENS", "16000"))


def provider_for(model: str) -> str:
    """Which backend serves this model id."""
    return "anthropic" if model.startswith("claude") else "openai"


# Resolve model + provider. Provider is inferred from the model id unless
# OLA_PROVIDER overrides it; selecting OpenAI without a model gets a sane default.
MODEL = os.environ.get("OLA_MODEL", _CLAUDE_DEFAULT)
PROVIDER = os.environ.get("OLA_PROVIDER", "").strip().lower() or provider_for(MODEL)
if PROVIDER == "openai" and MODEL == _CLAUDE_DEFAULT:
    MODEL = _OPENAI_DEFAULT


def is_reasoning_model(model: str) -> bool:
    """OpenAI reasoning models accept reasoning_effort; plain chat models don't."""
    return model.startswith(("o1", "o3", "o4", "gpt-5"))


def openai_effort() -> str:
    """Map OLA_EFFORT onto OpenAI-valid reasoning_effort values."""
    return EFFORT if EFFORT in ("low", "medium", "high") else "high"


_KEY_VARS = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY"}


def require_key(provider: str) -> str:
    var = _KEY_VARS[provider]
    key = os.environ.get(var, "").strip()
    if not key:
        raise RuntimeError(f"{var} not set — add it to .env")
    return key
