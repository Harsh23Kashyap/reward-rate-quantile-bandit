# Protocol: posterior mean versus 95th percentile in NPG-NIW

## Status at registration

UNRUN; locally frozen on 2026-12-02. The baseline development slice ran before the seal (BASELINE_FIDELITY.md); the treatment arm has not run on any seed.

## Question

Does the 95th-percentile reward-rate estimate in NPG-NIW (Tian and Yang, arXiv 2609.36393v1, Appendix C.2) change final regret relative to the posterior mean, in the E1, K = 5, 4-context bandit?

## Hypothesis

The 95th percentile biases rho_hat above the greedy policy's rate, and a larger rho_hat penalizes long-duration arms in r - rho_hat * delta. Replacing it with the posterior mean lowers the late-phase bias of rho_hat - rho* and changes final regret. Direction is not assumed; the outcomes are listed in IDEAS.md and the calls in the Analysis plan.

## Data

Synthetic environments from the authors' code at commit 10f388b83dea83c13e8c5e6a307f4ddae2994fae: family E1_indep, K = 5 arms plus skip, 4 contexts, T = 30,000 steps per trial, rho* = 0.701491 (closed form). Environment seed 10,000 + s and agent seed 30,000 + s for cohort seed s, as in the authors' runner.

## Evaluation cohort

Rule fixed now: seeds 1000 to 1029 (n = 30), both arms on every seed. Disjoint from the tuning seeds 900 to 904 and the development slice 0 to 19 (results/exposure-ledger.md). The development slice was used before the seal for the baseline and the discriminating-power check only.

## Methods

- Control: NPG-NIW exactly as released (gated, age-bounded slots, NIW refit every 8 steps, forgetting factor 0.3, rho_hat = posterior 95th percentile of batch rates).
- Treatment: the same agent, seed and hyperparameters, with rho_hat = posterior mean of the same sampled batch rates. Implemented by wrapping the estimator's output (`EstimateKey` in `private/runners/run_extension.py`); no other code path changes.
- Hyperparameters: the NPG-NIW setting selected by the baseline on tuning seeds 900 to 904 (read from `private/baseline/baseline-E1-K5.json`, sealed).
- Run: `cd toolkit && python3 -m prt heavy -- environment/.venv/bin/python private/runners/run_extension.py <pkg> run1 12`, then `environment/.venv/bin/python scripts/analyze.py results/extension/run1/trials.json`.

## Control

The paper's own NPG-NIW, the strongest equally informed comparator: it uses the same samples, the same posterior and the same tuning budget. Only the summary statistic differs.

## Primary endpoint

Per-seed win: treatment has lower final realized regret R_T = rho* * sum delta - sum r at T = 30,000 than control on the same seed. The endpoint is the win count out of 30 pairs (ties at exactly equal regret are dropped). Numerical target: an exact two-sided sign test p < 0.05 (21 or more wins, or 9 or fewer), or a 95% Clopper-Pearson interval of the win rate inside (0.30, 0.70) for a tie.

## Analysis plan

- Independent unit: the seed (one environment and agent seed pair); arms are paired within seed. No clustering beyond the pair.
- Method: exact two-sided binomial sign test on the win count, alpha 0.05, with a 95% Clopper-Pearson interval for the win rate (`scripts/analyze.py`, scipy 1.17.1).
- Calls: p < 0.05 and wins above half, treatment lower regret; p < 0.05 and wins below half, treatment higher regret; otherwise, interval inside (0.30, 0.70), tie; otherwise inconclusive.
- Equivalence margin: win rate within 0.30 to 0.70. At n = 30 this needs an exact 15 of 30 split (interval 0.313 to 0.687), so a tie call is strict.
- Minimum detectable effect and sample size: win rate 0.75, see Discriminating power. n = 30.
- Discordant-pair floor: at least 27 non-tied pairs, else inconclusive.

## Discriminating power

Short calculation on the development slice (seeds 0 to 19, baseline arms only), done before the seal.

- The first design (mean paired difference, margin 30, n = 40) could not resolve the endpoint. NPG-NIW final regret had SD 293 over 20 seeds (range -54 to 882). Treating the paired difference SD as about 293 times sqrt(2), about 415, gives a standard error of about 66 at n = 40 and a minimum detectable mean difference of about 185 at 80% power, six times the margin. The mean also failed to show the paper's NPG over SPG ordering on this slice (210.2 versus 202.4).
- The per-seed sign test does show the ordering: NPG-NIW beat SPG-NIW on 15 of 20 seeds, p = 0.041.
- Taking that win rate, 0.75, as the effect size to detect: n = 20 has 62% power, n = 30 has 80.3% power (critical count 21), n = 40 has 90%. n = 30 is the smallest cohort that reaches 80%. Regret can be negative, so a log-scale mean is not usable.
- The design was changed to the sign-test endpoint and n = 30 for these reasons, before the seal.

## Mechanism check

Late-phase bias of rho_hat - rho* averaged over steps 20,000 to 30,000, per seed and arm. The hypothesis predicts treatment bias closer to zero than control. If regret changes while the bias does not, the mechanism is not supported.

## Secondary measures

- Fraction of late-phase plays (steps 20,000 to 30,000) that take the rho*-optimal action in their context.
- Per-arm mean and median final regret.

## Costs

60 policy-gradient trials. The baseline ran 130 policy-gradient trials and 85 C-UCB trials in 1,039 s on 12 workers under a load average above 300 (actual local execution), so 60 trials are expected to take about 5 to 8 minutes under similar load and less on an idle machine (estimate). Ground truth adds about 23 s.

## Rerun tolerance

Trials are deterministic given seeds and the locked environment. A clean rerun must reproduce every per-seed final regret to within 1e-6 relative; any larger difference is a reproducibility failure to report.

## Failure handling

A crashed or timed-out run keeps its directory and logs; the rerun goes to a new run name with an AMENDMENT-1.md. A seed with a missing arm is dropped from the paired analysis and reported. If fewer than 27 of 30 pairs complete or differ, the result is reported as inconclusive.

## Validation scope

One family (E1), one K (5), 4 contexts, one hyperparameter setting tuned on 5 seeds. No claim extends to E2 to E4, larger K, the large-context study or MLE-Bench. The validator recomputes regret from the trial records independently.

## Unrun

- The extension itself (both arms, cohort seeds 1000 to 1029).
- A public reimplementation of the bandit and estimator from Appendix C.1 and C.2.
- Full-scale baseline (30 tuning seeds, full grids, 100 evaluation seeds): `CTX_RES=<dir> python bandit/run_small_context.py E1_indep 5 14` in the upstream repo.
