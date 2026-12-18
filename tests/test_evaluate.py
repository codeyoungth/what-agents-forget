import unittest
from pathlib import Path

from context_drift.evaluate import evaluate, load_tasks
from context_drift.harness import AgentHarness
from context_drift.models import Budget
from context_drift.strategies import FullHistory

TASKS = Path(__file__).resolve().parents[1] / "tasks" / "tasks.json"


class EvaluateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = load_tasks(TASKS)
        cls.report = evaluate(cls.tasks)

    def test_task_set_size_and_domains(self):
        self.assertGreaterEqual(len(self.tasks), 12)
        domains = {t.domain for t in self.tasks}
        self.assertTrue({"coding", "research", "office"} <= domains)

    def test_report_shape(self):
        self.assertEqual(self.report["kind"], "deterministic_simulation")
        self.assertEqual(
            set(self.report["strategies"]),
            {"full_history", "rolling_summary", "structured_ledger", "retrieval_memory"},
        )
        for data in self.report["strategies"].values():
            self.assertEqual(data["summary"]["tasks"], len(self.tasks))

    def test_ledger_has_no_stale_facts(self):
        summary = self.report["strategies"]["structured_ledger"]["summary"]
        self.assertEqual(summary["stale_fact_rate"], 0.0)
        self.assertEqual(summary["constraint_survival"], 1.0)

    def test_full_history_keeps_stale_facts(self):
        summary = self.report["strategies"]["full_history"]["summary"]
        self.assertGreater(summary["stale_fact_rate"], 0.5)
        self.assertEqual(summary["constraint_survival"], 1.0)

    def test_budget_stops_early(self):
        task = self.tasks[0]
        harness = AgentHarness(FullHistory(), budget=Budget(max_steps=2))
        trajectory = harness.run(task)
        self.assertTrue(trajectory.stopped_early)
        self.assertEqual(len(trajectory.steps), 2)


if __name__ == "__main__":
    unittest.main()
