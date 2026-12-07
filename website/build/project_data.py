"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run1")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def seed_rows(trials):
    by_seed = {}
    for t in trials:
        by_seed.setdefault(t["seed"], {})[t["arm"]] = {k: t[k] for k in ("final_regret", "late_rho_bias", "late_optimal_frac")}
    rows = []
    for seed in sorted(by_seed):
        arms = by_seed[seed]
        assert set(arms) == {"control_p95", "treatment_mean"}, f"seed {seed} is not paired"
        rows.append({"seed": seed, "control_p95": arms["control_p95"], "treatment_mean": arms["treatment_mean"],
                     "diff_final_regret": arms["treatment_mean"]["final_regret"] - arms["control_p95"]["final_regret"]})
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    trials = json.load(open(os.path.join(RUN, "trials.json")))
    primary = json.load(open(os.path.join(RUN, "primary.json")))
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "seeds": seed_rows(trials["trials"]),
            "primary": {k: primary[k] for k in ("n", "treatment_wins", "call")},
            "sources": {"trials": "results/extension/run1/trials.json", "trials_sha256": sha256(os.path.join(RUN, "trials.json"))}}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
