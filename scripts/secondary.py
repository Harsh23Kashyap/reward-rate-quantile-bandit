"""Mechanism check and secondary measures from PROTOCOL.md, per arm, from one trials.json. Written after the seal; not part of it."""
import json
import sys

import numpy as np

ARMS = ("control_p95", "treatment_mean")


def summarize(trials):
    by = {}
    for t in trials:
        by.setdefault(t["seed"], {})[t["arm"]] = t
    seeds = sorted(s for s, v in by.items() if set(ARMS) <= v.keys())
    out = {"paired_seeds": len(seeds), "arms": {}}
    for arm in ARMS:
        reg = np.array([by[s][arm]["final_regret"] for s in seeds])
        bias = np.array([by[s][arm]["late_rho_bias"] for s in seeds])
        opt = np.array([by[s][arm]["late_optimal_frac"] for s in seeds])
        out["arms"][arm] = {"mean_final_regret": float(reg.mean()), "median_final_regret": float(np.median(reg)),
                            "mean_late_rho_bias": float(bias.mean()), "mean_abs_late_rho_bias": float(np.abs(bias).mean()),
                            "mean_late_optimal_frac": float(opt.mean())}
    closer = sum(abs(by[s]["treatment_mean"]["late_rho_bias"]) < abs(by[s]["control_p95"]["late_rho_bias"]) for s in seeds)
    out["treatment_bias_closer_to_zero_seeds"] = int(closer)
    return out


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        print(json.dumps(summarize(json.load(f)["trials"]), indent=1))
