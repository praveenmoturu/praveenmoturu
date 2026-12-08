"""Command line interface: `aifd chat`, `aifd ask`, `aifd engage`, `aifd serve`, `aifd search`."""

from __future__ import annotations

import argparse
import sys


def _print_replies(replies: list[dict]) -> None:
    for r in replies:
        print(f"\n===== {r['name']} [{r['provider']}] =====\n")
        print(r["content"])
        if r["sources"]:
            print("\nSources: " + "; ".join(f"[{s['n']}] {s['citation']}" for s in r["sources"]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aifd", description="AI FDA & AI FDE agents")
    sub = parser.add_subparsers(dest="cmd", required=True)

    ask = sub.add_parser("ask", help="Ask a single question")
    ask.add_argument("message")
    ask.add_argument("--agent", choices=["auto", "fda", "fde", "both"], default="auto")

    engage = sub.add_parser("engage", help="Run a full FDA → FDE → FDA review engagement")
    engage.add_argument("brief")
    engage.add_argument("--no-review", action="store_true")

    chat = sub.add_parser("chat", help="Interactive chat")
    chat.add_argument("--agent", choices=["auto", "fda", "fde", "both"], default="auto")

    search = sub.add_parser("search", help="Search the AI knowledge base")
    search.add_argument("query")
    search.add_argument("-k", type=int, default=5)

    serve = sub.add_parser("serve", help="Run the web UI and API")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    args = parser.parse_args(argv)

    if args.cmd == "serve":
        import uvicorn

        uvicorn.run("aifd.server:app", host=args.host, port=args.port)
        return 0

    from .orchestrator import Orchestrator

    orch = Orchestrator()

    if args.cmd == "search":
        for r in orch.kb.search(args.query, top_k=args.k):
            print(f"{r.score:6.2f}  {r.chunk.citation()}")
        return 0

    if args.cmd == "ask":
        result = orch.chat(args.message, agent=args.agent)
        print(f"(routed to: {result['routed_to']})")
        _print_replies(result["replies"])
        return 0

    if args.cmd == "engage":
        _print_replies(orch.engagement(args.brief, review=not args.no_review)["steps"])
        return 0

    session_id = None
    print(f"AI FDA & AI FDE — provider: {orch.llm.name}. Prefix with /fda or /fde; Ctrl-D to exit.")
    while True:
        try:
            line = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        agent = args.agent
        for prefix in ("/fda", "/fde", "/both"):
            if line.startswith(prefix + " "):
                agent, line = prefix[1:], line[len(prefix) + 1 :]
        result = orch.chat(line, agent=agent, session_id=session_id)
        session_id = result["session_id"]
        _print_replies(result["replies"])


if __name__ == "__main__":
    sys.exit(main())
