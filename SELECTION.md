# Paper selection

Checked 2026-12-02. Quick depth: two candidates, take the first that passes the feasibility gate. Gate: CPU-only Apple laptop, free tools, pip code, public data, primary experiment plus its clean rerun under about 30 minutes, model weights under 1 GB, no GPU training or diffusion generation.


## Candidate 1: Helping Visually Impaired People Take Better Quality Pictures

- Venue and year: IEEE Transactions on Image Processing, vol. 32, 2023 (DOI 10.1109/TIP.2023.3282067); arXiv 2305.08066 v1
- Authors: Maniratnam Mandal, Deepti Ghadiyaram, Danna Gurari, Alan C. Bovik. Ghadiyaram is author 2 of 4. Authorship verified on the arXiv record and the LIVE dataset page.
- Open access: https://arxiv.org/abs/2305.08066 (paper license CC BY-NC-ND 4.0)
- Code: no code URL in the paper or on the dataset page.
- Data: LIVE-Meta VI-UGC Database, 39,660 images with about 34 ratings each. https://live.ece.utexas.edu/research/LIVE-VI-UGC/index.html says the data is "free of charge" but the password and link "will be sent to you once you complete the form".
- Feasibility gate:
  - authorship: pass
  - access: pass (paper)
  - artifact: fail (no released code or model)
  - data: fail for this stage. Getting the data means submitting a form and receiving an email, and this package sends nothing.
  - compute fit: would pass (classical no-reference IQA scores against MOS run on a CPU)
  - scale: would pass
- Gate result: FAIL (data behind a form)
- Substance scores were not computed, because the gate failed.

## Candidate 2: GeoDE: a Geographically Diverse Evaluation Dataset for Object Recognition

- Venue and year: NeurIPS 2023 Datasets and Benchmarks track; arXiv 2301.02560 v4 (11 Sep 2025), 36 pages
- Authors: Vikram V. Ramaswamy, Sing Yu Lin, Dora Zhao, Aaron B. Adcock, Laurens van der Maaten, Deepti Ghadiyaram, Olga Russakovsky. Ghadiyaram is author 6 of 7. The arXiv v4 PDF gives her affiliation as Runway. The archived project page (2025-08-24) lists the same seven authors. She is a co-author, not the lead.
- Open access: https://arxiv.org/abs/2301.02560
- Code: https://github.com/princetonvisualai/geode_dataset at commit 341b7a60ee185d9fc8a47c27e3d67e276b9e45c8. The repo has no LICENSE file, so it stays in private/ use only. It also has no CLIP evaluation script: its feature code uses a PASS SwAV ResNet50 and CUDA. The CLIP zero-shot evaluation therefore has to be reimplemented with open_clip (pip).
- Data: GeoDE, 61,940 images, 40 objects, 6 regions, released under CC BY 4.0. This is stated in the paper's datasheet (page 11) and on https://visualai.princeton.edu/geode/. The official download is one Dropbox zip of 67,487,583,011 bytes. The server accepts byte ranges, so single files can be pulled out of the zip through its central directory. There is also a parquet mirror at https://huggingface.co/datasets/MLap/GeoDE (revision acbae31823b22f84c3bbb11585d37d50aabaac44, card license cc-by-4.0, 61,925 rows), which is third party; I prefer the official zip.
- Model: OpenAI CLIP ViT-B/32, as used in the paper. Weights: open_clip_model.safetensors, 605,143,284 bytes, at https://huggingface.co/timm/vit_base_patch32_clip_224.openai (revision a6f597a30f7b82c51704746581f9a4e41421e878). That is under the 1 GB limit.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: partial. The code has no license and no CLIP path, so the mechanism is reimplemented from the paper's description (Sec. 6).
  - data: pass (CC BY 4.0; range-readable official zip)
  - compute fit: pass (estimate). CLIP ViT-B/32 image encoding on a CPU is roughly tens of images per second, so a stratified sample of 2,400 images (10 per object per region) takes a few minutes per run. Two runs plus downloading about 0.5 to 1 GB of sampled images fit the 30-minute limit. This is an estimate, not a measurement.
  - scale: pass with a caveat. The main result is a 7.1-point gap between CLIP accuracy on Europe (85.8%) and Africa (78.7%), Fig. 8 left. With 400 images per region, the standard error of one region's accuracy is about 2 points, so the sign of a 7-point gap should still show. Per-object per-region claims (Table 4, Fig. 8 right) would be noisy at 10 images per cell.
- Gate result: PASS
- Substance scores:
  - scientific value: 21 of 30. A geographic accuracy gap in a widely used model is a clear, checkable fact.
  - centrality: 14 of 25. She is a middle author, and the paper is from her Meta period, not her lead work.
  - headroom: 14 of 20. The sampled reproduction can be extended to other models or prompt sets on the same sample.
  - scale invariance: 11 of 15. The region-level gap survives subsampling; the per-object results do not.
  - application and fit: 8 of 10. Robustness and fairness of vision systems matches her stated research focus.
  - total: 68 of 100

## Chosen paper

Chosen paper: GeoDE: a Geographically Diverse Evaluation Dataset for Object Recognition (arXiv 2301.02560 v4).

Candidate 1 failed on data access, so GeoDE was chosen as the first candidate to pass the gate. The reproduced result is CLIP ViT-B/32 zero-shot accuracy by region (Fig. 8 left): West Asia 84.0, Africa 78.7, East Asia 79.9, SE Asia 81.9, Americas 84.4, Europe 85.8, all in percent. The run uses a stratified sample of the official CC BY data on a CPU.

## Risks carried forward

- The paper does not give the exact prompt set beyond "the zero-shot recognition setup of [26]", so the baseline may use the 80-template CLIP ImageNet ensemble or a single template. That choice has to be fixed in BASELINE_FIDELITY.md before the run.
- Whether the zip holds a metadata file with region labels, and what it is named, is unverified until the central directory is read.
