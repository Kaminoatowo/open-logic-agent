"""Parse OpenLogic section .tex files into SectionRecords.

One leaf section file == one record. Files without \\olsection (container/index
files that just \\subfile others) are skipped.
"""
import re
from dataclasses import dataclass
from pathlib import Path

from .latex import normalize, read_braced


@dataclass
class SectionRecord:
    id: str            # olfileid joined, e.g. "fol:syn:frm"
    part: str
    chapter: str
    section: str
    title: str
    labels: list[str]
    path: Path
    body_norm: str
    body_raw: str


_OLFILEID = re.compile(r"\\olfileid\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}")
_LABELS = re.compile(r"\\ollabel\{([^}]*)\}")


def _header(text: str, key: str) -> str:
    m = re.search(rf"^%\s*{key}:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def parse_text(text: str, path) -> SectionRecord | None:
    if "\\olsection" not in text:
        return None
    title = normalize(read_braced(text, "olsection") or "").strip()
    part = _header(text, "Part")
    chapter = _header(text, "Chapter")
    section = _header(text, "Section")
    m = _OLFILEID.search(text)
    if m:
        id_ = ":".join(g.strip() for g in m.groups())
    else:
        id_ = section or Path(path).stem
    labels = _LABELS.findall(text)
    return SectionRecord(
        id=id_, part=part, chapter=chapter, section=section, title=title,
        labels=labels, path=Path(path), body_norm=normalize(text), body_raw=text,
    )


def iter_sections(content_dir):
    for p in sorted(Path(content_dir).rglob("*.tex")):
        rec = parse_text(p.read_text(encoding="utf-8", errors="replace"), p)
        if rec is not None:
            yield rec
