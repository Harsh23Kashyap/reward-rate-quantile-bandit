# Ideas

## Candidates

1. Quantile ablation: replace the 95th-percentile rate estimate in NPG-NIW with the posterior mean, holding everything else fixed. Cheap (one key swap in the estimator output), paired by seed.
2. Oracle rate: give NPG the true rho* in place of rho_hat. Measures how much regret the estimation error costs, as an upper reference for any estimator change.
3. Ungated estimator: feed the NIW fit from every play instead of only plays of the current argmax arm, to test whether gating matters.
4. Correlated noise: rerun the NPG versus SPG comparison on E3 (correlation -0.8) to see whether the gap holds when long arms pay less per unit time than expected.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (arXiv 2609.36393v1), which fixes the 95th percentile in Appendix C.2 and reports no quantile ablation in the sections read. The other related method met is C-UCB (Gyorgy et al., IJCAI 2007).

## Chosen hypothesis

Candidate 1. Mechanism: the 95th percentile sits above the posterior center, so rho_hat overstates the greedy policy's rate; a larger rho_hat penalizes long-duration arms more in r - rho_hat * delta and can push the policy toward fast or skip actions. The posterior mean removes most of that upward bias.

Outcomes that can be told apart, on paired final regret at T = 30,000 (treatment minus control):
- Treatment lower regret, with smaller late-phase bias of rho_hat - rho*: the upper quantile costs regret through biased rates.
- Treatment higher regret: the upward bias helps, for example by keeping exploration of fast arms going.
- Tie inside the margin: the quantile choice does not matter at this scale.
- Regret moves but the bias does not: the mechanism above is not the cause.
