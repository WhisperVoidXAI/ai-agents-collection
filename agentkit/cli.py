"""Command-line interface.

python -m agentkit list [--category business] [--markdown]
python -m agentkit show invoice-processor
python -m agentkit run invoice-processor                         # bundled example input
python -m agentkit run invoice-processor --input my_invoice.txt
python -m agentkit run resume-optimizer --input resume=cv.txt --input job=posting.txt
python -m agentkit run grammar-corrector --text "their going to the office tomorow"
python -m agentkit run personal-knowledge-base --question "What is RAG?"
python -m agentkit run smart-reminders --as-of 2025-03-20
python -m agentkit run invoice-processor --mock                  # offline, no API key
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from agentkit.llm import MissingAPIKeyError, get_llm
from agentkit.registry import CATEGORIES, find_agent, load_agents
from agentkit.runner import run_agent


def _parse_inputs(agent, values: list[str]) -> dict[str, Path]:
    names = list(agent.inputs)
    files = {}
    for i, value in enumerate(values):
        name, sep, path = value.partition("=")
        if sep and name in agent.inputs:
            files[name] = Path(path)
        elif i < len(names):
            files[names[i]] = Path(value)
        else:
            raise SystemExit(f"error: {agent.slug} takes {len(names)} input(s): {', '.join(names)}")
    return files


def cmd_list(args) -> None:
    agents = [a for a in load_agents() if not args.category or a.category == args.category]
    if args.markdown:
        for category, title in CATEGORIES.items():
            group = [a for a in agents if a.category == category]
            if group:
                print(f"\n### {title}\n\n| Agent | What it does | Type |\n|---|---|---|")
                for a in group:
                    kind = "LLM" if a.kind == "llm" else ("rule-based" if not _uses_llm(a) else "RAG")
                    print(f"| [`{a.slug}`](agents/{a.category}/{a.slug}) | {a.description} | {kind} |")
        return
    width = max(len(a.slug) for a in agents)
    current = None
    for a in agents:
        if a.category != current:
            current = a.category
            print(f"\n{CATEGORIES.get(current, current)}")
        print(f"  {a.slug:<{width}}  {a.description}")
    print(f"\n{len(agents)} agents")


def _uses_llm(agent) -> bool:
    return agent.kind == "llm" or getattr(agent.module(), "USES_LLM", False)


def cmd_show(args) -> None:
    agent = find_agent(args.agent)
    print(f"{agent.name} ({agent.slug}) — {CATEGORIES[agent.category]}\n{agent.description}\n")
    print("Inputs: " + ", ".join(f"{n} (example: {f})" for n, f in agent.inputs.items()))
    if agent.kind == "llm":
        print(f"Temperature: {agent.temperature}\n\n--- prompt ---\n{agent.prompt}\n\n--- output schema ---")
        print((agent.folder / "schema.json").read_text(encoding="utf-8"))


def cmd_run(args) -> int:
    agent = find_agent(args.agent)
    try:
        llm = get_llm(mock=args.mock or (agent.kind == "python" and not _uses_llm(agent)))
    except MissingAPIKeyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    options = {}
    if args.question:
        options["question"] = args.question
    if args.as_of:
        options["today"] = date.fromisoformat(args.as_of)
    result = run_agent(agent, llm, _parse_inputs(agent, args.input), args.text, **options)
    out_dir = args.output_dir or Path("outputs") / agent.slug
    json_path, md_path = result.save(out_dir)
    print(result.markdown)
    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    print(f"saved {json_path} and {md_path}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agentkit", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)  # fmt: skip
    parser.add_argument("-v", "--verbose", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list", help="list all agents")
    p.add_argument("--category", choices=list(CATEGORIES))
    p.add_argument("--markdown", action="store_true", help="print a Markdown catalogue")
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("show", help="show an agent's prompt, inputs and output schema")
    p.add_argument("agent")
    p.set_defaults(func=cmd_show)
    p = sub.add_parser("run", help="run an agent")
    p.add_argument("agent")
    p.add_argument("--input", "-i", action="append", default=[], help="input file (or name=path); repeatable")
    p.add_argument("--text", "-t", help="inline input text instead of a file")
    p.add_argument("--question", "-q", help="question for the knowledge-base agent")
    p.add_argument("--as-of", help="reference date YYYY-MM-DD for date-based agents (default: today)")
    p.add_argument("--output-dir", "-o", type=Path)
    p.add_argument("--mock", action="store_true", help="run offline with a mock model (no API key)")
    p.set_defaults(func=cmd_run)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass
    try:
        return args.func(args) or 0
    except (KeyError, ValueError, FileNotFoundError) as exc:
        print(f"error: {exc.args[0] if exc.args else exc}", file=sys.stderr)
        return 1
