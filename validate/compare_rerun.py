"""Compare the clean rerun (results/extension/<rerun>) with the first run under PROTOCOL.md's rule:
every per-seed final regret within 1e-6 relative. Also compares the per-trial mechanism fields and the primary
endpoint recomputed by validate_extension.recompute. Writes results/rerun.json (refuses to overwrite).
Usage: python3 validate/compare_rerun.py <first_run> <rerun> <command used for the rerun>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import PKG, recompute  # noqa: E402

TOL = 1e-6


def load(run):
    with open(os.path.join(PKG, "results", "extension", run, "trials.json")) as f:
        return json.load(f)


def main(first, rerun, cmd):
    out = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    a, b = load(first), load(rerun)
    ia = {(t["seed"], t["arm"]): t for t in a["trials"]}
    ib = {(t["seed"], t["arm"]): t for t in b["trials"]}
    diffs = []
    if set(ia) != set(ib):
        diffs.append({"field": "trials membership", "only_first": sorted(set(ia) - set(ib)),
                      "only_rerun": sorted(set(ib) - set(ia))})
    for key in sorted(set(ia) & set(ib)):
        for fld in ("final_regret", "late_rho_bias", "late_optimal_frac"):
            x, y = ia[key][fld], ib[key][fld]
            if abs(x - y) > TOL * max(abs(x), abs(y), 1e-12):
                diffs.append({"field": f"trials[seed={key[0]},arm={key[1]}].{fld}", "first": x, "rerun": y})
    for fld in ("hp", "rho_star", "cohort", "upstream_commit"):
        if a[fld] != b[fld]:
            diffs.append({"field": fld, "first": a[fld], "rerun": b[fld]})
    pa, pb = recompute(a["trials"])[0], recompute(b["trials"])[0]
    for fld in ("n", "treatment_wins", "call"):
        if pa[fld] != pb[fld]:
            diffs.append({"field": f"primary.{fld}", "first": pa[fld], "rerun": pb[fld]})
    rp = os.path.join(PKG, "results", "extension", rerun, "primary.json")
    fp = os.path.join(PKG, "results", "extension", first, "primary.json")
    compared = ["trials[*].final_regret", "trials[*].late_rho_bias", "trials[*].late_optimal_frac", "hp", "rho_star",
                "cohort", "upstream_commit", "primary.n", "primary.treatment_wins", "primary.call"]
    if os.path.exists(rp):
        ja, jb = json.load(open(fp)), json.load(open(rp))
        if ja != jb:
            diffs.append({"field": "primary.json (sealed analyze.py output, exact)", "first": ja, "rerun": jb})
        compared.append("primary.json (exact)")
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv, uv.lock), no rebuild; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so no cached "
                          "bytecode is read or written; new run directory",
           "commands": [cmd], "first_run": f"results/extension/{first}", "rerun": f"results/extension/{rerun}",
           "compared": compared, "excluded_fields": ["seconds", "progress.jsonl t", "progress.jsonl row order"],
           "tolerances": {"trials[*].*": f"{TOL} relative (PROTOCOL.md Rerun tolerance)", "primary.*": "exact"},
           "pairs_compared": len(set(ia) & set(ib)), "matched": not diffs, "differences": diffs}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']}; {rec['pairs_compared']} trials compared; {len(diffs)} differences -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
