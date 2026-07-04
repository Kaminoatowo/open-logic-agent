"""Command-line entrypoint: setup | ask | chat | search | reindex."""
import argparse
import sys

from . import config, memory, retrieval
from .corpus import clone, index


def _print_tool(name, tin):
    arg = tin.get("query") or tin.get("ref") or tin.get("note") or ""
    sys.stderr.write(f"  · {name}({str(arg)[:60]})\n")
    sys.stderr.flush()


def cmd_setup(args):
    print("Cloning OpenLogic corpus…")
    clone.ensure(update=args.update)
    print("Building index…")
    n = index.build()
    print(f"Indexed {n} sections → {config.DB_PATH}")


def cmd_reindex(args):
    n = index.build()
    print(f"Indexed {n} sections.")


def cmd_search(args):
    hits = retrieval.search(args.query, args.k)
    if not hits:
        print("No results.")
        return
    for h in hits:
        print(f"\n[{h.id}] {h.title}\n  {h.citation}\n  {h.snippet}")


def cmd_ask(args):
    session = "_ask"
    if args.fresh:
        memory.clear(session)
    # Lazy import: only `ask`/`chat` need the anthropic SDK + API key.
    from . import agent
    agent.run(args.question, session, on_tool=_print_tool)


def cmd_chat(args):
    from . import agent
    session = args.session
    print(f"Open Logic Agent — session '{session}'. Type /exit to quit.")
    history = []
    while True:
        try:
            user = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            continue
        if user in ("/exit", "/quit"):
            break
        _, history = agent.run(user, session, history=history, on_tool=_print_tool)


def main():
    # Windows consoles default to cp1252; LaTeX/Unicode in answers and citations
    # would raise UnicodeEncodeError. Force UTF-8 output where supported.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    p = argparse.ArgumentParser(prog="ola", description="Open Logic Agent")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("setup", help="Clone the corpus and build the index.")
    s.add_argument("--update", action="store_true", help="git pull if already cloned.")
    s.set_defaults(func=cmd_setup)

    s = sub.add_parser("reindex", help="Rebuild the index from the cloned corpus.")
    s.set_defaults(func=cmd_reindex)

    s = sub.add_parser("search", help="Raw retrieval (no model call).")
    s.add_argument("query")
    s.add_argument("-k", type=int, default=5)
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("ask", help="One-shot question.")
    s.add_argument("question")
    s.add_argument("--fresh", action="store_true", help="Clear ephemeral memory first.")
    s.set_defaults(func=cmd_ask)

    s = sub.add_parser("chat", help="Interactive session with working memory.")
    s.add_argument("--session", default="default")
    s.set_defaults(func=cmd_chat)

    args = p.parse_args()
    try:
        args.func(args)
    except RuntimeError as e:  # config / setup errors — show the message, not a trace
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
