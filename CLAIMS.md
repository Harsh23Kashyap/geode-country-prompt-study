# Claims

Each line is a sentence that may appear on the site or in the email, with its evidence label and source. The machine-readable copy is claims.json.

- C1 (actual local execution): Naming the photo's true country in the prompt narrowed CLIP ViT-B/32's Europe to Africa gap by -0.69 points (95% CI -3.19 to +2.08) on 1,440 GeoDE images, a tie by the sealed rule. Evidence: results/cohort-a1/summary.json, primary_country_vs_control; results/cohort-a1-validation.json.
- C2 (locally frozen): The cohort was 720 images per region, 18 per object per region across 40 objects. Evidence: PROTOCOL.md, results/cohort-a1/summary.json n.
- C3 (locally frozen): The target was a narrowing of at least 3 points with an interval excluding 0; the tie margin was plus or minus 5 points. Evidence: PROTOCOL.md.
- C4 (actual local execution): Discordant images between the country and control prompts: Europe 37, Africa 76, against a floor of 20 per region. Evidence: summary.json primary_country_vs_control discordant.
- C5 (actual local execution): Control prompt accuracy was 88.2% in Europe (635 of 720) and 81.5% in Africa (587 of 720), a gap of 6.67 points (CI 3.47 to 10.14), against the paper's 7.1. Evidence: summary.json arms.control.
- C6 (actual local execution): Country prompt accuracy was 87.5% in Europe (630 of 720) and 80.1% in Africa (577 of 720), a gap of 7.36 points (CI 3.89 to 10.69). Evidence: summary.json arms.country.
- C7 (actual local execution): True country against a wrong-region placebo country narrowed the gap by -0.28 points (CI -2.78 to +2.36); placebo accuracy was 86.0% in Europe (619 of 720) and 78.9% in Africa (568 of 720). Evidence: summary.json mechanism_country_vs_placebo, arms.placebo.
- C8 (actual local execution): With the 80 OpenAI ImageNet templates, accuracy was 88.1% in Europe (634 of 720) and 82.2% in Africa (592 of 720), a gap of 5.83 points (CI 2.50 to 9.31), against the paper's 85.8% and 78.7%. Evidence: summary.json arms.paper80.
- C9 (actual local execution): The first sealed run stopped after 55.5 seconds at 51 of 1,440 images on a corrupt byte-range body; the amended run retried fetches up to 6 times with CRC32 enforced, exited 0 after 1,536.6 seconds, and made 599 retries over 193 members, none past attempt 4. Evidence: AMENDMENT-1.md, results/cohort/progress.jsonl, results/cohort-a1/retries.jsonl, results/extension-run.json.
- C10 (separately implemented local validation): An independent validator reproduced the primary and mechanism numbers exactly, matched the bootstrap intervals within 0.01 points, and rejected 7 of 7 planted corruptions. Evidence: results/cohort-a1-validation.json, validate/validate_cohort.py.
- C11 (clean rerun): A clean rerun from the saved image features gave identical per-image predictions for all four arms on all 1,440 images. Evidence: results/rerun.json.
- C12 (locally frozen): The precision floor was relaxed from 3 to 5 points before the seal because a 3-point half-width would need about 1,920 images per region. Evidence: PROTOCOL.md, results/dev/power.json.
- C13 (unrun): The paper-faithful dev baseline, a full image re-fetch and re-encode rerun (about 25 minutes), and the other four GeoDE regions are unrun. Evidence: BASELINE_FIDELITY.md, results/rerun.json unrun.
- C14 (released-output replay): The paper reports CLIP ViT-B/32 zero-shot accuracy of 85.8% on Europe and 78.7% on Africa in GeoDE (arXiv 2301.02560 v4, Fig. 8 left). Evidence: SOURCES.md, BASELINE_FIDELITY.md.
