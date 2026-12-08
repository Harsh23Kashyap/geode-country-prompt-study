# Exposure ledger

Every look at GeoDE images or labels before the seal.

| Date | What was seen | Images | Used for |
|---|---|---|---|
| 2026-12-02 | index.csv: column names, region and object counts, country folder names, per-cell minimum (191 images, Europe and Africa) | 0 images opened | cohort size and placebo map |
| 2026-12-02 | dev slice `data/dev_slice.txt`, seed 160, 1 image per object for Europe and Africa | 80 fetched and CRC-checked; none scored (weights not on disk) | planned baseline fidelity check |

The 80 dev images are excluded from the evaluation cohort by `scripts/run_cohort.py` (test `test_dev_slice_is_disjoint_from_cohort`). No model prediction on any GeoDE image existed when PROTOCOL.md was sealed.
