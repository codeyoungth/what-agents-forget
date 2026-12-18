# Context Drift — baseline report

> Deterministic simulation over synthetic tasks. No model was called;
> this is a context-layer baseline, not a model leaderboard.

| Strategy | Constraint survival | Stale-fact rate | Recovery | Fact recall | Avg context tokens | Final success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 1.00 | 1.00 | 1.00 | 1.00 | 106 | 0.00 |
| rolling_summary | 0.83 | 0.67 | 1.00 | 0.60 | 73 | 0.08 |
| structured_ledger | 1.00 | 0.00 | 1.00 | 1.00 | 46 | 1.00 |
| retrieval_memory | 0.75 | 0.33 | 0.75 | 0.26 | 47 | 0.00 |

## How to read this

- **Constraint survival**: share of task constraints still visible in the final context.
- **Stale-fact rate**: share of superseded facts still visible (lower is better).
- **Recovery**: whether the recovery step after a tool failure is still visible.
- **Fact recall**: share of expected facts visible in the final context.
- **Final success**: all of the above perfect, within budget.

Scoring is substring-based: if it is not in the context, the agent cannot use it.
