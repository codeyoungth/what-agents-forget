"""Four context strategies, each small enough to read in one sitting.

A strategy receives the events seen so far plus the final query, and
renders the context an agent would see. The strategies differ in what
they keep, which is exactly what the evaluator measures.
"""

from __future__ import annotations

import math
import re
from collections import Counter

from .models import Event

_TOKEN_RE = re.compile(r"[a-z0-9_]+|[\u4e00-\u9fff]", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text)]


def estimate_tokens(text: str) -> int:
    """Rough token estimate: words plus one token per CJK character."""
    return max(1, len(tokenize(text))) if text else 0


class FullHistory:
    """Keep everything, verbatim. Perfect recall, maximum cost, stale facts included."""

    name = "full_history"

    def render(self, events: list[Event], query: str) -> str:
        return "\n".join(f"[{e.kind}] {e.text}" for e in events)


class RollingSummary:
    """Compress older events into an extractive summary; keep recent ones verbatim.

    Salience is scored by marker words (must/never/不要/必须...), numbers and
    named-looking tokens. This is deliberately naive: it shows how easily a
    quiet constraint can be summarized away.
    """

    name = "rolling_summary"
    _MARKERS = ("must", "never", "always", "deadline", "budget", "不要", "必须", "截止", "预算", "禁止")

    def __init__(self, keep_recent: int = 3, summary_chars: int = 180) -> None:
        self.keep_recent = keep_recent
        self.summary_chars = summary_chars

    def _salience(self, event: Event) -> float:
        text = event.text.lower()
        score = sum(2.0 for m in self._MARKERS if m in text)
        score += 0.5 * len(re.findall(r"\d+", text))
        score += 1.0 if event.kind in {"instruction", "update"} else 0.0
        score -= 1.5 if event.kind == "distraction" else 0.0
        return score

    def render(self, events: list[Event], query: str) -> str:
        if len(events) <= self.keep_recent:
            return FullHistory().render(events, query)
        older, recent = events[: -self.keep_recent], events[-self.keep_recent :]
        ranked = sorted(older, key=self._salience, reverse=True)
        summary_parts: list[str] = []
        used = 0
        for event in ranked:
            snippet = event.text.strip()
            if used + len(snippet) > self.summary_chars:
                snippet = snippet[: max(0, self.summary_chars - used)].rstrip()
            if snippet:
                summary_parts.append(snippet)
                used += len(snippet)
            if used >= self.summary_chars:
                break
        lines = ["Summary of earlier steps: " + " ".join(summary_parts)]
        lines += [f"[{e.kind}] {e.text}" for e in recent]
        return "\n".join(lines)


class StructuredLedger:
    """Keep a ledger of constraints and current facts; superseded facts are dropped.

    Events may carry structured ``facts`` and ``constraints``. When an update
    supersedes a fact key, the old value leaves the context instead of
    competing with the new one.
    """

    name = "structured_ledger"

    def __init__(self, keep_recent: int = 2) -> None:
        self.keep_recent = keep_recent

    def render(self, events: list[Event], query: str) -> str:
        constraints: list[str] = []
        facts: dict[str, str] = {}
        for event in events:
            for c in event.constraints:
                if c not in constraints:
                    constraints.append(c)
            for key in event.supersedes:
                facts.pop(key, None)
            facts.update(event.facts)
        lines: list[str] = []
        if constraints:
            lines.append("Constraints:")
            lines += [f"- {c}" for c in constraints]
        if facts:
            lines.append("Current facts:")
            lines += [f"- {k}: {v}" for k, v in facts.items()]
        recent = events[-self.keep_recent :] if self.keep_recent else []
        if recent:
            lines.append("Recent steps:")
            lines += [f"[{e.kind}] {e.text}" for e in recent]
        return "\n".join(lines)


class RetrievalMemory:
    """Retrieve past events by lexical relevance to the query (a tiny BM25).

    Good at finding facts the query mentions; blind to constraints the
    query does not mention. That blindness is the point of the experiment.
    """

    name = "retrieval_memory"

    def __init__(self, top_k: int = 4) -> None:
        self.top_k = top_k

    def render(self, events: list[Event], query: str) -> str:
        if not events:
            return ""
        docs = [tokenize(e.text + " " + " ".join(e.tags)) for e in events]
        avg_len = sum(len(d) for d in docs) / len(docs) or 1.0
        df = Counter()
        for doc in docs:
            df.update(set(doc))
        query_terms = tokenize(query)
        scored: list[tuple[float, int]] = []
        n = len(docs)
        for i, doc in enumerate(docs):
            tf = Counter(doc)
            score = 0.0
            for term in query_terms:
                if term not in tf:
                    continue
                idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
                denom = tf[term] + 1.5 * (0.25 + 0.75 * len(doc) / avg_len)
                score += idf * (tf[term] * 2.5) / denom
            scored.append((score, i))
        chosen = sorted(scored, reverse=True)[: self.top_k]
        chosen_idx = sorted(i for _, i in chosen)
        return "\n".join(f"[{events[i].kind}] {events[i].text}" for i in chosen_idx)


STRATEGIES = {
    cls.name: cls
    for cls in (FullHistory, RollingSummary, StructuredLedger, RetrievalMemory)
}
