# Environment

Fresh machine setup (macOS or Linux, CPU only, no credentials needed):

1. Install uv 0.11 or newer.
2. `cd environment && uv sync --frozen` installs the exact versions in `uv.lock` with Python 3.12.
3. Weights: download `open_clip_model.safetensors` from https://huggingface.co/timm/vit_base_patch32_clip_224.openai at revision a6f597a30f7b82c51704746581f9a4e41421e878 into `cache/models/timm-vit_base_patch32_clip_224.openai@a6f597a30f7b82c51704746581f9a4e41421e878/` and check it against `weights.sha256`.
4. Data index: `python3 scripts/zip_index.py data/zip_index.json`, then `python3 scripts/zip_fetch.py data/zip_index.json data/meta_names.txt data` to pull index.csv. Both read the official GeoDE zip by byte range.
5. Tests: `cd environment && uv run --frozen pytest -q ../tests`.

The sealed runner is `scripts/run_cohort.py`; run it only through the shared heavy-job wrapper, as PROTOCOL.md says.
