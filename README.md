# Reward-rate quantile study

This project tests one estimator choice in Tian and Yang, "Reward-rate Policy Gradient for Efficient Machine Learning Engineering Agents" (arXiv 2609.36393v1). It reruns the paper's small-context contextual bandit (family E1, K = 5 arms, 4 contexts, T = 30,000 steps) at reduced scale on one laptop CPU and tests one change to NPG-NIW.

## Question

In NPG-NIW, does estimating the reward rate with the posterior mean instead of the paper's 95th percentile lower final regret?

## Finding

Inconclusive. On 30 of 30 paired seeds (1000 to 1029, no ties), the posterior mean had lower final regret on 12 seeds: win rate 0.40, 95% Clopper-Pearson interval 0.227 to 0.594, exact two-sided sign test p = 0.362. The sealed rule needed p < 0.05 to call a difference, or an interval inside 0.30 to 0.70 to call a tie; neither held.

Control: the 95th percentile (paper default) had mean final regret 160.7 and median 70.0 over the same 30 seeds; the posterior mean had mean 189.5 and median 68.0. A mechanism check written after the seal found that the mean moved the late-phase bias of the rate estimate from +0.0159 to -0.0153, about the same size on the other side.

## What was reproduced, extended and measured

- Reproduced: the authors' bandit code at reduced scale (5 tuning seeds, a 3 by 3 grid, 20 evaluation seeds instead of 30, 5 by 10 and 100). NPG-NIW beat SPG-NIW on 15 of 20 seeds and on the median, as in the paper, but not on the mean (210.2 versus 202.4, inside one standard error). This is read as a difference in setup (reduced tuning).
- Extended and measured: the posterior-mean arm against the 95th-percentile arm under a sealed protocol (PROTOCOL.md, results/freeze.json).
- Checked: a validator that imports none of the producing scripts (25 of 25 checks, 7 of 7 planted corruptions rejected) and a clean rerun (60 of 60 trials within 1e-6 relative).
- The site (website/) shows the 30 paired differences and lets a reader step through seeds, compare two seeds and export a comparison that `website/tools/check_export.py` checks.

## How to run

The toolkit commands assume this folder sits beside a `toolkit/` folder two levels up (`../../toolkit`).

- Environment: `cd environment && uv sync` (Python 3.11.15, numpy 2.4.6, scipy 1.17.1, pytest 8.4.2).
- Recompute the primary result: `environment/.venv/bin/python -B scripts/analyze.py results/extension/run1/trials.json` (output equals results/extension/run1/primary.json).
- Validator: `python3 validate/validate_extension.py <run_name> <record_name>` (writes a new record and refuses to overwrite).
- Rerun comparison: `python3 validate/compare_rerun.py <first_run> <rerun> <command>`.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).
- Tests: `environment/.venv/bin/python -B -m pytest -q tests` needs the private runner, which is not in the public release (see Limits).

## Evidence labels

- Extension result: actual local execution, separately implemented local validation, clean rerun.
- Baseline reproduction: actual local execution (not rerun).
- Site: locally QA checked (40 of 40 checks), awaiting deployment.
- Paper-scale baseline and a public reimplementation: unrun.

## Limits

- One environment family (E1), one K (5), one horizon. Results may not carry to larger K, other families or the agent setting.
- Both arms used hyperparameters selected for the 95th percentile on the reduced grid; the posterior mean was not retuned.
- 30 pairs gives 80.3% power only at a true win rate of 0.75; smaller effects would be missed.
- The authors' code has no license, so the runners that call it are not public and the runs cannot be repeated from this release alone.

## Licenses and credits

Our code is MIT (LICENSE). Credits and third-party terms are in THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Prepared by Harsh Kashyap with AI assistance; every number comes from the run records in results/. This study is not affiliated with or endorsed by the paper's authors or New York University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
