# tests

`test_runner.py` (6 tests) checks that the extension runner swaps only the rate value it reads, refuses to run on a broken seal or over existing output, that the 30-seed cohort is disjoint from the development and tuning seeds, and that the paired difference and the calls in scripts/analyze.py come out right. It loads the runner from private/, which is not in the public release, so these tests run only in the full package: `environment/.venv/bin/python -B -m pytest -q tests`.
