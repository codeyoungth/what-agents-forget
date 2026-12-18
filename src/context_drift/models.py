"""Core data types for Context Drift.

The lab is intentionally small: a task is a stream of events, a strategy
decides what part of that stream stays visible, and the evaluator checks
what survived.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Event:
    """One thing that happened during a long task."""

    id: str
    kind: str  # instruction | update | tool_result | distraction | failure | recovery | note
    text: str
    tags: tuple[str, ...] = ()
    facts: dict[str, str] = field(default_factory=dict)
    constraints: tuple[str, ...] = ()
    supersedes: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Event":
        return cls(
            id=data["id"],
            kind=data["kind"],
            text=data["text"],
            tags=tuple(data.get("tags", [])),
            facts=dict(data.get("facts", {})),
            constraints=tuple(data.get("constraints", [])),
            supersedes=tuple(data.get("supersedes", [])),
        )


@dataclass(frozen=True)
class Task:
    """A synthetic long task with deterministic scoring fields."""

    id: str
    title: str
    domain: str
    query: str
    events: tuple[Event, ...]
    expected_facts: tuple[str, ...]
    stale_facts: tuple[str, ...] = ()
    constraints: tuple[str, ...] = ()
    recovery_marker: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        return cls(
            id=data["id"],
            title=data["title"],
            domain=data["domain"],
            query=data["query"],
            events=tuple(Event.from_dict(e) for e in data["events"]),
            expected_facts=tuple(data.get("expected_facts", [])),
            stale_facts=tuple(data.get("stale_facts", [])),
            constraints=tuple(data.get("constraints", [])),
            recovery_marker=data.get("recovery_marker"),
        )


@dataclass
class TrajectoryStep:
    step: int
    event_id: str
    kind: str
    context_tokens: int
    note: str = ""


@dataclass
class Trajectory:
    task_id: str
    strategy: str
    steps: list[TrajectoryStep] = field(default_factory=list)
    final_context: str = ""
    stopped_early: bool = False
    stop_reason: str = ""


@dataclass(frozen=True)
class Budget:
    max_steps: int = 200
    max_context_tokens: int = 4000
