"""Retrieval over the FTS5 index: keyword search + full-section lookup."""
import re
import sqlite3
from dataclasses import dataclass

from . import config


@dataclass
class Hit:
    id: str
    title: str
    citation: str
    snippet: str


def _con() -> sqlite3.Connection:
    if not config.DB_PATH.exists():
        raise RuntimeError("Index not built. Run: ola setup")
    return sqlite3.connect(config.DB_PATH)


def _fts_query(q: str) -> str | None:
    """Turn a free-text query into a safe FTS5 OR-of-terms (recall-first; BM25 ranks)."""
    terms = re.findall(r"[A-Za-z0-9]+", q)
    if not terms:
        return None
    return " OR ".join(f'"{t}"' for t in terms)


def search(query: str, k: int = 5) -> list[Hit]:
    fq = _fts_query(query)
    if not fq:
        return []
    con = _con()
    try:
        rows = con.execute(
            "SELECT id, part, chapter, section, title, "
            "snippet(sections, 6, '[', ']', '…', 12) "
            "FROM sections WHERE sections MATCH ? "
            "ORDER BY bm25(sections) LIMIT ?",
            (fq, k),
        ).fetchall()
    finally:
        con.close()
    return [
        Hit(id=r[0], title=r[4], citation=f"{r[1]} › {r[2]} › {r[3]}", snippet=r[5])
        for r in rows
    ]


def get_section(ref: str) -> dict | None:
    """Look up a full section by id, then label, section name, or path substring."""
    cols = "SELECT id, part, chapter, section, title, body, body_raw FROM sections WHERE "
    con = _con()
    try:
        row = con.execute(cols + "id = ?", (ref,)).fetchone()
        if not row:
            row = con.execute(cols + "labels LIKE ?", (f"%{ref}%",)).fetchone()
        if not row:
            row = con.execute(cols + "section = ?", (ref,)).fetchone()
        if not row:
            row = con.execute(cols + "path LIKE ?", (f"%{ref}%",)).fetchone()
    finally:
        con.close()
    if not row:
        return None
    id_, part, chapter, section, title, body, body_raw = row
    return {
        "id": id_,
        "citation": f"{part} › {chapter} › {section}",
        "title": title,
        "body": body,
        "body_raw": body_raw,
    }
