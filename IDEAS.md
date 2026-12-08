# Ideas

## Candidates

1. Country-conditioned prompts. Replace "a photo of a {object}." with "a photo of a {object} in {country}." using the image's country folder. Mechanism: the text prototype moves toward the appearance of the object in that country. Cost: text encoding only, image features are shared.
2. Wrong-region country as a placebo for idea 1. The same prompt with a country from the other region. It separates geographic information from the effect of a longer prompt.
3. Per-class prompt descriptions (for example a short description of what a stove or a house looks like) without any region word, to test whether the gap comes from vague class names in general.
4. A larger CLIP image encoder (ViT-B/16, about 600 MB in safetensors) on the same images, to see whether the gap shrinks with model size. It needs a second weights download and doubles image encoding time.
5. Image-side check: compare accuracy by camera resolution bucket from index.csv, to see whether image quality explains part of the gap.

## Novelty check

Not searched (quick depth). The closest paper I met in the reading is the GeoDE paper itself (arXiv 2301.02560 v4), which uses only generic prompts and moves to training-data changes in Sec. 7. Related geographic-gap work cited there is DollarStreet (De Vries et al., 2019), which I did not read. Prompt-side geographic conditioning may already exist in later work.

## Chosen hypothesis

Ideas 1 and 2 together. Hypothesis: CLIP's generic class prototypes are closer to European than to African appearances of the same object, so naming the photo's true country in the prompt raises African accuracy more than European accuracy and narrows the Europe minus Africa gap. Mechanism check: if the narrowing comes from geographic information, the true country narrows the gap more than a wrong-region country; if it comes from a longer prompt, the two are equal. The outcomes in GAP.md (narrowing, tie, widening, placebo equal) can be told apart with paired per-image comparisons on one fixed set of image features.
