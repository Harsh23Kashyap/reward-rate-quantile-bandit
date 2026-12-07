# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointers. Machine copy: claims.json.

## C1

Replacing the 95th percentile with the posterior mean in NPG-NIW gave an inconclusive result: the mean had lower final regret on 12 of 30 paired seeds (win rate 0.40, 95% interval 0.227 to 0.594, sign test p = 0.362).

- Label: actual local execution
- Evidence: results/extension/run1/primary.json#/treatment_wins, results/extension/run1/primary.json#/n, results/extension/run1/primary.json#/win_rate, results/extension/run1/primary.json#/win_rate_ci95, results/extension/run1/primary.json#/sign_test_p, results/extension/run1/primary.json#/call
- Display values: 95, 12, 30, 0.40, 95%, 0.227, 0.594, 0.362

## C2

The sealed rule needed p < 0.05 to call a difference or an interval inside 0.30 to 0.70 to call a tie; neither held.

- Label: locally frozen
- Evidence: PROTOCOL.md#Primary endpoint, results/freeze.json
- Display values: 0.05, 0.30, 0.70

## C3

Mean final regret was 160.7 for the 95th percentile and 189.5 for the posterior mean; medians were 70.0 and 68.0.

- Label: actual local execution
- Evidence: results/extension/run1/secondary.json#/arms/control_p95/mean_final_regret, results/extension/run1/secondary.json#/arms/treatment_mean/mean_final_regret, results/extension/run1/secondary.json#/arms/control_p95/median_final_regret, results/extension/run1/secondary.json#/arms/treatment_mean/median_final_regret
- Display values: 95, 160.7, 189.5, 70.0, 68.0

## C4

Mean paired difference (treatment minus control) was +28.8, bootstrap 95% interval -58.7 to 117.7; median paired difference +11.3.

- Label: actual local execution
- Evidence: results/extension/run1/primary.json#/mean_diff, results/extension/run1/primary.json#/mean_diff_ci95, results/extension/run1/primary.json#/median_diff
- Display values: +28.8, 28.8, 95%, -58.7, 58.7, 117.7, +11.3, 11.3

## C5

Late-phase bias of the reward-rate estimate was +0.0159 for the 95th percentile and -0.0153 for the posterior mean; the mean flipped the sign of the bias at about the same size rather than removing it.

- Label: actual local execution
- Evidence: results/extension/run1/secondary.json#/arms/control_p95/mean_late_rho_bias, results/extension/run1/secondary.json#/arms/treatment_mean/mean_late_rho_bias
- Display values: 95, +0.0159, 0.0159, -0.0153, 0.0153

## C6

Mean absolute bias was 0.0184 versus 0.0153, and the posterior mean was closer to zero on 20 of 30 seeds.

- Label: actual local execution
- Evidence: results/extension/run1/secondary.json#/arms/control_p95/mean_abs_late_rho_bias, results/extension/run1/secondary.json#/arms/treatment_mean/mean_abs_late_rho_bias, results/extension/run1/secondary.json#/treatment_bias_closer_to_zero_seeds
- Display values: 0.0184, 0.0153, 20, 30

## C7

Late-phase fraction of optimal actions was 0.588 for the 95th percentile and 0.542 for the posterior mean.

- Label: actual local execution
- Evidence: results/extension/run1/secondary.json#/arms/control_p95/mean_late_optimal_frac, results/extension/run1/secondary.json#/arms/treatment_mean/mean_late_optimal_frac
- Display values: 95, 0.588, 0.542

## C8

In the reduced baseline, NPG-NIW had lower final regret than SPG-NIW on 15 of 20 seeds (sign test p = 0.041) and a lower median (62.2 versus 199.9), matching the paper's ordering.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#Verdict
- Display values: 15, 20, 0.041, 62.2, 199.9

## C9

On the mean the ordering did not hold at this scale: 210.2 for NPG-NIW versus 202.4 for SPG-NIW, a gap inside one standard error (65.6), with 6 of 20 NPG-NIW seeds above 300; this is a difference in setup (5 tuning seeds and a 3 by 3 grid instead of 30 seeds and the full grid).

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#Verdict
- Display values: 210.2, 202.4, 65.6, 6, 20, 300, 5, 3, 30

## C10

C-UCB tuned had mean final regret 598.0 and C-UCB with the theoretical constants 10,568.0 over the same 20 seeds.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#Verdict
- Display values: 598.0, 10,568.0, 20

## C11

An independent validator recomputed the primary result and passed 25 of 25 checks, rejecting 7 of 7 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 25, 7

## C12

A clean rerun matched 60 of 60 trials within 1e-6 relative, and the primary output was identical.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/pairs_compared
- Display values: 60, 1e-6

## C13

Setup: family E1, K = 5 arms, 4 contexts, T = 30,000 steps, evaluation seeds 1000 to 1029, both arms at learning rate 0.3 and age bound 2000.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/extension-validation.json#/checks/5
- Display values: E1, 5, 4, 30,000, 1000, 1029, 0.3, 2000

## C14

Not run: the baseline at the paper's scale (30 tuning seeds, full grids, 100 evaluation seeds), a public reimplementation, other quantiles, and retuning for the posterior mean.

- Label: unrun
- Evidence: FINDINGS.md#Unrun
- Display values: 30, 100
