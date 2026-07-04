"""LaTeX -> readable text normalization for OpenLogic section files.

The goal is keyword-searchable, roughly-readable text — not perfect prose.
Inline math ($...$) is kept verbatim; Claude reads LaTeX math natively.

ponytail: regex/brace-scanner normalizer, ceiling = won't handle deeply nested
custom macros or unusual bracket-arg macros. Upgrade to a real LaTeX tokenizer
only if retrieval quality demands it.
"""
import re

# Macros whose braced args we keep (name -> list of arg indices to keep).
_KEEP_ARG = [
    ("printtoken", [1]),   # \printtoken{P}{formula} -> "formula"
    ("tagitem", [1]),      # \tagitem{tag}{body}{else} -> "body"
    ("emph", [0]),
    ("textbf", [0]),
    ("textit", [0]),
    ("texttt", [0]),
    ("text", [0]),
    ("mathit", [0]),
    ("mathrm", [0]),
]
# Macros dropped entirely, args included.
_DROP = ["ollabel", "olfileid", "olsection", "index", "hypersetup"]

_COMMENT = re.compile(r"(?<!\\)%.*")
_DOCCLASS = re.compile(r"\\(?:documentclass|usepackage)(?:\[[^\]]*\])?\{[^}]*\}")
_BEGIN = re.compile(r"\\begin\{[A-Za-z*]+\}(?:\[([^\]]*)\])?")
_END = re.compile(r"\\end\{[A-Za-z*]+\}")
_TOKEN = re.compile(r"!!\^?\{([^}]*)\}")
_SPACING = re.compile(r"\\(?:,|;|:|!|quad|qquad)\b|\\\\")
_WS = re.compile(r"[ \t]+")
_NL = re.compile(r"\n{3,}")


def _read_braced_group(s: str, i: int) -> tuple[str, int]:
    """s[i] must be '{'. Return (inner_content, index_after_closing_brace)."""
    depth = 0
    start = i
    while i < len(s):
        c = s[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1:i], i + 1
        i += 1
    return s[start + 1:], len(s)  # unbalanced: take the rest


def read_braced(text: str, macro: str) -> str | None:
    """Return the first balanced {...} argument of \\macro, or None."""
    tok = "\\" + macro
    i = text.find(tok)
    if i < 0:
        return None
    j = i + len(tok)
    while j < len(text) and text[j] in " \t":
        j += 1
    if j >= len(text) or text[j] != "{":
        return None
    content, _ = _read_braced_group(text, j)
    return content


def _process_macro(text: str, name: str, keep: list[int]) -> str:
    """Replace \\name{a}{b}... with the kept args joined by a space."""
    tok = "\\" + name
    out: list[str] = []
    i, n, L = 0, len(text), len(tok)
    while i < n:
        # Match \name only at a word boundary so \text doesn't match \textbf.
        if text.startswith(tok, i) and (i + L >= n or not text[i + L].isalpha()):
            j = i + L
            args: list[str] = []
            while j < n and text[j] == "{":
                content, j = _read_braced_group(text, j)
                args.append(content)
            out.append(" ".join(args[k] for k in keep if k < len(args)))
            i = j
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def normalize(text: str) -> str:
    text = _COMMENT.sub("", text)
    text = _DOCCLASS.sub("", text)
    # Environment markers: keep the optional [Title] of \begin, drop \end.
    text = _BEGIN.sub(lambda m: (m.group(1) + ". ") if m.group(1) else " ", text)
    text = _END.sub(" ", text)
    for name, keep in _KEEP_ARG:
        text = _process_macro(text, name, keep)
    for name in _DROP:
        text = _process_macro(text, name, [])
    text = _TOKEN.sub(lambda m: m.group(1), text)
    text = text.replace("\\item", "\n- ").replace("\\dots", "…").replace("\\ldots", "…")
    text = _SPACING.sub(" ", text)
    text = text.replace("~", " ")
    text = _WS.sub(" ", text)
    text = _NL.sub("\n\n", text)
    return text.strip()
