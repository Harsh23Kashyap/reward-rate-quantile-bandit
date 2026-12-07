# Gap

Quick depth, 2026-12-02. Based on the focused read of arXiv 2609.36393v1 (Section 3.3, Appendix C.1, C.2, D.1) and the authors' bandit code at commit 10f388b8.

## Demonstrated

- In synthetic contextual continuous-time bandits (4 contexts, K + 1 actions with a skip action, rewards and durations from four noise families), a softmax policy trained with natural policy gradient on relative reward r - rho_hat * delta, where rho_hat is a normal-inverse-Wishart estimate of the greedy policy's reward rate (NPG-NIW), reaches lower or similar realized regret than C-UCB at T = 30,000 steps (Figure 2a, Figure 10).
- The same estimator with a standard policy-gradient update (SPG-NIW) has higher regret than NPG-NIW in every setting shown.
- Assumptions: the theory (Theorems 1 and 2) assumes exact greedy-rate estimates; the bandit estimator is approximate, and the authors present the bandit as a test under that approximation error. Results are means over 100 evaluation seeds after tuning on 30 seeds.

## Reproducible here

- The E1 family, K = 5 small-context comparison runs on this laptop's CPU with numpy and scipy only. The authors' code runs unmodified; it has no license, so it stays in the shared cache and is called only from `private/`.
- A reduced version (3 by 3 grids, 5 tuning seeds, 20 evaluation seeds) fits the time box. MLE-Bench and NanoGPT results need Kaggle credentials and GPUs and are out of scope.

## Weakness

- rho_hat is the 95th percentile of the posterior over batch reward rates (Appendix C.2). The paper gives no ablation of this quantile. An upper quantile biases rho_hat above the greedy policy's rate, which per Theorem 1 is the quantity the analysis needs to be close; the size of that bias and its effect on regret are not reported.
- No numeric table for the bandit study; values come only from plots.

## Prior work

- The paper itself fixes the 95th percentile and does not compare it to the posterior mean or median in the sections read (Appendix C.2). Later work: not searched (quick depth).
- Closest method met in the reading: the continuous-time bandit algorithm of Gyorgy et al. (IJCAI 2007), C-UCB here, which uses an optimistic rate bound by enumerating policies. Dinkelbach iteration, which Theorem 1 reduces to at gamma = 0, uses the exact greedy rate.

## Outcomes

- Useful: the posterior-mean estimate changes final regret of NPG-NIW by more than the equivalence margin in PROTOCOL.md, in either direction, with the late-phase rate bias moving in the direction the mechanism predicts.
- Tie: the 95% interval of the paired difference sits inside the equivalence margin. That says the quantile choice does not matter at this scale.
- Failure: the baseline ordering does not reproduce, or the interval is wider than the margin on both sides (inconclusive).
