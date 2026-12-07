# Environment

Fresh machine setup:

1. Install Python 3.11 and uv (0.11.31 used here).
2. `cd environment && uv sync` installs the versions in `uv.lock` (numpy 2.4.6, scipy 1.17.1, pytest 8.4.2) into `environment/.venv`.
3. Clone https://github.com/MuhangTian/Reward-rate-Policy-Gradient and check out commit 10f388b83dea83c13e8c5e6a307f4ddae2994fae. The repository has no license, so it is not redistributed here. Point the `UPSTREAM` path in the private runners at the clone.
4. Run tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.

No credentials, GPU or network access are needed after step 3.
