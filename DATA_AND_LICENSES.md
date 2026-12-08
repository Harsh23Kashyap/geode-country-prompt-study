# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| GeoDE images | https://visualai.princeton.edu/geode/ (official zip) | 67,487,583,011 byte zip, read 2026-12-02 | CC BY 4.0 | No images. 1,440 image sha256 values, file paths, labels and countries in results/ |
| GeoDE index.csv | inside the official zip | 61,925 rows | CC BY 4.0 | data/geode (extracted metadata) |
| CLIP ViT-B/32 weights | https://huggingface.co/timm/vit_base_patch32_clip_224.openai, revision a6f597a30f7b82c51704746581f9a4e41421e878 | open_clip_model.safetensors, sha256 in environment/weights.sha256 | MIT (OpenAI CLIP release) | No. Kept in the shared cache, downloaded by the Codex steps |
| GeoDE paper | https://arxiv.org/abs/2301.02560 v4 | v4 | arXiv distribution license | No. Numbers quoted with figure and table references |
| GeoDE code | https://github.com/princetonvisualai/geode_dataset, commit 341b7a60ee185d9fc8a47c27e3d67e276b9e45c8 | | none stated | No. Read only; the evaluation is a reimplementation |
| Our code, results and site | this package | | MIT (LICENSE) | Yes |

Attribution for GeoDE: Ramaswamy, Lin, Zhao, Adcock, van der Maaten, Ghadiyaram and Russakovsky, arXiv 2301.02560.
