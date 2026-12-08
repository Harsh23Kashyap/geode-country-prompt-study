# Substance

## What an expert learns

On 1,440 GeoDE images, adding the true country to a CLIP ViT-B/32 prompt left the Europe to Africa gap unchanged (narrowing -0.69 points, 95% CI -3.19 to +2.08), so the gap the paper reports is not closed by naming the country at test time.

## Strongest objection

The interval rules out only effects larger than about 5 points, because the floor was relaxed from 3 points to fit the budget, and only one template form was tried ("a photo of a {object} in {country}."). A smaller gain, or a gain from richer country prompts or from the 80-template ensemble with a country added, is not excluded.

## Auditor verdict

Accept. The question is narrow but answered on 1,440 images with a sealed rule, a control that keeps the paper's ordering (gap 6.67 points against 7.1), a placebo arm, an independent validator and a feature-level rerun. The null is stated as a tie within plus or minus 5 points, not as proof of no effect, which matches the strongest objection above.
