# Gap

## Demonstrated

The GeoDE paper (arXiv 2301.02560 v4, Sec. 6 and Fig. 8, page 7) evaluates CLIP ViT-B/32 zero-shot on all GeoDE images (40 objects, 6 regions, crowd-sourced photos). Accuracy is highest on Europe (85.8%) and lowest on Africa (78.7%), a 7.1-point gap; an ImageNet-trained linear probe shows a 7.2-point gap between the same two regions. The prompts are generic class prompts from the CLIP zero-shot setup. The result is one model, one run, with no interval on the region accuracies. Assumption: the class name alone is a fair text description in every region.

## Reproducible here

- CLIP ViT-B/32 zero-shot accuracy for Europe and Africa on a stratified sample of the official CC BY data, CPU only, reimplemented with open_clip (the authors' code has no CLIP path and no license).
- Not reproducible here within the budget: the ImageNet linear probe (needs feature extraction and training on 38,353 images) and the per-object 95% CI test over 500 random partitions of all 61,940 images.

## Weakness

The paper measures the gap but does not test where it comes from. The text side is fixed to region-free prompts, so a gap caused by the class prototype sitting near Western appearances cannot be told apart from a gap caused by image quality or by object variety on the image side. Fig. 6 shows errors such as houses read as religious buildings on Asian images, which points at the class description, but no prompt change is tried.

## Prior work

- The GeoDE paper itself trains on GeoDE and tests on DollarStreet (Sec. 7.1), which acts on the training data, not the prompt.
- DollarStreet (De Vries et al., 2019, "Does object recognition work for everyone?"), cited by the GeoDE paper, reports the same kind of geographic gap for commercial taggers. I met it only as a citation and did not read it.
- No literature search was done at quick depth, so prompt-side geographic conditioning may already be published.

## Outcomes

- Useful: adding the true country to the prompt narrows the Europe minus Africa gap, the interval on the narrowing excludes zero, and a wrong-region country does not narrow it as much.
- Tie: the 95% interval on the narrowing lies inside plus or minus 5 points. A tighter margin needs about 1,900 images per region, past this budget.
- Failure: the gap widens, or the true country and a wrong-region country narrow it by the same amount (a prompt-length effect, not geography).
- Inconclusive: the interval is wider than the tie margin and contains zero.
