"""Independent validator for the sealed extension run.

Reads only raw outputs, the receipts, PROTOCOL.md, the seal and the baseline settings. It does not import any
producer module; the sign test and the Clopper-Pearson interval are computed here from their definitions.
Usage: python3 validate/validate_extension.py [run_name] [record_name]
Writes results/<record_name>-validation.json (refuses to overwrite).
"""
import ast
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = ("control_p95", "treatment_mean")
COHORT = list(range(1000, 1030))
RHO_STAR_PROTOCOL = 0.701491
COMMIT = "10f388b83dea83c13e8c5e6a307f4ddae2994fae"
ALPHA, TIE_BAND, MIN_PAIRS = 0.05, (0.30, 0.70), 27
REL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def close(a, b, rel=REL):
    return abs(a - b) <= rel * max(1.0, abs(a), abs(b))


def binom_pmf(k, n):
    return math.comb(n, k) / 2 ** n


def sign_test_p(wins, n):
    """Exact two-sided binomial test at p = 0.5: sum of outcomes no more likely than the observed one."""
    obs = binom_pmf(wins, n)
    return min(1.0, sum(binom_pmf(k, n) for k in range(n + 1) if binom_pmf(k, n) <= obs * (1 + 1e-7)))


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def _bisect(f, lo, hi):
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def clopper_pearson(k, n, level=0.95):
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else _bisect(lambda p: 1 - binom_cdf(k - 1, n, p) >= a, 0.0, 1.0)
    hi = 1.0 if k == n else _bisect(lambda p: binom_cdf(k, n, p) < a, 0.0, 1.0)
    return lo, hi


def median(xs):
    s = sorted(xs)
    m = len(s) // 2
    return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2


def recompute(trials):
    by = {}
    for t in trials:
        by.setdefault(t["seed"], {})[t["arm"]] = t
    seeds = sorted(s for s, v in by.items() if set(ARMS) <= v.keys())
    diff = [by[s]["treatment_mean"]["final_regret"] - by[s]["control_p95"]["final_regret"] for s in seeds]
    nz = [d for d in diff if d != 0]
    n, wins = len(nz), sum(d < 0 for d in nz)
    p = sign_test_p(wins, n)
    lo, hi = clopper_pearson(wins, n)
    if n < MIN_PAIRS:
        call = "inconclusive (too few pairs)"
    elif p < ALPHA:
        call = "treatment lower regret" if wins > n / 2 else "treatment higher regret"
    elif TIE_BAND[0] < lo and hi < TIE_BAND[1]:
        call = "tie"
    else:
        call = "inconclusive"
    prim = {"n": n, "treatment_wins": wins, "win_rate": wins / n, "win_rate_ci95": [lo, hi], "sign_test_p": p,
            "call": call, "median_diff": median(nz), "mean_diff": sum(nz) / n}
    sec = {"paired_seeds": len(seeds), "arms": {}}
    for arm in ARMS:
        reg = [by[s][arm]["final_regret"] for s in seeds]
        bias = [by[s][arm]["late_rho_bias"] for s in seeds]
        opt = [by[s][arm]["late_optimal_frac"] for s in seeds]
        sec["arms"][arm] = {"mean_final_regret": sum(reg) / len(reg), "median_final_regret": median(reg),
                            "mean_late_rho_bias": sum(bias) / len(bias),
                            "mean_abs_late_rho_bias": sum(abs(b) for b in bias) / len(bias),
                            "mean_late_optimal_frac": sum(opt) / len(opt)}
    sec["treatment_bias_closer_to_zero_seeds"] = sum(
        abs(by[s]["treatment_mean"]["late_rho_bias"]) < abs(by[s]["control_p95"]["late_rho_bias"]) for s in seeds)
    return prim, sec


def row_key(r):
    return (r["arm"], r["seed"], r["final_regret"], r["late_rho_bias"], r["late_optimal_frac"])


