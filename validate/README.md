# validate

`validate_cohort.py`: independent validator written from PROTOCOL.md with no producer imports. It rebuilds the cohort, recomputes every number in results/cohort-a1/summary.json, and checks that 7 planted corruptions are rejected. It writes results/cohort-a1-validation.json and refuses to overwrite an existing file.
