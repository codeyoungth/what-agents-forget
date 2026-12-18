# What Agents Forget

A small, reproducible lab for studying what LLM agents remember, forget,
and get wrong over long tasks.

[中文说明](README.zh-CN.md)

Long tasks rarely fail all at once. A constraint from the first message
quietly disappears in a summary. An old price stays in context next to the
new one. A memory lookup finds something similar but irrelevant. This
repository is a place to make those failures visible, measurable, and
easy to experiment with — in code small enough to read.

## Quick start

No dependencies beyond Python 3.10+.

```bash
git clone https://github.com/codeyoungth/what-agents-forget
cd what-agents-forget
PYTHONPATH=src python3 -m context_drift evaluate
```

This runs the deterministic baseline over the synthetic tasks in
`tasks/tasks.json` and writes `results/baseline.json` and
`results/baseline.md`.

To see what each strategy keeps for one task:

```bash
PYTHONPATH=src python3 -m context_drift demo --task zh-en-support
```

Run the tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## What is being compared

Four context strategies render what an agent would see at the end of a
long task:

- **full_history** — keep every event, verbatim
- **rolling_summary** — compress older events into an extractive summary,
  keep recent ones verbatim
- **structured_ledger** — keep constraints and current facts in a ledger;
  superseded facts are dropped
- **retrieval_memory** — retrieve past events by lexical relevance to the
  final query (a tiny BM25)

Tasks are event streams: instructions, tool results, updates,
distractions, failures, and recoveries. Scoring is substring-based — if a
fact or constraint is not in the rendered context, the agent cannot use
it. That keeps the experiment about the context layer, not about any
particular model's intelligence.

## Baseline results

Deterministic simulation over 12 synthetic tasks. No model was called;
this is a context-layer baseline, not a model leaderboard.

| Strategy | Constraint survival | Stale-fact rate | Recovery | Fact recall | Avg context tokens | Final success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 1.00 | 1.00 | 1.00 | 1.00 | 106 | 0.00 |
| rolling_summary | 0.83 | 0.67 | 1.00 | 0.60 | 73 | 0.08 |
| structured_ledger | 1.00 | 0.00 | 1.00 | 1.00 | 46 | 1.00 |
| retrieval_memory | 0.75 | 0.33 | 0.75 | 0.26 | 47 | 0.00 |

Reading notes:

- Full history never forgets — including the facts that are no longer true.
- Rolling summaries lose quiet constraints and keep some stale facts.
- The ledger looks perfect here partly because tasks carry structured
  annotations; extracting that structure reliably from raw text is the
  hard part in practice, and is a planned experiment.
- Retrieval is cheap but blind to anything the final query does not mention.

See [docs/experiments/001-context-strategies.md](docs/experiments/001-context-strategies.md)
for the method and [docs/failure-gallery.md](docs/failure-gallery.md) for
concrete failure cases.

## Repository layout

```text
src/context_drift/
  models.py       task, event, trajectory, budget
  harness.py      minimal agent harness: event stream in, trajectory out
  strategies.py   the four context strategies
  evaluate.py     deterministic scoring
  report.py       Markdown report rendering
  cli.py          evaluate / demo commands
tasks/tasks.json  12 synthetic long tasks (coding, research, office, support)
docs/             concepts, failure gallery, experiment notes
results/          generated baseline report (JSON + Markdown)
tests/            unit tests for strategies and evaluation
```

## Extending it

- **Add a task**: append an entry to `tasks/tasks.json`. Include
  constraints, at least one update that supersedes an earlier fact, and a
  distraction. No real user data, please.
- **Add a strategy**: implement `render(events, query) -> str` in
  `strategies.py`, register it in `STRATEGIES`, and add a test.
- **Plug in a real model**: the harness replays events deterministically;
  a model-backed runner can reuse the same task format and scoring fields.

## Limitations

- Tasks are synthetic and hand-written; they are for studying mechanisms,
  not for ranking models.
- Substring scoring measures visibility in context, not reasoning quality.
- The ledger strategy benefits from structured annotations in the task
  data. Real extraction errors are not modeled yet.
- Token counts are rough estimates (words + CJK characters).

## Citation

If you use this in your work, see [CITATION.cff](CITATION.cff).

## License

MIT. See [LICENSE](LICENSE).
