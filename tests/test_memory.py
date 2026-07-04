from ola import config, memory


def test_memory_roundtrip_and_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SESSIONS_DIR", tmp_path)

    memory.append("s1", "goal: prove unique readability")
    memory.append("s1", "found lemma: formation sequences")
    txt = memory.read("s1")
    assert "goal: prove unique readability" in txt
    assert "found lemma: formation sequences" in txt

    # Independent sessions don't bleed.
    assert memory.read("s2") == ""

    memory.clear("s1")
    assert memory.read("s1") == ""
