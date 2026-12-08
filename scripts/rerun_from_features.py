"""Clean rerun of every arm from the saved image features of results/cohort-a1.

Run with `python -B` and PYTHONDONTWRITEBYTECODE=1 in the locked environment. It re-encodes all text
prototypes (control, paper80, every country and placebo prompt), re-predicts every image for all four arms
and recomputes the summary into a new directory. Image fetching and image encoding are not repeated here.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, HERE)
import geode_clip as gc  # noqa: E402
import run_cohort as rc  # noqa: E402

SRC = os.path.join(PKG, "results", "cohort-a1")


def main(out_dir):
    import numpy as np
    import torch
    from open_clip.zero_shot_metadata import OPENAI_IMAGENET_TEMPLATES
    os.makedirs(out_dir, exist_ok=False)
    rows = gc.read_index(os.path.join(PKG, "data", "geode", "index.csv"))
    objects = sorted({r["object"] for r in rows})
    items = rc.cohort(rows)
    old = json.load(open(os.path.join(SRC, "per_image.json")))
    meta = [{"file": it[2], "region": it[0], "object": it[1], "country": gc.country_of(it[2]),
             "sha256": o["sha256"]} for it, o in zip(items, old)]
    x = torch.from_numpy(np.load(os.path.join(SRC, "image_features.npy")))
    model, _, tok = gc.load_model(rc.WEIGHTS)
    by_region = {r: sorted({m["country"] for m in meta if m["region"] == r}) for r in rc.REGIONS}
    swap = rc.placebo_map(by_region)
    protos = {"control": gc.text_prototypes(model, tok, rc.arm_prompts(objects)),
              "paper80": gc.text_prototypes(model, tok, [[t(gc.class_text(o)) for t in OPENAI_IMAGENET_TEMPLATES]
                                                         for o in objects])}
    for c in sorted({m["country"] for m in meta}):
        protos["c:" + c] = gc.text_prototypes(model, tok, rc.arm_prompts(objects, c))
    for i, m in enumerate(meta):
        key = {"control": "control", "paper80": "paper80", "country": "c:" + m["country"],
               "placebo": "c:" + swap[m["country"]]}
        m["pred"] = {a: objects[int((x[i:i + 1] @ protos[k].T).argmax())] for a, k in key.items()}
        m["correct"] = {a: int(p == m["object"]) for a, p in m["pred"].items()}
    json.dump(meta, open(os.path.join(out_dir, "per_image.json"), "x"))
    json.dump(rc.summarise(meta, swap), open(os.path.join(out_dir, "summary.json"), "x"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
