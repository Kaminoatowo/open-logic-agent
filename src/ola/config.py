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

MODEL = os.environ.get("OLA_MODEL", "claude-opus-4-8")
# Opus 4.8 uses adaptive thinking; depth is controlled by effort, not a token budget.
EFFORT = os.environ.get("OLA_EFFORT", "high")  # low | medium | high | xhigh | max
MAX_TOKENS = int(os.environ.get("OLA_MAX_TOKENS", "16000"))


def api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set — add it to .env")
    return key
