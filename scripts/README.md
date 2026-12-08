# scripts

- `zip_index.py`, `zip_fetch.py`: read the official GeoDE zip's central directory and fetch members by byte range, checking CRC32.
- `power.py`: the power check behind the 18 per cell cohort.
- `run_cohort.py`: the sealed cohort runner. `amend1/run_cohort_a1.py` wraps it with fetch retries (AMENDMENT-1.md); `amend1/diagnose_fetch.py` is the diagnostic that found the truncated bodies.
- `rerun_from_features.py`: re-predicts every arm from saved image features into a new directory.
- `run_baseline_dev.py`: the paper-faithful dev baseline (unrun).

Run the heavy ones only through the shared heavy-job wrapper.
