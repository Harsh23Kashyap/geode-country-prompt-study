"""CLIP ViT-B/32 zero-shot evaluation on GeoDE, reimplemented from Sec. 6 of arXiv 2301.02560 v4."""
import csv
import math
import random

CLASS_TEXT = {
    "hairbrush_comb": "hairbrush or comb",
    "toothpaste_toothpowder": "toothpaste or toothpowder",
    "streetlight_lantern": "streetlight or lantern",
}
GENERIC = "a photo of a {}."
COUNTRY = "a photo of a {} in {}."
MODEL_NAME = "ViT-B-32-quickgelu"


def class_text(obj):
    return CLASS_TEXT.get(obj, obj.replace("_", " "))


def country_text(folder_name):
    return folder_name.replace("_", " ")


def read_index(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def country_of(file_path):
    return file_path.split("/")[1]


def draw_cohort(rows, regions, per_cell, seed, exclude=()):
    """Seeded sample of up to per_cell images for every object in every region, never touching `exclude`."""
    rng = random.Random(seed)
    excluded = set(exclude)
    objects = sorted({r["object"] for r in rows})
    out = []
    for region in regions:
        for obj in objects:
            pool = sorted(r["file_path"] for r in rows
                          if r["region"] == region and r["object"] == obj and r["file_path"] not in excluded)
            out += [(region, obj, p) for p in rng.sample(pool, min(per_cell, len(pool)))]
    return out


def load_model(weights_path):
    import open_clip
    import torch
    model, _, preprocess = open_clip.create_model_and_transforms(MODEL_NAME, pretrained=weights_path)
    model.eval()
    torch.set_grad_enabled(False)
    return model, preprocess, open_clip.get_tokenizer(MODEL_NAME)


def text_prototypes(model, tokenizer, texts_per_class):
    """One L2-normalised prototype per class: the mean of its normalised prompt embeddings, renormalised."""
    import torch
    protos = []
    for texts in texts_per_class:
        emb = model.encode_text(tokenizer(texts))
        emb = emb / emb.norm(dim=-1, keepdim=True)
        mean = emb.mean(dim=0)
        protos.append(mean / mean.norm())
    return torch.stack(protos)


def image_features(model, preprocess, pil_images):
    import torch
    batch = torch.stack([preprocess(im.convert("RGB")) for im in pil_images])
    feats = model.encode_image(batch)
    return feats / feats.norm(dim=-1, keepdim=True)


def accuracy(correct):
    n = len(correct)
    return sum(correct) / n if n else float("nan")


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def gap_bootstrap(correct_a, strata_a, correct_b, strata_b, reps, seed):
    """Percentile CI for acc(a) - acc(b), resampling images within object strata in each region."""
    rng = random.Random(seed)

    def groups(correct, strata):
        g = {}
        for c, s in zip(correct, strata):
            g.setdefault(s, []).append(c)
        return list(g.values())

    ga, gb = groups(correct_a, strata_a), groups(correct_b, strata_b)
    stats = []
    for _ in range(reps):
        sa = [rng.choice(g) for g in ga for _ in g]
        sb = [rng.choice(g) for g in gb for _ in g]
        stats.append(accuracy(sa) - accuracy(sb))
    stats.sort()
    return stats[int(0.025 * reps)], stats[int(0.975 * reps) - 1]


def paired_change_bootstrap(arm, ctrl, region_of, strata, reps, seed, hi="Europe", lo="Africa"):
    """CI for the change in the hi-minus-lo gap between two arms evaluated on the same images."""
    rng = random.Random(seed)
    cells = {}
    for i, (r, s) in enumerate(zip(region_of, strata)):
        cells.setdefault((r, s), []).append(i)
    keys = sorted(cells)

    def change(idx):
        out = {}
        for r in (hi, lo):
            ids = [i for i in idx if region_of[i] == r]
            out[r] = (sum(arm[i] for i in ids) - sum(ctrl[i] for i in ids)) / len(ids)
        return out[lo] - out[hi]

    point = change(range(len(arm)))
    stats = []
    for _ in range(reps):
        idx = [rng.choice(cells[k]) for k in keys for _ in cells[k]]
        stats.append(change(idx))
    stats.sort()
    return point, stats[int(0.025 * reps)], stats[int(0.975 * reps) - 1]
