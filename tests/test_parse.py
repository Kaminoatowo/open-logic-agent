from ola.corpus.parse import parse_text

SAMPLE = r"""
% Part: first-order-logic
% Chapter: syntax-and-semantics
% Section: terms-formulas
\documentclass[../../../include/open-logic-section]{subfiles}
\begin{document}
\olfileid{fol}{syn}{frm}
\olsection{Terms and \printtoken{P}{formula}}
Once a first-order language is given, we can define \emph{terms} and !!{formula}s.
\begin{defn}[Terms]
\ollabel{defn:terms}
The set of terms is defined inductively.
\end{defn}
\end{document}
"""


def test_parse_metadata():
    rec = parse_text(SAMPLE, "x/terms-formulas.tex")
    assert rec is not None
    assert rec.id == "fol:syn:frm"
    assert rec.part == "first-order-logic"
    assert rec.section == "terms-formulas"
    assert rec.title == "Terms and formula"
    assert "defn:terms" in rec.labels


def test_parse_normalizes_macros():
    b = parse_text(SAMPLE, "x/terms-formulas.tex").body_norm
    assert "formulas" in b        # !!{formula}s -> formulas
    assert "terms" in b
    assert "\\emph" not in b
    assert "\\olfileid" not in b
    assert "\\begin" not in b
    assert "Terms" in b           # defn [Title] kept


def test_skips_container_files():
    assert parse_text("\\documentclass{x}\n\\subfile{a}", "syntax.tex") is None
