"""Check a comparison exported from the photo sheet against the site's data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the export's data hash, claim ids and every pinned photo match the saved data.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = ("control", "country", "placebo", "paper80")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    export = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("schema") != 1 or export.get("kind") != "geode-country-prompt-comparison":
        problems.append("not a comparison export")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in data["claims"]}
    for cid in export.get("claim_ids", []):
        if cid not in claim_ids:
            problems.append(f"unknown claim id {cid}")
    by_sha = {c["sha256"]: c for c in data["cases"]}
    cases = export.get("cases", [])
    if not 1 <= len(cases) <= 2:
        problems.append(f"expected 1 or 2 pinned photos, found {len(cases)}")
    for case in cases:
        src = by_sha.get(case.get("sha256"))
        if src is None:
            problems.append(f"photo {case.get('file')} is not in the cohort")
            continue
        for key in ("file", "region", "country", "object"):
            if case.get(key) != src[key]:
                problems.append(f"{src['file']}: {key} differs")
        for arm in ARMS:
            if case.get("pred", {}).get(arm) != src["pred"][arm] or case.get("correct", {}).get(arm) != src["correct"][arm]:
                problems.append(f"{src['file']}: {arm} prediction differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(cases)} photos)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
