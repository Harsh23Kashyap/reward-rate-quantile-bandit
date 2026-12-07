# scripts

- `analyze.py`: the sealed primary analysis. `python3 scripts/analyze.py results/extension/run1/trials.json` prints the sign test, Clopper-Pearson interval, median and bootstrap mean difference as JSON (equal to results/extension/run1/primary.json).
- `secondary.py`: mechanism and secondary measures (late-phase bias, optimal-action fraction). Written after the seal, so its outputs are labelled unsealed.
