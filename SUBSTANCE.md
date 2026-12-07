# Substance

## What an expert learns

On E1 with K = 5, swapping NPG-NIW's 95th-percentile reward-rate estimate for the posterior mean flips the late-phase bias from +0.0159 to -0.0153 instead of removing it, and final regret shows no detectable change over 30 paired seeds (12 of 30 wins, p = 0.362).

## Strongest objection

Both arms used hyperparameters selected for the 95th percentile on a reduced grid (5 tuning seeds, 9 settings), and the NPG-NIW tail was already uncontrolled at that tuning (6 of 20 baseline seeds above 300). A retuned posterior-mean arm, or the paper's full tuning, could give a different answer, and 30 pairs can only detect a win rate near 0.75.

## Auditor verdict

Accept. The finding is narrow but honest: a sealed, inconclusive test (12 of 30, p = 0.362) with a measured mechanism (the bias changes sign at about the same size), an independent validator (25 of 25 checks, 7 of 7 planted corruptions rejected) and a clean rerun (60 of 60 trials within 1e-6). Claims C1 to C14 trace to saved outputs. FINDINGS.md lists both parts of the strongest objection as limits (no retuning for the mean arm; 80.3% power only at a win rate of 0.75). Not parked as thin, because the bias measurement says why the swap does not help, which the paper does not report.
