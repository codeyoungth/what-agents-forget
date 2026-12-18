"""Run one task through every strategy and print the final contexts.

Usage:
    PYTHONPATH=src python3 examples/run_one_task.py [task-id]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from context_drift.evaluate import load_tasks
from context_drift.harness import AgentHarness
from context_drift.strategies import STRATEGIES

tasks = load_tasks(Path(__file__).resolve().parents[1] / "tasks" / "tasks.json")
task_id = sys.argv[1] if len(sys.argv) > 1 else tasks[0].id
task = next(t for t in tasks if t.id == task_id)

for name, cls in STRATEGIES.items():
    trajectory = AgentHarness(cls()).run(task)
    print(f"\n=== {name} ===")
    print(trajectory.final_context)