def validate(data, progress, primary, secondary, hp_sealed):
    """Return a list of (name, ok, detail). Pure function of the loaded outputs so corruptions can be tested."""
    checks = []
    tr = data["trials"]

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("cohort field equals protocol seeds 1000 to 1029", data["cohort"] == COHORT)
    pairs = [(t["seed"], t["arm"]) for t in tr]
    add("60 trials, one per seed and arm, no duplicates",
        len(tr) == 60 and len(set(pairs)) == 60 and set(pairs) == {(s, a) for s in COHORT for a in ARMS},
        f"{len(tr)} trials, {len(set(pairs))} distinct seed-arm pairs")
    add("trials sorted by (seed, arm) as written by the runner", pairs == sorted(pairs))
    add("rho_star matches protocol 0.701491", abs(data["rho_star"] - RHO_STAR_PROTOCOL) < 5e-7, str(data["rho_star"]))
    add("upstream commit matches protocol", data["upstream_commit"] == COMMIT)
    add("hyperparameters equal the sealed baseline selection", data["hp"] == hp_sealed, str(data["hp"]))
    ranges = all(0.0 <= t["late_optimal_frac"] <= 1.0 and math.isfinite(t["final_regret"])
                 and abs(t["late_rho_bias"]) < 1.0 for t in tr)
    add("value ranges (optimal fraction in [0, 1], finite regret, |bias| < 1)", ranges)
    # late_optimal_frac is a count over 10,000 late steps, so it must be a multiple of 1e-4
    add("late_optimal_frac is k / 10,000 for every trial",
        all(abs(t["late_optimal_frac"] * 10_000 - round(t["late_optimal_frac"] * 10_000)) < 1e-6 for t in tr))
    prog = sorted(row_key({k: v for k, v in r.items() if k != "t"}) for r in progress)
    add("progress.jsonl rows equal trials.json rows (as multisets)", prog == sorted(row_key(t) for t in tr),
        f"{len(progress)} progress rows")
    prim, sec = recompute(tr)
    for k in ("n", "treatment_wins", "call"):
        add(f"primary.{k} recomputed", prim[k] == primary[k], f"recomputed {prim[k]}, reported {primary[k]}")
    for k in ("win_rate", "sign_test_p", "median_diff", "mean_diff"):
        add(f"primary.{k} recomputed", close(prim[k], primary[k], 1e-6), f"recomputed {prim[k]}, reported {primary[k]}")
    add("primary.win_rate_ci95 (Clopper-Pearson) recomputed",
        all(close(a, b, 1e-6) for a, b in zip(prim["win_rate_ci95"], primary["win_rate_ci95"])),
        f"recomputed {prim['win_rate_ci95']}")
    lo, hi = primary["mean_diff_ci95"]
    add("bootstrap interval brackets the mean difference (not recomputed: resampling stream)", lo < prim["mean_diff"] < hi)
    add("secondary.paired_seeds recomputed", sec["paired_seeds"] == secondary["paired_seeds"])
    add("secondary.treatment_bias_closer_to_zero_seeds recomputed",
        sec["treatment_bias_closer_to_zero_seeds"] == secondary["treatment_bias_closer_to_zero_seeds"],
        f"recomputed {sec['treatment_bias_closer_to_zero_seeds']}")
    ok_sec = all(close(sec["arms"][a][k], secondary["arms"][a][k], 1e-9) for a in ARMS for k in sec["arms"][a])
    add("secondary per-arm means and medians recomputed", ok_sec)
    return checks, prim, sec


