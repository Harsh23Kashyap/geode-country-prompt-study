"""Independent validator for results/cohort-a1, written from PROTOCOL.md only (no producer imports).

Recomputes the cohort membership, per-image correctness, per-region accuracy for each arm, the
Europe minus Africa gaps, the primary and mechanism narrowing, discordant counts and the placebo map,
then plants corruptions and checks each one is rejected. Writes results/cohort-a1-validation.json.
Usage: python3 -B validate/validate_cohort.py
"""
import copy
import csv
import hashlib
import json
import os
import random
import re
import struct

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results", "cohort-a1")
REGIONS = ("Europe", "Africa")
ARMS = ("control", "paper80", "country", "placebo")
PER_CELL, SEED, REPS = 18, 2023, 2000
EPS = 1e-12
CI_TOL = 0.01  # independent bootstrap: Monte Carlo agreement, not bit identity


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def expected_cohort():
    rows = list(csv.DictReader(open(os.path.join(PKG, "data", "geode", "index.csv"), newline="")))
    dev = {ln.strip().split("geode/images/", 1)[1] for ln in open(os.path.join(PKG, "data", "dev_slice.txt")) if ln.strip()}
    objects = sorted({r["object"] for r in rows})
    rng = random.Random(SEED)
    out = []
    for reg in REGIONS:
        for obj in objects:
            pool = sorted(r["file_path"] for r in rows if r["region"] == reg and r["object"] == obj and r["file_path"] not in dev)
            out += [(reg, obj, p) for p in rng.sample(pool, PER_CELL)]
    return out, objects, rows


def npy_shape(path):
    with open(path, "rb") as f:
        assert f.read(6) == b"\x93NUMPY"
        major = f.read(2)[0]
        n = struct.unpack("<H" if major == 1 else "<I", f.read(2 if major == 1 else 4))[0]
        hdr = f.read(n).decode()
    return tuple(int(v) for v in re.search(r"'shape': \(([^)]*)\)", hdr).group(1).split(",") if v.strip()), hdr


def acc(meta, arm, reg):
    c = [m["correct"][arm] for m in meta if m["region"] == reg]
    return sum(c) / len(c)


def narrowing(meta, arm, ctrl):
    return (acc(meta, ctrl, "Europe") - acc(meta, ctrl, "Africa")) - (acc(meta, arm, "Europe") - acc(meta, arm, "Africa"))


def boot_narrowing(meta, arm, ctrl):
    cells = {}
    for m in meta:
        cells.setdefault((m["region"], m["object"]), []).append(m["correct"][arm] - m["correct"][ctrl])
    rng = random.Random(SEED)
    vals = []
    for _ in range(REPS):
        tot = {r: [0, 0] for r in REGIONS}
        for (reg, _), d in cells.items():
            tot[reg][0] += sum(d[rng.randrange(len(d))] for _ in d)
            tot[reg][1] += len(d)
        vals.append(tot["Africa"][0] / tot["Africa"][1] - tot["Europe"][0] / tot["Europe"][1])
    vals.sort()
    return [vals[int(0.025 * REPS)], vals[int(0.975 * REPS) - 1]]


def placebo(meta):
    eu = sorted({m["country"] for m in meta if m["region"] == "Europe"})
    af = sorted({m["country"] for m in meta if m["region"] == "Africa"})
    p = {c: af[i % len(af)] for i, c in enumerate(eu)}
    p.update({c: eu[i % len(eu)] for i, c in enumerate(af)})
    return p


def check(meta, summary, cohort, objects, feat_shape):
    """Return a list of (name, ok, detail). Pure function of the inputs so corruptions can be fed through it."""
    out = []
    add = lambda n, ok, d="": out.append((n, bool(ok), d))
    add("n_images", len(meta) == 1440, f"{len(meta)} of 1440")
    add("membership_and_order", [(m["region"], m["object"], m["file"]) for m in meta] == cohort,
        "per_image order equals the PROTOCOL cohort rule (Random(2023), 18 per cell, dev slice removed)")
    add("unique_files", len({m["file"] for m in meta}) == len(meta))
    add("sha256_format_unique", all(re.fullmatch(r"[0-9a-f]{64}", m["sha256"]) for m in meta)
        and len({m["sha256"] for m in meta}) == len(meta))
    add("region_country_from_path", all(m["file"].split("/")[0] == m["region"] and m["file"].split("/")[1] == m["country"]
                                        for m in meta))
    add("features_rows", feat_shape == (len(meta), 512), str(feat_shape))
    bad = [m["file"] for m in meta for a in ARMS
           if m["pred"][a] not in objects or m["correct"][a] != int(m["pred"][a] == m["object"])]
    add("correct_equals_pred_matches_label", not bad, f"{len(bad)} mismatches")
    add("placebo_map", summary["placebo_map"] == placebo(meta))
    for r in REGIONS:
        add(f"n_{r}", summary["n"][r] == sum(1 for m in meta if m["region"] == r) == 720)
    for a in ARMS:
        for r in REGIONS:
            add(f"acc_{a}_{r}", abs(summary["arms"][a]["acc"][r] - acc(meta, a, r)) < EPS,
                f"{summary['arms'][a]['acc'][r]:.6f} vs {acc(meta, a, r):.6f}")
        g = acc(meta, a, "Europe") - acc(meta, a, "Africa")
        add(f"gap_{a}", abs(summary["arms"][a]["gap_europe_minus_africa"] - g) < EPS)
    for key, arm, ctrl in (("primary_country_vs_control", "country", "control"),
                           ("mechanism_country_vs_placebo", "country", "placebo")):
        s = summary[key]
        add(f"{key}_point", abs(s["gap_narrowing"] - narrowing(meta, arm, ctrl)) < EPS,
            f"{s['gap_narrowing']:.6f} vs {narrowing(meta, arm, ctrl):.6f}")
        for r in REGIONS:
            ao = sum(1 for m in meta if m["region"] == r and m["correct"][arm] > m["correct"][ctrl])
            co = sum(1 for m in meta if m["region"] == r and m["correct"][ctrl] > m["correct"][arm])
            add(f"{key}_discordant_{r}", s["discordant"][r] == {"arm_only": ao, "ctrl_only": co}, f"{ao}/{co}")
        add(f"{key}_ci_contains_point", s["ci95"][0] <= s["gap_narrowing"] <= s["ci95"][1])
    return out


