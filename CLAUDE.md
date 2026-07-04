# CLAUDE.md — Open Logic Agent

Guidance for working on this repo with Claude Code.

## What this is
A Python CLI RAG agent grounded in the OpenLogic LaTeX textbook
(`github.com/OpenLogicProject/OpenLogic`, CC-BY-4.0). Agentic tool-use loop with
adaptive thinking, FTS5 keyword retrieval, and per-session working memory.
CLI now; web UI later. See `README.md` for the user-facing view.

## Architecture (where things live)
- `src/ola/cli.py` — argparse entrypoint: `setup | ask | chat | search | reindex`.
- `src/ola/config.py` — env + paths + model id + effort/max_tokens.
- `src/ola/corpus/` — `clone.py` (git), `latex.py` (LaTeX→text), `parse.py`
  (`.tex`→`SectionRecord`), `index.py` (build FTS5 `data/index.db`).
- `src/ola/retrieval.py` — `search(query, k)` (BM25) + `get_section(ref)`.
- `src/ola/memory.py` — session scratchpad `data/sessions/<id>.md`.
- `src/ola/tools.py` — Anthropic tool schemas + dispatch.
- `src/ola/prompts.py` — system prompt (grounding + CoT + citation rules).
- `src/ola/agent.py` — streamed tool-use loop with adaptive thinking.
- `data/` — gitignored: cloned corpus, index.db, sessions.

## OpenLogic corpus conventions (needed for parsing)
- Layout: `content/<part>/<chapter>/<section>.tex`.
- Per file: `% Part/Chapter/Section` header comments; `\olfileid{part}{chap}{sec}`
  (→ record id like `fol:syn:frm`); title `\olsection{...}`; environments
  `defn|thm|lem|prob|explain|intro`; labels `\ollabel{...}`.
- Custom macros to normalize: `!!{token}` (tokened term), `\printtoken{P}{word}`,
  `\tagitem{tag}{body}{}`, `\tagblock{...}`. Keep `$...$` math verbatim.
- Files without `\olsection` (container/index files) are skipped by the parser.

## Anthropic API notes (verified against the `claude-api` skill)
- **Before changing `agent.py`/`prompts.py`, re-read the `claude-api` skill.**
- Model `claude-opus-4-8`. **Extended thinking is adaptive**:
  `thinking={"type": "adaptive"}`. Do **NOT** use `budget_tokens` — it returns a
  400 on Opus 4.8/4.7 and Fable 5. Depth is set by
  `output_config={"effort": ...}` (`low|medium|high|xhigh|max`), from `OLA_EFFORT`.
- Do **not** pass `temperature`/`top_p`/`top_k` (removed on this model → 400).
- The loop **streams** (`client.messages.stream` + `get_final_message`) so long
  proofs don't hit HTTP timeouts. Each iteration appends the full assistant
  `response.content` (including thinking blocks) back to `messages` — required
  for the tool loop to continue.
- Tool loop: on `stop_reason == "tool_use"`, dispatch each `tool_use` block and
  return one user message of `tool_result` blocks; repeat until a non-tool turn.
- Phase 6 web augmentation uses Anthropic's native `web_search` server tool
  (type `web_search_20260209` on Opus 4.8) — gate it to fire only after
  `search_openlogic`.

## Conventions & constraints
- **Minimal deps:** `anthropic` (+ optional `rich`, `pytest`). Everything else is
  stdlib (`sqlite3`, `argparse`, `subprocess`, `pathlib`, `re`). Do not add a
  vector DB or embedding provider unless FTS5 recall is measurably insufficient —
  the embedding layer is a documented upgrade slot behind `retrieval.search`,
  not a default.
- Small cohesive files (<400 lines). Validate input at boundaries (user query,
  `.env`, subprocess results). Handle errors explicitly; never swallow.
- `latex.py` is a good-enough regex/brace-scanner normalizer, not a full LaTeX
  parser — its ceiling is marked with a `ponytail:` comment; upgrade only under
  real pressure.

## Running & testing
```bash
pip install -e ".[dev]"
ola setup                     # clone corpus + build index
ola search "compactness"      # retrieval smoke test (no API)
ola ask "..."                 # full agent (needs ANTHROPIC_API_KEY)
pytest                        # test_parse / test_retrieval / test_memory
```
`test_parse` / `test_retrieval` / `test_memory` run offline (no API key). They
monkeypatch `config.DB_PATH` / `config.SESSIONS_DIR` onto tmp paths.

## Roadmap
P0 scaffold → P1 ingestion → P2 retrieval+CLI → P3 memory → P4 tools →
P5 agent loop → P6 web augmentation → P7 web UI (reuses `agent.py`).
