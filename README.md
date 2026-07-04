# Open Logic Agent (ola)

A command-line AI agent that answers logic questions and helps you build and
verify formal proofs, grounded in **[The Open Logic Project](https://github.com/OpenLogicProject/OpenLogic)**
— an open-source, CC-BY-4.0 logic textbook.

`ola` is a retrieval-augmented ("wiki-LLM") agent scoped to the OpenLogic
corpus. It is *agentic*: it reasons step by step, decides on its own when to
search the textbook and what to look up, reads full sections when it needs a
whole proof, and keeps a working memory across a session so it can carry a
multi-step problem to completion.

## Features
- **Grounded answers.** Every substantive answer cites OpenLogic sections
  (part / chapter / section + label). No source, no claim.
- **Agentic retrieval.** The model decides whether to search and reformulates
  its own queries — not a fixed "embed the question, return top-k" pipeline.
- **Chain-of-thought.** Uses Claude adaptive (extended) thinking for real
  step-by-step reasoning.
- **Working memory.** A per-session scratchpad for sub-goals, lemmas, and proof
  steps; sessions are resumable.
- **Offline retrieval.** After first setup the SQLite full-text index works
  without network; only the model call needs the API.
- **Web augmentation** *(planned)*: pull external context, always starting from
  the OpenLogic grounding, with external results clearly marked.

## Requirements
- Python 3.11+
- `git` on PATH
- An Anthropic API key

## Install
```bash
git clone <this-repo> open-logic-agent
cd open-logic-agent
pip install -e .
cp .env.example .env   # then set ANTHROPIC_API_KEY
```

## Setup (one time)
Clone the OpenLogic corpus and build the search index:
```bash
ola setup
```
This clones OpenLogic into `data/OpenLogic/` and builds `data/index.db`.
Run `ola setup --update` to `git pull` new content, then `ola reindex`.

## Usage
```bash
# One-shot question
ola ask "What is the difference between validity and satisfiability?"

# Interactive session with persistent working memory
ola chat
ola chat --session proof-of-completeness   # named, resumable

# Inspect raw retrieval (no model call)
ola search "compactness theorem"
```

## How it works
1. **Ingestion** (`ola setup`): each OpenLogic section `.tex` file becomes one
   record — metadata from its header + `\olfileid`, title from `\olsection`,
   body normalized from LaTeX to readable text (math kept verbatim), indexed in
   SQLite FTS5.
2. **Agent loop** (`ola ask` / `chat`): Claude runs a streamed tool-use loop
   with adaptive thinking. Tools: `search_openlogic`, `read_section`,
   `memory_append/read/clear`. The system prompt requires it to consult the
   corpus before answering and to cite what it uses.

## Configuration (`.env`)
| Var | Default | Purpose |
|-----|---------|---------|
| `ANTHROPIC_API_KEY` | — | required |
| `OLA_MODEL` | `claude-opus-4-8` | model id |
| `OLA_EFFORT` | `high` | thinking depth: `low`\|`medium`\|`high`\|`xhigh`\|`max` |
| `OLA_MAX_TOKENS` | `16000` | max output tokens per turn |

## Attribution
Content retrieved and quoted comes from **The Open Logic Project**, licensed
**CC-BY-4.0**. `ola` surfaces citations so you can attribute correctly. This
tool is not affiliated with or endorsed by the Open Logic Project.

## License
Application code: MIT. Retrieved textbook content: CC-BY-4.0 (Open Logic Project).
