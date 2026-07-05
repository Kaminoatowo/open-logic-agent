"""Agent-facing tool definitions (provider-neutral) and their dispatch."""
from . import memory, retrieval

_TOOLS = [
    {
        "name": "search_openlogic",
        "description": (
            "Full-text search the OpenLogic textbook. Returns ranked section "
            "snippets with ids and citations. Use this to find where a topic, "
            "definition, theorem, or proof lives before you answer. Reformulate "
            "with synonyms if the first query misses."
        ),
        "schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords or phrase."},
                "k": {"type": "integer", "description": "Max results (default 5)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "read_section",
        "description": (
            "Read a full OpenLogic section by its id (e.g. 'fol:syn:frm'), a "
            "label (e.g. 'defn:terms'), a section name, or path fragment. Use "
            "after search to get the complete definition or proof. Set raw=true "
            "for the original LaTeX."
        ),
        "schema": {
            "type": "object",
            "properties": {
                "ref": {"type": "string", "description": "id, label, section, or path."},
                "raw": {"type": "boolean", "description": "Return raw LaTeX."},
            },
            "required": ["ref"],
        },
    },
    {
        "name": "memory_append",
        "description": (
            "Append a note to your working memory for this session (the goal, "
            "sub-goals, discovered lemmas, intermediate proof steps)."
        ),
        "schema": {
            "type": "object",
            "properties": {"note": {"type": "string"}},
            "required": ["note"],
        },
    },
    {
        "name": "memory_read",
        "description": "Read back all working-memory notes for this session.",
        "schema": {"type": "object", "properties": {}},
    },
    {
        "name": "memory_clear",
        "description": "Clear the working memory for this session.",
        "schema": {"type": "object", "properties": {}},
    },
]


def tools_for(provider: str) -> list[dict]:
    """Render the neutral tool defs in the provider's expected schema shape."""
    if provider == "anthropic":
        return [
            {"name": t["name"], "description": t["description"], "input_schema": t["schema"]}
            for t in _TOOLS
        ]
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["schema"],
            },
        }
        for t in _TOOLS
    ]


def dispatch(name: str, tin: dict, session: str) -> str:
    if name == "search_openlogic":
        hits = retrieval.search(tin["query"], int(tin.get("k", 5)))
        if not hits:
            return "No results. Try different keywords."
        return "\n\n".join(
            f"[{h.id}] {h.title}\n  {h.citation}\n  {h.snippet}" for h in hits
        )
    if name == "read_section":
        sec = retrieval.get_section(tin["ref"])
        if not sec:
            return f"No section found for '{tin['ref']}'."
        body = sec["body_raw"] if tin.get("raw") else sec["body"]
        return f"# {sec['title']}\n({sec['citation']})  id={sec['id']}\n\n{body}"
    if name == "memory_append":
        return memory.append(session, tin["note"])
    if name == "memory_read":
        return memory.read(session) or "(working memory is empty)"
    if name == "memory_clear":
        return memory.clear(session)
    return f"Unknown tool: {name}"
