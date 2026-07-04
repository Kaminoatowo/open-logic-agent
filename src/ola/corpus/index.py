"""Build the SQLite FTS5 full-text index from parsed sections."""
import sqlite3

from .. import config
from . import parse

SCHEMA = """
CREATE VIRTUAL TABLE sections USING fts5(
    id UNINDEXED,
    part UNINDEXED,
    chapter UNINDEXED,
    section UNINDEXED,
    title,
    labels,
    body,
    path UNINDEXED,
    body_raw UNINDEXED,
    tokenize='porter unicode61'
);
"""


def build() -> int:
    """(Re)build data/index.db from the cloned corpus. Returns section count."""
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not config.CONTENT_DIR.exists():
        raise RuntimeError(
            f"Corpus not found at {config.CONTENT_DIR}. Run: ola setup"
        )
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()
    con = sqlite3.connect(config.DB_PATH)
    try:
        con.execute(SCHEMA)
        n = 0
        for rec in parse.iter_sections(config.CONTENT_DIR):
            con.execute(
                "INSERT INTO sections "
                "(id, part, chapter, section, title, labels, body, path, body_raw) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (rec.id, rec.part, rec.chapter, rec.section, rec.title,
                 " ".join(rec.labels), rec.body_norm, str(rec.path), rec.body_raw),
            )
            n += 1
        con.commit()
    finally:
        con.close()
    return n
