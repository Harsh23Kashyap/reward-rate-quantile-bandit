# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-02 before the baseline ran. Verdict was added after.

## Reported

- Source: Tian and Yang, arXiv 2609.36393v1, Section 3.3, Figure 2a (log y-axis) and Appendix D.1, Figure 10 (linear y-axis), family E1, K = 5, 4 contexts, T = 30,000 steps.
- The paper prints no table of bandit numbers. My readings of Figure 10 at step 30,000: NPG-NIW about 110, SPG-NIW about 300, C-UCB tuned about 620. C-UCB with the paper's constants is off the top of Figure 10; Figure 2a puts it near 10^4. These are visual readings of plotted means, not reported values.
- Text claims: NPG-NIW has lower or similar regret than C-UCB, SPG-NIW has higher regret than NPG-NIW, and C-UCB with the theoretical constants fails because the constants are too large.
- Paper protocol: 30 tuning seeds (900 to 929), selection by median final regret, 100 evaluation seeds (0 to 99), grids of 5 by 5 (C-UCB) and 5 by 10 (each policy-gradient agent).

## Ours

- Code: the authors' bandit code at commit 10f388b83dea83c13e8c5e6a307f4ddae2994fae, run unmodified from the shared cache by a private driver (`private/baseline/run_baseline.py`), because the repository has no license. No released outputs, logs or checkpoints exist for the bandit, so this is a small fresh run, not a replay.
- Differences from the paper: 5 tuning seeds (900 to 904) instead of 30; 20 evaluation seeds (0 to 19) instead of 100; grids reduced to 3 by 3: learning rate in {0.3, 1.0, 3.0} by age bound A in {500, 2000, 8000} for NPG-NIW and SPG-NIW, and c1 in {0.1, 1, 10} by c2 in {0.001, 0.01, 0.1} for tuned C-UCB. Same horizon, environment, estimator, selection rule (median of tuning-seed final regret) and regret definition.
- These 20 evaluation seeds are the development slice. They are excluded from the evaluation cohort in PROTOCOL.md.

## Tolerance

Stated before running.

- Primary (ordering): mean final regret over the 20 seeds must order NPG-NIW < SPG-NIW < C-UCB tuned < C-UCB theory. All three pairwise orderings must hold; any reversal is a discrepancy.
- Secondary (scale): NPG-NIW mean final regret within a factor of 2.5 of the 110 figure reading (44 to 275), and SPG-NIW within a factor of 2.5 of 300 (120 to 750). The factor is wide because the values are read off a plot and the grid is reduced.
- A scale miss with the ordering intact is recorded and does not block the extension. An ordering reversal blocks the extension until explained.

## Verdict

Run 2026-12-02 (actual local execution), 1,039 s wall time on 12 workers while the machine's load average was above 300; log `private/baseline/logs/baseline-run1.log`, results `private/baseline/baseline-E1-K5.json`. rho* = 0.701491.

Selected settings (median over 5 tuning seeds): NPG-NIW lr 0.3, A 2000; SPG-NIW lr 0.3, A 8000; C-UCB tuned c1 1.0, c2 0.01; C-UCB theory c1 3032.5, c2 272.2.

Final regret at T = 30,000 over 20 seeds (0 to 19):

| Agent | Mean | SEM | Median |
|---|---|---|---|
| C-UCB theory | 10,568.0 | 11.4 | 10,568.0 |
| C-UCB tuned | 598.0 | 84.4 | 601.2 |
| NPG-NIW | 210.2 | 65.6 | 62.2 |
| SPG-NIW | 202.4 | 18.5 | 199.9 |

- Primary tolerance (mean ordering): partly met. SPG-NIW < C-UCB tuned < C-UCB theory holds, and NPG-NIW < C-UCB tuned holds. NPG-NIW < SPG-NIW fails on the mean (210.2 versus 202.4, a gap of 7.8, well inside one SEM of 65.6). This is a discrepancy under the stated rule.
- Explanation: NPG-NIW final regret is heavy-tailed. 14 of 20 seeds are below 160 and 6 of 20 are above 300 (maximum 882); two are negative. SPG-NIW ranges from 75 to 409. Per seed, NPG-NIW has lower regret than SPG-NIW on 15 of 20 seeds (exact two-sided sign test p = 0.041) and the median ordering matches the paper. With 5 tuning seeds and a 3 by 3 grid the NPG tail is not controlled; the paper's 30 tuning seeds and 50-setting grid may select a setting with fewer bad seeds (not tested).
- Secondary tolerance (scale): met. NPG-NIW mean 210.2 is inside 44 to 275 and SPG-NIW mean 202.4 is inside 120 to 750. C-UCB tuned 598.0 is close to the 620 reading; C-UCB theory 10,568 matches the near 10^4 reading in Figure 2a.
- Decision: the per-seed ordering and the median reproduce the paper's claim; the mean does not at this scale. The extension goes ahead with a per-seed sign test as the primary endpoint because the mean is dominated by a few tail seeds (recorded in PROTOCOL.md, Discriminating power). This verdict is "partly within tolerance", not a clean pass.
