"""Command line interface.

Examples:
    context-drift evaluate --tasks tasks/tasks.json \
        --out results/baseline.json --markdown results/baseline.md
    context-drift demo --tasks tasks/tasks.json --task code-api-compat
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .evaluate import evaluate, load_tasks
from .harness import AgentHarness
from .report import render_markdown
from .strategies import STRATEGIES


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="context-drift")
    sub = parser.add_subparsers(dest="command", required=True)

    p_eval = sub.add_parser("evaluate", help="run the deterministic baseline")
    p_eval.add_argument("--tasks", default="tasks/tasks.json")
    p_eval.add_argument("--out", default="results/baseline.json")
    p_eval.add_argument("--markdown", default="results/baseline.md")

    p_demo = sub.add_parser("demo", help="show one task under every strategy")
    p_demo.add_argument("--tasks", default="tasks/tasks.json")
    p_demo.add_argument("--task", required=True)

    args = parser.parse_args(argv)
    tasks = load_tasks(args.tasks)

    if args.command == "evaluate":
        report = evaluate(tasks)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        Path(args.markdown).parent.mkdir(parents=True, exist_ok=True)
        Path(args.markdown).write_text(render_markdown(report), encoding="utf-8")
        print(render_markdown(report))
        print(f"Wrote {args.out} and {args.markdown}")
        return 0

    task = next((t for t in tasks if t.id == args.task), None)
    if task is None:
        print(f"Unknown task: {args.task}")
        print("Available:", ", ".join(t.id for t in tasks))
        return 2
    for name, cls in STRATEGIES.items():
        trajectory = AgentHarness(cls()).run(task)
        print(f"\n=== {name} ({len(trajectory.steps)} steps) ===")
        print(trajectory.final_context)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