def main(run, record):
    rdir = os.path.join(PKG, "results", "extension", run)
    out = os.path.join(PKG, "results", f"{record}-validation.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    files = {f"results/extension/{run}/{n}": os.path.join(rdir, n)
             for n in ("trials.json", "progress.jsonl", "primary.json", "secondary.json")}
    data = json.load(open(files[f"results/extension/{run}/trials.json"]))
    progress = [json.loads(l) for l in open(files[f"results/extension/{run}/progress.jsonl"]) if l.strip()]
    primary = json.load(open(files[f"results/extension/{run}/primary.json"]))
    secondary = json.load(open(files[f"results/extension/{run}/secondary.json"]))
    hp_sealed = json.load(open(os.path.join(PKG, "private/baseline/baseline-E1-K5.json")))["selected"]["ctx_niw_pg_acc"]
    inputs = {k: sha256(v) for k, v in files.items()}
    checks, prim, sec = validate(data, progress, primary, secondary, hp_sealed)

    # hashes: seal still matches, and the analysis receipt names this exact trials.json
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))["files"]
    bad = [f for f, h in seal.items() if sha256(os.path.join(PKG, f)) != h]
    checks.append({"name": "sealed files unchanged (results/freeze.json)", "ok": not bad, "detail": f"changed: {bad}"})
    proto = open(os.path.join(PKG, "PROTOCOL.md")).read()
    checks.append({"name": "PROTOCOL.md states cohort 1000 to 1029 and n = 30",
                   "ok": bool(re.search(r"seeds 1000 to 1029 \(n = 30\)", proto))})
    rcpt = os.path.join(PKG, "results", "extension-receipts", f"{run}-analyze.json.gz")
    if os.path.exists(rcpt):
        r = json.load(gzip.open(rcpt))
        hashes = ast.literal_eval(r["input_sha256"]) if isinstance(r["input_sha256"], str) else r["input_sha256"]
        tj = [h for p, h in hashes.items() if p.endswith(f"{run}/trials.json")]
        checks.append({"name": "analysis receipt input hash equals trials.json sha256",
                       "ok": tj == [inputs[f"results/extension/{run}/trials.json"]], "detail": str(tj)})
        checks.append({"name": "analysis receipt stdout equals primary.json",
                       "ok": json.loads(r["stdout"]) == primary})
    else:
        checks.append({"name": "analysis receipt present", "ok": False, "detail": rcpt})

    def rejected(mut):
        d, p, pr, se = copy.deepcopy(data), copy.deepcopy(progress), copy.deepcopy(primary), copy.deepcopy(secondary)
        mut(d, p, pr, se)
        c, _, _ = validate(d, p, pr, se, hp_sealed)
        return not all(x["ok"] for x in c)

    def reorder(d, p, pr, se):
        d["trials"][0], d["trials"][5] = d["trials"][5], d["trials"][0]

    def score(d, p, pr, se):
        d["trials"][1]["final_regret"] += 1.0

    def score_both(d, p, pr, se):  # change a score in trials and progress together, so only the recomputation can catch it
        t = d["trials"][1]
        for r in p:
            if r["seed"] == t["seed"] and r["arm"] == t["arm"]:
                r["final_regret"] = -1e4
        t["final_regret"] = -1e4

    def membership(d, p, pr, se):
        d["trials"] = [t for t in d["trials"] if t["seed"] != 1007]

    def membership_swap(d, p, pr, se):
        for t in d["trials"]:
            if t["seed"] == 1029:
                t["seed"] = 999

    def label_flip(d, p, pr, se):
        for t in d["trials"]:
            if t["seed"] == 1001:
                t["arm"] = "treatment_mean" if t["arm"] == "control_p95" else "control_p95"
        d["trials"].sort(key=lambda t: (t["seed"], t["arm"]))

    def reported(d, p, pr, se):
        pr["treatment_wins"] = 13

    tests = [("reorder two trial rows", reorder), ("change one final_regret in trials.json", score),
             ("change one final_regret in trials.json and progress.jsonl", score_both),
             ("drop seed 1007 (membership)", membership), ("replace seed 1029 with 999 (membership)", membership_swap),
             ("flip arm labels on seed 1001", label_flip), ("change reported win count", reported)]
    corruption = [{"name": n, "rejected": rejected(f)} for n, f in tests]
    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corruption)
    rec = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed, "checks": checks,
           "corruption_tests": corruption,
           "recomputed": {"primary_endpoint": prim["treatment_wins"], "pairs": prim["n"],
                          "sign_test_p": prim["sign_test_p"], "win_rate_ci95": prim["win_rate_ci95"],
                          "call": prim["call"], "secondary": sec}}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={passed}; {sum(c['ok'] for c in checks)} of {len(checks)} checks ok; "
          f"{sum(c['rejected'] for c in corruption)} of {len(corruption)} corruptions rejected -> {out}")
    for c in checks + corruption:
        if not c.get("ok", c.get("rejected")):
            print("FAIL", c)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run1", sys.argv[2] if len(sys.argv) > 2 else "extension")
