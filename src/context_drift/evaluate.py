"""Deterministic evaluation of context strategies.

Scoring is substring-based on purpose: if a fact or constraint is not in
the rendered context, the agent cannot use it. This measures the context
layer, not a model's intelligence.
"""

from __future__ import annotations

import json
from pathlib import Path

from .harness import AgentHarness
from .models import Budget, Task
from .strategies import STRATEGIES, estimate_tokens


def load_tasks(path: str | Path) -> list[Task]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Task.from_dict(item) for item in data["tasks"]]


def _fraction_present(context: str, needles: tuple[str, ...]) -> float:
    if not needles:
        return 1.0
    return sum(1 for n in needles if n in context) / len(needles)


def score_task(task: Task, trajectory) -> dict:
    context = trajectory.final_context
    expected = _fraction_present(context, task.expected_facts)
    stale_present = (
        sum(1 for s in task.stale_facts if s in context) / len(task.stale_facts)
        if task.stale_facts
        else 0.0
    )
    constraints = _fraction_present(context, task.constraints)
    if task.recovery_marker:
        recovery = 1.0 if task.recovery_marker in context else 0.0
    else:
        recovery = 1.0
    success = (
        expected == 1.0
        and constraints == 1.0
        and stale_present == 0.0
        and recovery == 1.0
        and not trajectory.stopped_early
    )
    return {
        "task_id": task.id,
        "domain": task.domain,
        "expected_fact_recall": round(expected, 4),
        "stale_fact_rate": round(stale_present, 4),
        "constraint_survival": round(constraints, 4),
        "recovery": recovery,
        "context_tokens": estimate_tokens(context),
        "steps": len(trajectory.steps),
        "stopped_early": trajectory.stopped_early,
        "final_success": success,
    }


def evaluate(tasks: list[Task], budget: Budget | None = None) -> dict:
    results: dict[str, dict] = {}
    for name, cls in STRATEGIES.items():
        harness = AgentHarness(cls(), budget=budget)
        per_task = [score_task(task, harness.run(task)) for task in tasks]
        n = len(per_task) or 1
        results[name] = {
            "summary": {
                "tasks": len(per_task),
                "constraint_survival": round(
                    sum(r["constraint_survival"] for r in per_task) / n, 4
                ),
                "stale_fact_rate": round(
                    sum(r["stale_fact_rate"] for r in per_task) / n, 4
                ),
                "recovery_rate": round(sum(r["recovery"] for r in per_task) / n, 4),
                "expected_fact_recall": round(
                    sum(r["expected_fact_recall"] for r in per_task) / n, 4
                ),
                "avg_context_tokens": round(
                    sum(r["context_tokens"] for r in per_task) / n, 1
                ),
                "final_success_rate": round(
                    sum(1 for r in per_task if r["final_success"]) / n, 4
                ),
            },
            "per_task": per_task,
        }
    return {
        "kind": "deterministic_simulation",
        "note": (
            "Synthetic baseline: substring scoring over rendered context. "
            "No model was called; this is not a model leaderboard."
        ),
        "strategies": results,
    }
