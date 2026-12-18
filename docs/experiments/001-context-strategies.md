# Experiment 001: four context strategies on synthetic long tasks

## Question

When a long task's context is managed four different ways — keep
everything, summarize, keep a structured ledger, or retrieve by
relevance — what survives to the final step, and at what token cost?

## Method

- 12 hand-written synthetic tasks (`tasks/tasks.json`) covering coding,
  research, office work, and bilingual support. Each task is an event
  stream with instructions, tool results, at least one update that
  supersedes an earlier fact, distractions, and in most cases a tool
  failure followed by a recovery.
- Each strategy renders the final context. Scoring is deterministic
  substring matching against expected facts, stale facts, constraints,
  and recovery markers. No model is called.
- Token counts are rough estimates (words + CJK characters).

This measures the context layer: what is not visible cannot be used. It
does not measure reasoning quality, and it is not a model leaderboard.

## Results

| Strategy | Constraint survival | Stale-fact rate | Recovery | Fact recall | Avg context tokens | Final success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| full_history | 1.00 | 1.00 | 1.00 | 1.00 | 106 | 0.00 |
| rolling_summary | 0.83 | 0.67 | 1.00 | 0.60 | 73 | 0.08 |
| structured_ledger | 1.00 | 0.00 | 1.00 | 1.00 | 46 | 1.00 |
| retrieval_memory | 0.75 | 0.33 | 0.75 | 0.26 | 47 | 0.00 |

Full per-task numbers: `results/baseline.json`.

## Interpretation

- Full history is the recall ceiling and the stale-fact floor: it never
  forgets anything, including what stopped being true.
- The rolling summary trades recall for tokens and still keeps most stale
  facts, because updates and originals both look salient.
- The ledger wins on this task set, with an important caveat: tasks carry
  structured `facts`/`constraints` annotations, so extraction is free.
  In a real system, extraction errors would move these numbers.
- Retrieval is as cheap as the ledger but recalls far less, because the
  final query mentions only part of what the answer needs.

## Limitations and next steps

- Synthetic tasks, small N, substring scoring.
- Next: model-backed runs with the same task format; ledger extraction
  from raw text with measured error rates; longer tasks where summary
  compression actually binds; MCP tool-output noise as a first-class
  event type.
