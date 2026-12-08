# Feasibility

Checked 2026-12-02 on an Apple silicon laptop (arm64), CPU only.

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 managed by uv.
- Pinned in `environment/pyproject.toml`, locked in `environment/uv.lock` (sha256 8c2ebe0acef28ca605e7fa8af5c6605d4d39f0129af00bc143bd70caee349fd6): torch 2.5.1, open_clip_torch 2.29.0, pillow 11.0.0, numpy 2.1.3, safetensors 0.4.5, pytest 8.3.4.
- Install commands used: `cd environment && uv lock && uv sync`. Import check printed `2.5.1 2.29.0`.

## Inputs

| Input | Where | Pin | sha256 or check | State |
|---|---|---|---|---|
| GeoDE official zip | Dropbox link in SOURCES.md | 67,487,583,011 bytes | per-member CRC32 from the zip central directory | central directory read (61,983 entries, 61,925 images); 80 dev images fetched to cache/datasets/geode-official-zip (74 MB) |
| GeoDE index.csv | inside the zip | member `geode/index.csv` | CRC32 checked on extraction | fetched to data/geode/ (61,925 rows) |
| CLIP ViT-B/32 OpenAI weights | timm/vit_base_patch32_clip_224.openai | revision a6f597a30f7b82c51704746581f9a4e41421e878 | e6d1bd7789aa45192b3bf90570a789b478bae1b74ebcce7eddd908e83a2b7c31 (from the LFS pointer) | download queued behind the shared heavy-job lock; not on disk at the end of this stage |

## Preflight

- Byte-range reads of the zip work: the zip64 end record, the 8,614,850-byte central directory and single members all came back, and every fetched member passed its CRC32.
- Fetch speed measured: 80 images (mean member size 1.09 MB) took about 16 minutes with 1 to 5 concurrent readers. The cohort runner uses 8.
- Unit tests: 10 of 10 passed (`uv run --frozen pytest -q ../tests`).
- The baseline has not run because the weights were not on disk; see BASELINE_FIDELITY.md.

## Disk

Package working data is about 9 MB (zip index and index.csv). The cohort run keeps image features (1,440 by 512 float32, about 3 MB) and per-image results, not the images. Shared cache use: 605 MB weights plus 74 MB dev images.
