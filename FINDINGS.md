# Findings: naming the country in the prompt did not narrow CLIP's Europe to Africa gap on GeoDE

## Primary result

Adding the photo's true country to the prompt did not narrow the gap. The narrowing was -0.69 points (95% CI -3.19 to +2.08) on 1,440 GeoDE images, 720 from Europe and 720 from Africa, 18 per object per region across 40 objects. The protocol set a target of at least 3 points with an interval excluding 0. That target was missed. The whole interval lies inside the tie margin of plus or minus 5 points, and both regions clear the floor of 20 discordant images (Europe 37, Africa 76). By the sealed rule this counts as a tie, not an inconclusive result.

Under the country prompt, accuracy was 87.5% in Europe (630 of 720) and 80.1% in Africa (577 of 720). The gap was 7.36 points (CI 3.89 to 10.69).

## Control beside it

With the generic prompt "a photo of a {object}.", accuracy was 88.2% in Europe (635 of 720) and 81.5% in Africa (587 of 720). The gap was 6.67 points (CI 3.47 to 10.14). The paper reports 7.1 points for this model (arXiv 2301.02560 v4, Fig. 8 left).

Mechanism check: the true country against a wrong-region country (placebo) gave a narrowing of -0.28 points (CI -2.78 to +2.36). That is also inside plus or minus 5 points. Under the placebo prompt, accuracy was 86.0% in Europe (619 of 720) and 78.9% in Africa (568 of 720). Since nothing narrowed, the mechanism question is moot.

Paper-faithful reference (the 80 OpenAI ImageNet templates): 88.1% in Europe (634 of 720) and 82.2% in Africa (592 of 720), a gap of 5.83 points (CI 2.50 to 9.31). The paper reports 85.8% and 78.7%. Europe ranks above Africa here as it does in the paper. Our absolute accuracies are higher, and our cohort is a stratified sample of two regions, so the paper's figures are not directly comparable to ours.

## What failed

The first sealed run stopped after 55.5 seconds, with 51 of 1,440 images processed, because a corrupt byte-range body failed to inflate. The run directory is kept as it was. Amendment 1 changed only the fetch layer: it retries up to 6 times and still enforces CRC32. The amended run exited 0 after 1,536.6 seconds of worker time. It made 599 retries across 193 of the 1,440 members, and none needed more than 4 attempts.

## Checks

A validator that shares no code with the producer rebuilt the cohort from the public index. It reproduced the primary and mechanism numbers exactly, and its bootstrap intervals came within 0.01 points of the reported ones. It rejected all 7 planted corruptions. A clean rerun from the saved image features gave identical per-image predictions for all four arms on all 1,440 images.

## Limits

These results hold for CLIP ViT-B/32 with the OpenAI weights, for Europe and Africa only, for the 40 GeoDE objects, and for these two templates. The precision floor was relaxed from 3 to 5 points before the seal because a 3-point half-width would have needed about 1,920 images per region. So an effect smaller than about 5 points cannot be ruled out. The country arm also uses label metadata that a deployed system would have to get from GPS or from the user.

## Unrun

- The paper-faithful dev baseline (scripts/run_baseline_dev.py). The fidelity verdict in BASELINE_FIDELITY.md is still open.
- A full clean rerun that re-fetches and re-encodes every image into a new run directory (about 25 minutes). It needs a wrapper that calls run_cohort_a1.main with a new directory. Not yet checked: image sha256 against the image bytes, and features against the images.
- The other four GeoDE regions.
