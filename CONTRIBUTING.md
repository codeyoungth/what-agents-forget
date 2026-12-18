# Contributing

Thanks for your interest. This is a small project; contributions that keep it
small and readable are the most welcome.

Good first contributions:

- A new synthetic long task in `tasks/tasks.json` (no real user data, please)
- A new context strategy in `src/context_drift/strategies.py`, with tests
- A failure case for `docs/failure-gallery.md`, with a reproducible example
- Documentation fixes and translations

Before opening a pull request:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m context_drift evaluate
```

Please describe what your change measures or fixes, and note any change to
the baseline numbers in `results/baseline.md`.
