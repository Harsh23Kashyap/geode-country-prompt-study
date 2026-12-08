"""Paper-faithful CLIP baseline on the 80-image development slice. Writes results/dev/baseline.json once."""
import json
import os
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import geode_clip as gc  # noqa: E402

CACHE = "../../cache"
WEIGHTS = (f"{CACHE}/models/timm-vit_base_patch32_clip_224.openai@a6f597a30f7b82c51704746581f9a4e41421e878/"
           "open_clip_model.safetensors")
IMAGES = f"{CACHE}/datasets/geode-official-zip"
OUT = os.path.join(PKG, "results", "dev", "baseline.json")


def main():
    from PIL import Image
    from open_clip.zero_shot_metadata import OPENAI_IMAGENET_TEMPLATES

    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    entries = {e["name"]: e for e in json.load(open(os.path.join(PKG, "data", "zip_index.json")))["entries"]}
    names = [n.strip() for n in open(os.path.join(PKG, "data", "dev_slice.txt")) if n.strip()]
    rows = {"geode/images/" + r["file_path"]: r for r in gc.read_index(os.path.join(PKG, "data", "geode", "index.csv"))}
    for n in names:
        with open(os.path.join(IMAGES, n), "rb") as f:
            if zlib.crc32(f.read()) & 0xFFFFFFFF != entries[n]["crc"]:
                sys.exit(f"CRC mismatch: {n}")
    t0 = time.time()
    model, preprocess, tok = gc.load_model(WEIGHTS)
    objects = sorted({r["object"] for r in rows.values()})
    protos = gc.text_prototypes(model, tok, [[t(gc.class_text(o)) for t in OPENAI_IMAGENET_TEMPLATES] for o in objects])
    t_text = time.time() - t0
    per_image = []
    for i in range(0, len(names), 16):
        chunk = names[i:i + 16]
        feats = gc.image_features(model, preprocess, [Image.open(os.path.join(IMAGES, n)) for n in chunk])
        pred = (feats @ protos.T).argmax(dim=1).tolist()
        for n, p in zip(chunk, pred):
            r = rows[n]
            per_image.append({"file": n, "region": r["region"], "object": r["object"],
                              "pred": objects[p], "correct": int(objects[p] == r["object"])})
    summary = {}
    for region in ("Europe", "Africa"):
        c = [x["correct"] for x in per_image if x["region"] == region]
        summary[region] = {"n": len(c), "k": sum(c), "acc": gc.accuracy(c), "wilson95": gc.wilson(sum(c), len(c))}
    allc = [x["correct"] for x in per_image]
    summary["pooled"] = {"n": len(allc), "k": sum(allc), "acc": gc.accuracy(allc)}
    record = {"model": gc.MODEL_NAME, "weights": WEIGHTS, "templates": len(OPENAI_IMAGENET_TEMPLATES),
              "seconds_text": round(t_text, 2), "seconds_total": round(time.time() - t0, 2),
              "summary": summary, "per_image": per_image}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
