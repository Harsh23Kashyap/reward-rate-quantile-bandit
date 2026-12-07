"""Paired analysis of the extension. Primary: per-seed wins (treatment lower final regret) with an exact two-sided sign test.

Final regret is heavy-tailed and can be negative (development slice: NPG-NIW ranged from -54 to 882 over 20 seeds),
so the mean difference is reported as a secondary measure only.
"""
import json
import sys

import numpy as np
from scipy.stats import binomtest

ALPHA = 0.05
TIE_BAND = (0.30, 0.70)
MIN_PAIRS = 27
B = 10_000


def paired(trials):
    by = {}
    for t in trials:
        by.setdefault(t["seed"], {})[t["arm"]] = t["final_regret"]
    seeds = sorted(s for s, v in by.items() if {"control_p95", "treatment_mean"} <= v.keys())
    return seeds, np.array([by[s]["treatment_mean"] - by[s]["control_p95"] for s in seeds])


def verdict(diff, seed=0):
    diff = diff[diff != 0]
    n = int(diff.size)
    wins = int((diff < 0).sum())
    test = binomtest(wins, n)
    lo, hi = test.proportion_ci(confidence_level=0.95)
    if n < MIN_PAIRS:
        call = "inconclusive (too few pairs)"
    elif test.pvalue < ALPHA:
        call = "treatment lower regret" if wins > n / 2 else "treatment higher regret"
    elif TIE_BAND[0] < lo and hi < TIE_BAND[1]:
        call = "tie"
    else:
        call = "inconclusive"
    rng = np.random.default_rng(seed)
    boots = rng.choice(diff, size=(B, n), replace=True).mean(axis=1)
    return {"n": n, "treatment_wins": wins, "win_rate": wins / n, "win_rate_ci95": [float(lo), float(hi)],
            "sign_test_p": float(test.pvalue), "call": call, "median_diff": float(np.median(diff)),
            "mean_diff": float(diff.mean()), "mean_diff_ci95": [float(x) for x in np.percentile(boots, [2.5, 97.5])]}


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        data = json.load(f)
    seeds, diff = paired(data["trials"])
    print(json.dumps(verdict(diff), indent=1))
