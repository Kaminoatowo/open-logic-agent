"""Per-session working memory: an append-only markdown scratchpad on disk.

The agent uses this to track goals, sub-goals, discovered lemmas, and proof
steps across turns. Sessions are just files, so they're inspectable and resumable.
"""
import re
from datetime import datetime, timezone

from . import config


def _path(session: str):
    config.SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", session) or "default"
    return config.SESSIONS_DIR / f"{safe}.md"


def append(session: str, note: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with _path(session).open("a", encoding="utf-8") as f:
        f.write(f"- [{ts}] {note}\n")
    return "saved"


def read(session: str) -> str:
    p = _path(session)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def clear(session: str) -> str:
    p = _path(session)
    if p.exists():
        p.unlink()
    return "cleared"
