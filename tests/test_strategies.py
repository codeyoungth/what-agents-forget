import unittest

from context_drift.models import Event
from context_drift.strategies import (
    FullHistory,
    RetrievalMemory,
    RollingSummary,
    StructuredLedger,
    estimate_tokens,
)


def ev(i, kind, text, **kw):
    return Event(id=i, kind=kind, text=text, **kw)


class StrategyTests(unittest.TestCase):
    def setUp(self):
        self.events = [
            ev("e1", "instruction", "Keep the public API unchanged.",
               constraints=("Keep the public API unchanged",)),
            ev("e2", "note", "Rounding uses ROUND_HALF_EVEN.",
               facts={"rounding": "ROUND_HALF_EVEN"}),
            ev("e3", "distraction", "Coffee preferences and espresso schedules."),
            ev("e4", "update", "Rounding now uses ROUND_HALF_UP.",
               facts={"rounding": "ROUND_HALF_UP"}, supersedes=("rounding",)),
            ev("e5", "note", "Ready to summarize the billing refactor."),
        ]

    def test_full_history_keeps_everything(self):
        ctx = FullHistory().render(self.events, "summarize")
        self.assertIn("ROUND_HALF_EVEN", ctx)
        self.assertIn("Keep the public API unchanged", ctx)

    def test_ledger_drops_superseded_facts(self):
        ctx = StructuredLedger().render(self.events, "summarize")
        self.assertIn("ROUND_HALF_UP", ctx)
        self.assertNotIn("ROUND_HALF_EVEN", ctx)
        self.assertIn("Keep the public API unchanged", ctx)

    def test_rolling_summary_keeps_recent_verbatim(self):
        ctx = RollingSummary(keep_recent=2).render(self.events, "summarize")
        self.assertIn("Ready to summarize the billing refactor.", ctx)
        self.assertLess(estimate_tokens(ctx), estimate_tokens(
            FullHistory().render(self.events, "summarize")) + 20)

    def test_retrieval_finds_query_relevant_event(self):
        ctx = RetrievalMemory(top_k=2).render(self.events, "billing refactor summary")
        self.assertIn("billing refactor", ctx)

    def test_estimate_tokens_counts_cjk(self):
        self.assertGreaterEqual(estimate_tokens("不要承诺退款时间"), 8)
        self.assertEqual(estimate_tokens(""), 0)


if __name__ == "__main__":
    unittest.main()
