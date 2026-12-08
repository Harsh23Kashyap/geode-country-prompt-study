# Amendment 1: retry failed byte-range fetches

Date: 2026-12-02, written after the first sealed run failed and before any image was scored.

## What happened

The sealed run `scripts/run_cohort.py` started at 06:42 IST on 2026-12-02 and stopped after 55.5 seconds with return code 1 (results/cohort/receipt.json.gz). Progress reached 51 of 1,440 images (results/cohort/progress.jsonl). The worker raised `zlib.error: Error -3 while decompressing data: invalid code lengths set` inside `zip_fetch.read_member`, so one member's compressed bytes arrived corrupt. No features, predictions or summary were written; the run directory is kept as it is.

A diagnostic (`scripts/amend1/diagnose_fetch.py`, log in results/amend1-diagnose.log) fetched the cohort members one at a time and stopped on `http.client.IncompleteRead(458752 bytes read, 249402 more expected)`: the server or network closed a range response early. Both failures are transport faults, not data faults.

## Change

`scripts/amend1/run_cohort_a1.py` imports the sealed worker and changes only the fetch layer: a range response shorter than requested is an error, and any fetch, inflate or CRC32 failure re-fetches that member, up to 6 attempts with a 2, 4, 6, 8 and 10 second backoff. Each retry is written to `retries.jsonl` in the run directory. The CRC32 check stays in force, so a retried member is byte-identical to the archived one.

Unchanged: cohort rule and seed, model and weights, the four arms, the primary endpoint, the bootstrap, the floors and every verdict rule in PROTOCOL.md. No sealed file is edited; `prt check-seal` passed before the new run.

## New run

Run directory: results/cohort-a1. Command:

`cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/amend1/run_cohort_a1.py`
