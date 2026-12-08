# Protocol: does naming the country in the prompt narrow CLIP's Europe to Africa gap on GeoDE?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal` (results/freeze.json). No model prediction on any GeoDE image existed at sealing. The paper-faithful dev baseline (BASELINE_FIDELITY.md) had not run either, because the weights download was still queued; see Unrun.

## Question

On GeoDE photos, CLIP ViT-B/32 zero-shot is 7.1 points more accurate on Europe than on Africa (arXiv 2301.02560 v4, Fig. 8 left). Does adding the photo's country to the text prompt narrow that gap, and is any narrowing due to the geographic content of the prompt rather than its form?

## Hypothesis

Generic class prototypes sit closer to European appearances of each object. Prompting with the true country moves each prototype toward local appearance, which raises African accuracy more than European accuracy. Prediction: the gap narrows under the country arm compared with the control, and narrows more than under a wrong-region country (placebo).

## Data

GeoDE, official CC BY 4.0 zip (67,487,583,011 bytes), read by byte range with per-member CRC32 checks; labels and countries from `geode/index.csv` (61,925 rows). Images are streamed, encoded and dropped; their sha256 values are kept.

## Evaluation cohort

Rule fixed now: regions Europe and Africa; for each of the 40 objects, 18 images per region drawn with `random.Random(2023)` from the sorted file list of that cell, after removing the 80-image dev slice (seed 160). Every Europe and Africa cell has at least 191 images, so the cohort is exactly 1,440 images (720 per region). The size is the smallest per-cell count that clears both precision floors in `results/dev/power.json` (see Analysis plan). The dev slice was used before the seal only to test fetching; no image in it was scored.

## Methods

Model: open_clip 2.29.0 `ViT-B-32-quickgelu` with the OpenAI weights (safetensors, sha256 in environment/weights.sha256), CPU, float32, default preprocessing. Each class prototype is the renormalised mean of its normalised prompt embeddings; prediction is the argmax cosine similarity over the 40 classes. Arms, all on the same image features:

- control: "a photo of a {object}."
- country: "a photo of a {object} in {country}." with the image's own country folder name (underscores to spaces).
- placebo: the same template with a fixed country from the other region (sorted-position map in `placebo_map`).
- paper80: the 80 OpenAI ImageNet templates, the paper-faithful setting.

Mechanism check: the country arm against the placebo arm. Geography predicts a larger narrowing for the true country; prompt length alone predicts equal narrowing.

## Control

The control is the single generic template, which uses the same template form as the country arm without the country. It is the strongest equally informed comparison: it sees the same image, classes and template structure, only without the country. paper80 is reported as the paper-faithful reference but is not the primary comparator, because it differs in template count as well.

## Primary endpoint

Gap narrowing = (Europe minus Africa accuracy under control) minus (Europe minus Africa accuracy under country), equal to the African paired gain minus the European paired gain. Numerical target: narrowing of at least 3 points with a 95% interval that excludes 0.

## Analysis plan

- Independent unit: the image. Arms are paired on the same image.
- Clustering: images are resampled within (region, object) cells; country clustering is covered by a planning design effect of 1.5, not modelled.
- Minimum detectable effect and sample size: with 720 images per region, a discordance rate of 0.15 per region and design effect 1.5, the standard error of the narrowing is 2.5 points, the 95% half-width is 4.9 points and the 80%-power MDE is 7.0 points (`scripts/power.py`). The same cohort has 82% power to show the paper's 7.1-point Europe above Africa ordering under the control. A 3-point half-width would need 48 images per cell, about 1,920 per region, past this budget; the floor was relaxed to 5 points before the seal for that reason.
- Discordant-pair floor: at least 20 discordant images per region between country and control; below that the result is inconclusive.
- Equivalence margin for a tie: the 95% interval on the narrowing lies inside plus or minus 5 points.
- Method: stratified paired bootstrap, 2,000 replicates, seed 2023, percentile interval (`paired_change_bootstrap`).
- Seeds: cohort 2023, bootstrap 2023, dev slice 160.
- Inconclusive: the interval contains 0 and is wider than the tie margin, or the discordant floor is not met.
- Mechanism verdict: geography supported if the country-versus-placebo narrowing interval excludes 0 in the predicted direction; prompt-form explanation if it lies inside plus or minus 5 points.

## Secondary measures

Per-region accuracy and Europe minus Africa gap with 95% interval for each arm; paper80 accuracy against the paper's 85.8% and 78.7%; discordant counts per region; image encoding time.

## Costs

Not measured yet. Estimate from the dev fetch: 1,440 images of about 1.09 MB each (about 1.57 GB streamed, not stored), 8 readers, of order 30 to 60 minutes of transfer; image encoding of 1,440 images on CPU and 880 text prototypes, of order minutes. These are estimates, not timings.

## Rerun tolerance

A clean rerun on the same cohort must give identical per-image predictions for every arm (same weights, same code, CPU float32). If predictions differ on any image, accuracies must agree within 0.5 points per region and arm, and the difference is reported.

## Failure handling

- A CRC mismatch or failed fetch stops the worker; the run directory, receipt and progress log are kept, and a retry goes in a new run directory with an AMENDMENT-1.md.
- Weights sha256 mismatch or a broken seal: the runner refuses to start.
- Any change to the cohort rule, arms or endpoint after the seal is an amendment and is reported as such.

## Validation scope

Validates the prompt effect only for CLIP ViT-B/32 OpenAI weights, Europe and Africa, the 40 GeoDE objects, and these two templates. It says nothing about other regions, other models, training-side fixes, or deployment where the country is unknown. The true-country arm uses label metadata that a deployed system would need from GPS or user input.

## Unrun

- Paper-faithful dev baseline: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline_dev.py` (needs the weights on disk).
- Sealed cohort run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_cohort.py`.
- Clean rerun of the cohort, and the other four regions.