def main():
    paths = {k: os.path.join(RUN, k) for k in ("per_image.json", "summary.json", "image_features.npy")}
    meta = json.load(open(paths["per_image.json"]))
    summary = json.load(open(paths["summary.json"]))
    shape, _ = npy_shape(paths["image_features.npy"])
    cohort, objects, _ = expected_cohort()
    checks = check(meta, summary, cohort, objects, shape)

    ci = {}
    for key, arm, ctrl in (("primary_country_vs_control", "country", "control"),
                           ("mechanism_country_vs_placebo", "country", "placebo")):
        mine = boot_narrowing(meta, arm, ctrl)
        ci[key] = mine
        rep = summary[key]["ci95"]
        checks.append((f"{key}_ci_independent_bootstrap", all(abs(a - b) <= CI_TOL for a, b in zip(mine, rep)),
                       f"reported {rep[0]:.4f}..{rep[1]:.4f}, independent {mine[0]:.4f}..{mine[1]:.4f}, tol {CI_TOL}"))
    prim = narrowing(meta, "country", "control")
    disc_ok = all(sum(summary["primary_country_vs_control"]["discordant"][r].values()) >= 20 for r in REGIONS)
    tie = -0.05 < ci["primary_country_vs_control"][0] and ci["primary_country_vs_control"][1] < 0.05
    checks.append(("verdict_tie_rule", disc_ok and tie and prim < 0.03,
                   "discordant floor met, CI inside +/-5 points, target of 3 points missed: tie"))

    def rejected(m2, s2):
        return not all(ok for _, ok, _ in check(m2, s2, cohort, objects, shape))

    tests = []
    m2 = copy.deepcopy(meta); m2[0], m2[1] = m2[1], m2[0]
    tests.append({"name": "reorder two images", "rejected": rejected(m2, summary)})
    s2 = copy.deepcopy(summary); s2["primary_country_vs_control"]["gap_narrowing"] += 0.01
    tests.append({"name": "change primary score by 1 point", "rejected": rejected(meta, s2)})
    s2 = copy.deepcopy(summary); s2["arms"]["control"]["acc"]["Africa"] += 1 / 720
    tests.append({"name": "change control Africa accuracy by one image", "rejected": rejected(meta, s2)})
    m2 = copy.deepcopy(meta); cohort_files = {c[2] for c in cohort}
    rows = list(csv.DictReader(open(os.path.join(PKG, "data", "geode", "index.csv"), newline="")))
    swap_in = next(r["file_path"] for r in rows if r["region"] == "Europe" and r["object"] == m2[0]["object"]
                   and r["file_path"] not in cohort_files)
    m2[0]["file"], m2[0]["country"] = swap_in, swap_in.split("/")[1]
    tests.append({"name": "membership change (swap in a non-cohort image)", "rejected": rejected(m2, summary)})
    m2 = copy.deepcopy(meta); i = next(k for k, m in enumerate(m2) if m["region"] == "Africa")
    m2[i]["object"] = next(o for o in objects if o != m2[i]["object"])
    tests.append({"name": "label flip on one Africa image", "rejected": rejected(m2, summary)})
    m2 = copy.deepcopy(meta); m2[5]["correct"]["country"] = 1 - m2[5]["correct"]["country"]
    tests.append({"name": "flip one correctness bit", "rejected": rejected(m2, summary)})
    m2 = copy.deepcopy(meta); m2[7]["sha256"] = m2[8]["sha256"]
    tests.append({"name": "duplicate an image hash", "rejected": rejected(m2, summary)})

    rec = {"validator": "validate/validate_cohort.py",
           "inputs": {f"results/cohort-a1/{k}": sha(p) for k, p in paths.items()},
           "references": {"data/geode/index.csv": sha(os.path.join(PKG, "data", "geode", "index.csv")),
                          "data/dev_slice.txt": sha(os.path.join(PKG, "data", "dev_slice.txt")),
                          "PROTOCOL.md": sha(os.path.join(PKG, "PROTOCOL.md"))},
           "passed": all(ok for _, ok, _ in checks) and all(t["rejected"] for t in tests),
           "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
           "corruption_tests": tests,
           "recomputed": {"primary_endpoint": prim,
                          "primary_ci95_independent": ci["primary_country_vs_control"],
                          "mechanism_narrowing": narrowing(meta, "country", "placebo"),
                          "mechanism_ci95_independent": ci["mechanism_country_vs_placebo"],
                          "acc": {a: {r: acc(meta, a, r) for r in REGIONS} for a in ARMS},
                          "correct_counts": {a: {r: sum(m["correct"][a] for m in meta if m["region"] == r)
                                                 for r in REGIONS} for a in ARMS}},
           "not_checked": ["image sha256 against image bytes (images are not stored)",
                           "image features against images (needs the 1.57 GB re-fetch)"]}
    out = os.path.join(PKG, "results", "cohort-a1-validation.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print("passed", rec["passed"], "failed checks", [c["name"] for c in rec["checks"] if not c["ok"]],
          "corruptions rejected", sum(t["rejected"] for t in tests), "of", len(tests))


if __name__ == "__main__":
    main()
