# Naming the country in a CLIP prompt on GeoDE

[Open the study and case explorer](https://harsh23kashyap.github.io/geode-country-prompt-study/)


An independent study built on the GeoDE paper (arXiv 2301.02560 v4). It asks whether adding a photo's true country to the text prompt narrows CLIP ViT-B/32's zero-shot accuracy gap between Europe and Africa, and checks any narrowing against a wrong-region country placebo.

## Finding

It did not narrow the gap. On 1,440 GeoDE images (720 from Europe, 720 from Africa, 18 per object per region across 40 objects), the narrowing was -0.69 points (95% CI -3.19 to +2.08). The sealed target was at least 3 points with an interval excluding 0; it was missed, and the interval lies inside the plus or minus 5 point tie margin.

Control (generic prompt "a photo of a {object}."): 88.2% in Europe (635 of 720), 81.5% in Africa (587 of 720), a gap of 6.67 points (CI 3.47 to 10.14). The paper reports 7.1 points for this model (Fig. 8 left).

Main limit: the sample rules out only effects larger than about 5 points (the precision floor was relaxed from 3 to 5 points before the seal), and only one country template was tried. Full numbers are in FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced: the paper's Europe above Africa ordering for CLIP ViT-B/32, using the 80 OpenAI ImageNet templates on our cohort (the paper does not name its template set) (88.1% and 82.2%, against the paper's 85.8% and 78.7% on the full regions). The paper-faithful dev baseline in BASELINE_FIDELITY.md is unrun.
- Extended and measured: four prompt arms (control, 80 templates, true country, wrong-region placebo) on a cohort sealed in PROTOCOL.md before any image was scored. One amendment (AMENDMENT-1.md) added fetch retries after the first sealed run failed on a corrupt download.
- Application: `website/` is a static photo sheet. Pick an object, compare each photo's prediction under the four prompts, pin up to 2 photos and export the comparison. The site shows saved predictions and GeoDE file paths, not the photos.

## Install and run

From this folder, with uv 0.11 or newer and Python 3.12:

```
cd environment && uv sync --frozen && uv run --frozen pytest -q ../tests
```

Model weights and data access are described in `environment/README.md`. The cohort run reads the official GeoDE zip by byte range; our run took 1,536.6 seconds of worker time. Its default output, `results/cohort-a1`, already holds the first result, so a repeat must pass a new directory:

```
environment/.venv/bin/python -c "import sys; sys.path.insert(0, 'scripts/amend1'); import run_cohort_a1; run_cohort_a1.main('results/cohort-a1-rerun')"
```

Validator (writes `results/cohort-a1-validation.json` and refuses to overwrite it): `python3 validate/validate_cohort.py`.

Rerun from saved features into a new directory: `environment/.venv/bin/python -B scripts/rerun_from_features.py results/rerun-features-2`.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`SITE_BASE` sets the path the site is served under (default `./`).

## Evidence labels

Every claim in CLAIMS.md carries one label: `actual local execution` (the cohort run), `locally frozen` (the sealed protocol), `separately implemented local validation` (the validator), `clean rerun` (feature-level rerun), `released-output replay` (numbers quoted from the paper), `unrun` (not done). The site is `locally QA checked` (41 of 41 checks) and `awaiting deployment`.

## Limits

CLIP ViT-B/32 with the OpenAI weights only; Europe and Africa only; the 40 GeoDE objects; one country template form. The country arm uses label metadata that a deployed system would need from GPS or the user. Image hashes were not checked against image bytes, and a full re-fetch and re-encode rerun is unrun.

## Licenses and credits

Our code is MIT (LICENSE). GeoDE is CC BY 4.0 (Ramaswamy, Lin, Zhao, Adcock, van der Maaten, Ghadiyaram and Russakovsky; https://visualai.princeton.edu/geode/). The CLIP weights are the OpenAI release (MIT) through open_clip_torch. The GeoDE code repository has no license, so nothing from it is copied here; the evaluation is a reimplementation. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with AI assistance and checked by hand. Not affiliated with or endorsed by the GeoDE authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
