"""A minimal agent harness: event stream in, trajectory out.

There is no model call here. The harness replays a task's events, asks a
context strategy what the agent would see at each step, enforces a budget,
and records a trajectory. A real model can be plugged in later behind the
same interface; the deterministic replay keeps experiments reproducible.
"""

from __future__ import annotations

from .models import Budget, Task, Trajectory, TrajectoryStep
from .strategies import estimate_tokens


class AgentHarness:
    def __init__(self, strategy, budget: Budget | None = None) -> None:
        self.strategy = strategy
        self.budget = budget or Budget()

    def run(self, task: Task) -> Trajectory:
        trajectory = Trajectory(task_id=task.id, strategy=self.strategy.name)
        seen = []
        for step, event in enumerate(task.events, start=1):
            if step > self.budget.max_steps:
                trajectory.stopped_early = True
                trajectory.stop_reason = f"step budget exceeded ({self.budget.max_steps})"
                break
            seen.append(event)
            context = self.strategy.render(seen, task.query)
            tokens = estimate_tokens(context)
            note = ""
            if event.kind == "failure":
                note = "tool failure observed"
            elif event.kind == "recovery":
                note = "recovery step"
            trajectory.steps.append(
                TrajectoryStep(
                    step=step,
                    event_id=event.id,
                    kind=event.kind,
                    context_tokens=tokens,
                    note=note,
                )
            )
            if tokens > self.budget.max_context_tokens:
                trajectory.stopped_early = True
                trajectory.stop_reason = (
                    f"context budget exceeded ({tokens} > {self.budget.max_context_tokens})"
                )
                trajectory.final_context = context
                return trajectory
            trajectory.final_context = context
        return trajectory
