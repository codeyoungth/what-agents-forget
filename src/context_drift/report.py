"""Render evaluation results as a small Markdown report."""

from __future__ import annotations


def render_markdown(report: dict) -> str:
    lines = [
        "# Context Drift — baseline report",
        "",
        "> Deterministic simulation over synthetic tasks. No model was called;",
        "> this is a context-layer baseline, not a model leaderboard.",
        "",
        "| Strategy | Constraint survival | Stale-fact rate | Recovery | Fact recall | Avg context tokens | Final success |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, data in report["strategies"].items():
        s = data["summary"]
        lines.append(
            f"| {name} | {s['constraint_survival']:.2f} | {s['stale_fact_rate']:.2f} "
            f"| {s['recovery_rate']:.2f} | {s['expected_fact_recall']:.2f} "
            f"| {s['avg_context_tokens']:.0f} | {s['final_success_rate']:.2f} |"
        )
    lines += [
        "",
        "## How to read this",
        "",
        "- **Constraint survival**: share of task constraints still visible in the final context.",
        "- **Stale-fact rate**: share of superseded facts still visible (lower is better).",
        "- **Recovery**: whether the recovery step after a tool failure is still visible.",
        "- **Fact recall**: share of expected facts visible in the final context.",
        "- **Final success**: all of the above perfect, within budget.",
        "",
        "Scoring is substring-based: if it is not in the context, the agent cannot use it.",
        "",
    ]
    return "\n".join(lines)
