# Baseline fidelity

Written 2026-12-02, before any baseline image was scored.

## Reported

GeoDE paper (arXiv 2301.02560 v4), Fig. 8 left, page 7: CLIP ViT-B/32 zero-shot accuracy by region on all 61,940 GeoDE images. Europe 85.8%, Africa 78.7%, so Europe beats Africa by 7.1 points. The other four regions are 79.9 to 84.4%. The authors release no CLIP outputs, logs or predictions, so there is nothing to replay; this baseline is a fresh run.

## Ours

- Model: open_clip 2.29.0 `ViT-B-32-quickgelu` loaded from the OpenAI weights in safetensors form (timm/vit_base_patch32_clip_224.openai, revision a6f597a3, 605,143,284 bytes), CPU, float32.
- Prompts: the 80 OpenAI ImageNet templates shipped with open_clip, averaged per class. The paper cites the CLIP zero-shot setup but does not list its templates, so this is our reading of it.
- Class names: folder names with underscores replaced by spaces, except hairbrush or comb, toothpaste or toothpowder, streetlight or lantern.
- Aggregation: accuracy pooled over images. Because the slice draws the same number of images per object, the pooled value equals the class mean, which sidesteps the paper's unstated choice.
- Data: a development slice of 80 images from the official zip (index.csv lists 61,925 images): 1 image per object for Europe and 1 for Africa, drawn with seed 160 (`data/dev_slice.txt`). These 80 images are excluded from the evaluation cohort and logged in `results/exposure-ledger.md`.
- Preprocessing: open_clip's default for this model (resize shorter side to 224, bicubic, centre crop, CLIP normalisation).

## Tolerance

Set before running. With 40 images per region the 95% interval on one region's accuracy is about plus or minus 12 points, so the slice cannot test the 7.1-point gap. The dev slice passes if both of these hold:

1. Pooled accuracy over the 80 images is within 10 points of the paper's mean of those two regions, 82.25%, that is between 72.25% and 92.25%.
2. Each region's accuracy is inside the Wilson 95% interval around the paper's value for that region at n = 40.

The ordering Europe above Africa is recorded but not required on 40 images per region; it is a target of the sealed cohort.

## Verdict

Not run (unrun). The weights download was queued behind the shared heavy-job lock for the whole stage and the file was not on disk, so no image was scored. The 80 dev images are fetched and CRC-checked. Command for the next stage: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline_dev.py`. The fidelity verdict against the tolerance above is open until then; the sealed cohort's paper80 arm gives a second check at 720 images per region.
