# Concepts

Notes on the ideas this lab is built around. Short version: an agent is a
model plus everything that decides what the model sees and what it may do.
This repository studies the "what it sees" part.

## Context is a budget, not a bucket

Every step of a long task adds text: instructions, tool output, logs,
search results. Keeping all of it is expensive and, past a point, makes
the important parts harder to find. Dropping the wrong parts is worse.
Context engineering is the discipline of choosing, on purpose.

## Four ways to choose

- **Full history** keeps everything. Recall is perfect; so is the
  retention of facts that stopped being true.
- **Rolling summary** compresses older steps. It saves tokens, but a
  summary keeps what looked salient, and quiet constraints rarely do.
- **Structured ledger** separates state from transcript: constraints and
  current facts live in a ledger, updates replace old values instead of
  competing with them. The open problem is extraction: who writes the
  ledger, and how often are they wrong?
- **Retrieval memory** fetches past events by relevance to the current
  question. It is cheap and often right, and blind to anything the
  question does not mention — including constraints.

## Drift

"Drift" here means the slow divergence between the task as specified and
the task as visible in context: a constraint summarized away, a stale
price next to a new one, a recovery step forgotten so a write is repeated.
Each step looks reasonable; the sum is a different task.

## What to measure

- **Constraint survival** — are the original rules still visible?
- **Stale-fact rate** — are superseded facts still visible?
- **Recovery** — after a tool failure, is the recovery step visible, or
  will the agent repeat the failed action?
- **Fact recall** — are the facts needed for the final answer visible?
- **Cost** — how many tokens does the strategy spend to achieve the above?

Visibility is not understanding. These metrics measure the floor: what is
not in context cannot be used at all.
