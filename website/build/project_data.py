"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    run = os.path.join(PKG, "results", "cohort-a1")
    summary = json.load(open(os.path.join(run, "summary.json")))
    per_image = json.load(open(os.path.join(run, "per_image.json")))
    data["arms"] = {arm: {"acc": rec["acc"]} for arm, rec in summary["arms"].items()}
    data["n"] = summary["n"]
    data["cases"] = [{k: im[k] for k in ("file", "region", "country", "object", "sha256", "pred", "correct")} for im in per_image]
    data["source_sha256"] = {"results/cohort-a1/summary.json": sha256(os.path.join(run, "summary.json")),
                             "results/cohort-a1/per_image.json": sha256(os.path.join(run, "per_image.json"))}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
