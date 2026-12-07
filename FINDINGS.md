# Findings

Paper: Tian and Yang, "Reward-rate Policy Gradient for Efficient Machine Learning Engineering Agents", arXiv 2609.36393v1. Study: the small-context contextual bandit (family E1, K = 5 arms, 4 contexts, T = 30,000 steps), run at reduced scale on one laptop CPU.

## Primary result

Question: in NPG-NIW, does estimating the reward rate with the posterior mean instead of the paper's 95th percentile lower final regret?

Answer: inconclusive. On 30 of 30 paired seeds (1000 to 1029, no ties), the posterior mean had lower final regret than the 95th percentile on 12 seeds. Win rate 0.40, 95% Clopper-Pearson interval 0.227 to 0.594, exact two-sided sign test p = 0.362. The sealed rule needed p < 0.05 to call a difference, or an interval inside 0.30 to 0.70 to call a tie. Neither held, so the result is below the precision floor and supports no direction.

Control beside it: the 95th percentile (paper default) had mean final regret 160.7 and median 70.0 over the same 30 seeds; the posterior mean had mean 189.5 and median 68.0. Mean paired difference (treatment minus control) +28.8, bootstrap 95% interval -58.7 to 117.7; median paired difference +11.3.

Label: actual local execution, separately implemented local validation, clean rerun.

## Mechanism check (not sealed)

The idea was that the 95th percentile overestimates the optimal reward rate rho* and the mean would remove that bias. Averaged over steps 20,000 to 30,000, rho_hat minus rho* was +0.0159 for the 95th percentile and -0.0153 for the posterior mean. Mean absolute bias was 0.0184 versus 0.0153, and the mean was closer to zero on 20 of 30 seeds. So the mean moved the bias from above rho* to below it at about the same size, rather than removing it. The late-phase fraction of optimal actions was 0.588 for the 95th percentile and 0.542 for the mean. These measures were computed by a script written after the seal.

## Baseline reproduction

The authors' code (commit 10f388b8), run with 5 tuning seeds, a 3 by 3 grid and 20 evaluation seeds instead of the paper's 30, 5 by 10 and 100, gave mean final regret at T = 30,000 of 10,568.0 for C-UCB with the theoretical constants, 598.0 for tuned C-UCB, 210.2 for NPG-NIW and 202.4 for SPG-NIW. NPG-NIW had lower regret than SPG-NIW on 15 of 20 seeds (sign test p = 0.041) and a lower median (62.2 versus 199.9), which matches the paper's ordering. On the mean it did not: 210.2 versus 202.4, a gap inside one standard error (65.6). Six of 20 NPG-NIW seeds were above 300. This is a difference in setup, most likely the reduced tuning (5 seeds, 9 settings) leaving NPG-NIW's tail uncontrolled; the paper's full tuning was not run here. The scale checks held: both policy-gradient means fall inside a factor of 2.5 of my readings of Figure 10 (about 110 and 300).

## What failed

- The mean-ordering tolerance for the baseline (NPG-NIW below SPG-NIW on mean final regret) failed at this scale, as above.
- The extension did not reach either decision threshold.

## Checks

- A validator that imports none of the producing scripts recomputed the primary result from trials.json and passed 25 of 25 checks; it rejected 7 of 7 planted corruptions. The bootstrap interval was only checked to bracket the mean, not recomputed.
- A clean rerun of both arms on the same 30 seeds matched all 60 of 60 trials within 1e-6 relative, and the primary output was identical.

## Limits

- One environment family (E1), one K (5), one horizon. Results may not carry to larger K, other families or the MLE-Bench agent setting.
- Hyperparameters for both arms were fixed at the reduced-grid baseline selection (learning rate 0.3, age bound 2000); the posterior mean was not retuned.
- 30 pairs gives 80.3% power only at a true win rate of 0.75; smaller effects would be missed.
- The upstream code has no license, so the runners stay private and the public package cannot rerun them.

## Unrun

- Baseline at the paper's scale (30 tuning seeds, full grids, 100 evaluation seeds), about 1.7 hours estimated on 14 cores.
- Rerun of the baseline arms and tuning sweep: cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python -B <pkg>/private/baseline/run_baseline.py
- A public reimplementation from Appendix C.1 and C.2.
- Other quantiles between the mean and the 95th percentile, and retuning for the mean arm.
