"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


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
    run = os.path.join(PKG, "results", "cohort-a1")
    summary = json.load(open(os.path.join(run, "summary.json")))
    per_image = json.load(open(os.path.join(run, "per_image.json")))
    if data.get("n") != summary["n"]:
        problems.append("n differs from summary.json")
    for arm, rec in summary["arms"].items():
        if data.get("arms", {}).get(arm, {}).get("acc") != rec["acc"]:
            problems.append(f"arm {arm} accuracy differs from summary.json")
    keys = ("file", "region", "country", "object", "sha256", "pred", "correct")
    if [{k: im[k] for k in keys} for im in per_image] != data.get("cases"):
        problems.append("cases differ from per_image.json")
    # Every accuracy the chart prints, rounded to one decimal, must be a claim display value.
    shown = {v for c in data["claims"] for v in c["display_values"]}
    for arm, rec in summary["arms"].items():
        for region, acc in rec["acc"].items():
            label = f"{acc * 100:.1f}"
            if label not in shown:
                problems.append(f"chart label {label} ({arm}, {region}) is not a claim display value")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
