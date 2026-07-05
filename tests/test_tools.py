from ola import config, tools


def test_tools_for_anthropic_shape():
    ts = tools.tools_for("anthropic")
    assert ts and all("input_schema" in t and "type" not in t for t in ts)
    names = {t["name"] for t in ts}
    assert {"search_openlogic", "read_section", "memory_append"} <= names


def test_tools_for_openai_shape():
    ts = tools.tools_for("openai")
    assert ts and all(t["type"] == "function" for t in ts)
    fn = ts[0]["function"]
    assert "name" in fn and "description" in fn and "parameters" in fn


def test_provider_inference():
    assert config.provider_for("claude-opus-4-8") == "anthropic"
    assert config.provider_for("gpt-4o") == "openai"
    assert config.provider_for("o4-mini") == "openai"


def test_reasoning_model_detection():
    assert config.is_reasoning_model("o4-mini")
    assert config.is_reasoning_model("gpt-5")
    assert not config.is_reasoning_model("gpt-4o")
