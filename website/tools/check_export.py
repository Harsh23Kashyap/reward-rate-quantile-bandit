"""Check an exported seed comparison against the site's data file and claims.json. Exit 1 on any mismatch."""
import json
import os
import sys

WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEB)


def main(path):
    exp = json.load(open(path))
    data_path = os.path.join(WEB, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(WEB, "public", "data.json")
    data = json.load(open(data_path))
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the data file")
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim ids missing or not in claims.json")
    seeds = {r["seed"]: r for r in data["seeds"]}
    for key in ("selected", "compare"):
        row = exp.get(key)
        if not isinstance(row, dict) or row.get("seed") not in seeds:
            problems.append(f"{key} seed missing or unknown")
        elif row != seeds[row["seed"]]:
            problems.append(f"{key} seed {row['seed']} values differ from the data file")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
