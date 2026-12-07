"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run1")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    trials = json.load(open(os.path.join(RUN, "trials.json")))["trials"]
    truth = {(t["arm"], t["seed"]): t for t in trials}
    if len(data["seeds"]) * 2 != len(trials):
        problems.append("seed count differs from trials.json")
    wins = 0
    for row in data["seeds"]:
        for arm in ("control_p95", "treatment_mean"):
            t = truth.get((arm, row["seed"]))
            if t is None:
                problems.append(f"seed {row['seed']} {arm} not in trials.json")
                continue
            for k in ("final_regret", "late_rho_bias", "late_optimal_frac"):
                if row[arm][k] != t[k]:
                    problems.append(f"seed {row['seed']} {arm} {k} differs")
        expect = truth[("treatment_mean", row["seed"])]["final_regret"] - truth[("control_p95", row["seed"])]["final_regret"]
        if row["diff_final_regret"] != expect:
            problems.append(f"seed {row['seed']} difference differs")
        wins += row["diff_final_regret"] < 0
    primary = json.load(open(os.path.join(RUN, "primary.json")))
    for k in ("n", "treatment_wins", "call"):
        if data["primary"][k] != primary[k]:
            problems.append(f"primary {k} differs")
    if wins != primary["treatment_wins"]:
        problems.append("treatment wins recomputed from seeds differ from primary.json")
    if data["sources"]["trials_sha256"] != hashlib.sha256(open(os.path.join(RUN, "trials.json"), "rb").read()).hexdigest():
        problems.append("trials.json hash differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
