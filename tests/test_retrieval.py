import sqlite3

from ola import config, retrieval
from ola.corpus.index import SCHEMA


def _seed(db):
    con = sqlite3.connect(db)
    con.execute(SCHEMA)
    con.execute(
        "INSERT INTO sections "
        "(id, part, chapter, section, title, labels, body, path, body_raw) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        ("fol:syn:unique", "first-order-logic", "syntax-and-semantics",
         "unique-readability", "Unique Readability", "thm:unique",
         "Every formula has a unique parse tree, proved by induction.",
         "p.tex", "raw latex"),
    )
    con.commit()
    con.close()


def test_search_finds_section(tmp_path, monkeypatch):
    db = tmp_path / "index.db"
    _seed(db)
    monkeypatch.setattr(config, "DB_PATH", db)

    hits = retrieval.search("unique readability formula", 5)
    assert hits and hits[0].id == "fol:syn:unique"
    assert "syntax-and-semantics" in hits[0].citation


def test_get_section_by_id_and_label(tmp_path, monkeypatch):
    db = tmp_path / "index.db"
    _seed(db)
    monkeypatch.setattr(config, "DB_PATH", db)

    assert retrieval.get_section("fol:syn:unique")["title"] == "Unique Readability"
    assert retrieval.get_section("thm:unique")["id"] == "fol:syn:unique"
    assert retrieval.get_section("nonexistent") is None
