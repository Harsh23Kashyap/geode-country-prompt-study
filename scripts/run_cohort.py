"""Sealed evaluation runner for PROTOCOL.md.

`python run_cohort.py` checks the seal, refuses an existing run directory, then runs the worker once under a
gzip receipt. Images are streamed from the official zip, checked against their CRC32, encoded, and dropped;
only features, hashes and per-image results are kept.
"""
import concurrent.futures as cf
import hashlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = "../.."
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
import geode_clip as gc  # noqa: E402

REGIONS = ("Europe", "Africa")
PER_CELL = 18
SEED = 2023
BOOT_REPS = 2000
WORKERS = 8
WEIGHTS = (f"{ROOT}/cache/models/timm-vit_base_patch32_clip_224.openai@a6f597a30f7b82c51704746581f9a4e41421e878/"
           "open_clip_model.safetensors")
WEIGHTS_SHA256_FILE = os.path.join(PKG, "environment", "weights.sha256")
RUN_DIR = os.path.join(PKG, "results", "cohort")


def placebo_map(countries_by_region):
    """Each country is paired with a fixed country of the other region, by sorted position."""
    eu, af = sorted(countries_by_region["Europe"]), sorted(countries_by_region["Africa"])
    out = {c: af[i % len(af)] for i, c in enumerate(eu)}
    out.update({c: eu[i % len(eu)] for i, c in enumerate(af)})
    return out


def cohort(rows):
    dev = {n.strip()[len("geode/images/"):] for n in open(os.path.join(PKG, "data", "dev_slice.txt")) if n.strip()}
    return gc.draw_cohort(rows, REGIONS, PER_CELL, SEED, exclude=dev)


def arm_prompts(objects, country=None):
    if country is None:
        return [[gc.GENERIC.format(gc.class_text(o))] for o in objects]
    return [[gc.COUNTRY.format(gc.class_text(o), gc.country_text(country))] for o in objects]


def worker(run_dir):
    import numpy as np
    from PIL import Image
    from open_clip.zero_shot_metadata import OPENAI_IMAGENET_TEMPLATES
    from prt import integrity
    import zip_fetch

    rows = gc.read_index(os.path.join(PKG, "data", "geode", "index.csv"))
    entries = {e["name"]: e for e in json.load(open(os.path.join(PKG, "data", "zip_index.json")))["entries"]}
    items = cohort(rows)
    objects = sorted({r["object"] for r in rows})
    progress = os.path.join(run_dir, "progress.jsonl")
    model, preprocess, tok = gc.load_model(WEIGHTS)

    def get(item):
        data = zip_fetch.read_member(entries["geode/images/" + item[2]])
        return item, hashlib.sha256(data).hexdigest(), data

    feats, meta, t0 = [], [], time.time()
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for k, (item, digest, data) in enumerate(pool.map(get, items)):
            f = gc.image_features(model, preprocess, [Image.open(io.BytesIO(data))])
            feats.append(f[0].numpy())
            meta.append({"file": item[2], "region": item[0], "object": item[1],
                         "country": gc.country_of(item[2]), "sha256": digest})
            if k % 50 == 0:
                integrity.append_progress(progress, {"done": k + 1, "of": len(items), "s": round(time.time() - t0, 1)})
    feats = np.stack(feats)
    with integrity.open_new(os.path.join(run_dir, "image_features.npy"), "xb") as f:
        np.save(f, feats)

    import torch
    x = torch.from_numpy(feats)
    countries = sorted({m["country"] for m in meta})
    by_region = {r: sorted({m["country"] for m in meta if m["region"] == r}) for r in REGIONS}
    swap = placebo_map(by_region)
    protos = {"control": gc.text_prototypes(model, tok, arm_prompts(objects)),
              "paper80": gc.text_prototypes(model, tok, [[t(gc.class_text(o)) for t in OPENAI_IMAGENET_TEMPLATES]
                                                         for o in objects])}
    for c in countries:
        protos["c:" + c] = gc.text_prototypes(model, tok, arm_prompts(objects, c))

    def predict(i, key):
        return objects[int((x[i:i + 1] @ protos[key].T).argmax())]

    for i, m in enumerate(meta):
        m["pred"] = {"control": predict(i, "control"), "paper80": predict(i, "paper80"),
                     "country": predict(i, "c:" + m["country"]), "placebo": predict(i, "c:" + swap[m["country"]])}
        m["correct"] = {a: int(p == m["object"]) for a, p in m["pred"].items()}
    with integrity.open_new(os.path.join(run_dir, "per_image.json")) as f:
        json.dump(meta, f)
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summarise(meta, swap), f, indent=1)


def summarise(meta, swap):
    region = [m["region"] for m in meta]
    strata = [m["object"] for m in meta]
    out = {"n": {r: region.count(r) for r in REGIONS}, "placebo_map": swap, "arms": {}}
    for arm in ("control", "paper80", "country", "placebo"):
        c = [m["correct"][arm] for m in meta]
        acc = {r: gc.accuracy([v for v, g in zip(c, region) if g == r]) for r in REGIONS}
        ce = [v for v, g in zip(c, region) if g == "Europe"]
        ca = [v for v, g in zip(c, region) if g == "Africa"]
        se = [s for s, g in zip(strata, region) if g == "Europe"]
        sa = [s for s, g in zip(strata, region) if g == "Africa"]
        out["arms"][arm] = {"acc": acc, "gap_europe_minus_africa": acc["Europe"] - acc["Africa"],
                            "gap_ci95": gc.gap_bootstrap(ce, se, ca, sa, BOOT_REPS, SEED)}
    for name, arm, ctrl in (("primary_country_vs_control", "country", "control"),
                            ("mechanism_country_vs_placebo", "country", "placebo")):
        a = [m["correct"][arm] for m in meta]
        b = [m["correct"][ctrl] for m in meta]
        point, lo, hi = gc.paired_change_bootstrap(a, b, region, strata, BOOT_REPS, SEED)
        disc = {r: {"arm_only": sum(1 for x, y, g in zip(a, b, region) if g == r and x > y),
                    "ctrl_only": sum(1 for x, y, g in zip(a, b, region) if g == r and y > x)} for r in REGIONS}
        out[name] = {"gap_narrowing": point, "ci95": [lo, hi], "discordant": disc}
    return out


def main(run_dir=RUN_DIR):
    from prt import integrity
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    if integrity.sha256_file(WEIGHTS) != open(WEIGHTS_SHA256_FILE).read().split()[0]:
        sys.exit("weights sha256 does not match environment/weights.sha256")
    os.makedirs(run_dir, exist_ok=False)
    receipt = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--worker", run_dir],
                                         os.path.join(run_dir, "receipt.json.gz"), cwd=PKG, timeout=5400,
                                         env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"})
    print("returncode", receipt["returncode"], "seconds", receipt["seconds"])
    sys.exit(0 if receipt["returncode"] == 0 else 1)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        worker(sys.argv[2])
    elif sys.argv[1:] == ["--rerun"]:
        main(RUN_DIR + "-rerun")
    else:
        main(RUN_DIR)
