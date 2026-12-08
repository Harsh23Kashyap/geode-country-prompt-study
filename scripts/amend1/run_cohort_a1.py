"""AMENDMENT-1 runner: the sealed scripts/run_cohort.py worker, with byte-range fetches retried.

The sealed run (results/cohort) stopped on a corrupt deflate stream; a diagnostic then hit a truncated
HTTP body (IncompleteRead). This runner changes one thing: zip_fetch.fetch and zip_fetch.read_member are
wrapped so a short body, a connection error, an inflate error or a CRC mismatch re-fetches the member, up to
6 attempts with backoff. Cohort, model, arms, endpoint and analysis are the sealed code, imported unchanged.
Every retry is logged to retries.jsonl in the run directory.
"""
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
PKG = os.path.dirname(SCRIPTS)
ROOT = "../.."
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
import run_cohort  # noqa: E402
import zip_fetch  # noqa: E402

RUN_DIR = os.path.join(PKG, "results", "cohort-a1")
ATTEMPTS = 6
_sealed_read_member = zip_fetch.read_member


def _log(run_dir, rec):
    with open(os.path.join(run_dir, "retries.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")


def install_retries(run_dir):
    def fetch(a, b):
        req = urllib.request.Request(zip_fetch.URL, headers={"Range": f"bytes={a}-{b}"})
        with urllib.request.urlopen(req, timeout=120) as f:
            data = f.read()
        if len(data) != b - a + 1:
            raise IOError(f"short body: {len(data)} of {b - a + 1} bytes")
        return data

    def read_member(entry):
        for attempt in range(1, ATTEMPTS + 1):
            try:
                return _sealed_read_member(entry)
            except Exception as err:  # network, inflate or CRC failure: re-fetch the member
                _log(run_dir, {"name": entry["name"], "attempt": attempt, "error": f"{type(err).__name__}: {err}"[:300]})
                if attempt == ATTEMPTS:
                    raise
                time.sleep(2 * attempt)

    zip_fetch.fetch = fetch
    zip_fetch.read_member = read_member


def main(run_dir=RUN_DIR):
    from prt import integrity
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    if integrity.sha256_file(run_cohort.WEIGHTS) != open(run_cohort.WEIGHTS_SHA256_FILE).read().split()[0]:
        sys.exit("weights sha256 does not match environment/weights.sha256")
    os.makedirs(run_dir, exist_ok=False)
    receipt = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--worker", run_dir],
                                         os.path.join(run_dir, "receipt.json.gz"), cwd=PKG, timeout=5400,
                                         env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"})
    print("returncode", receipt["returncode"], "seconds", receipt["seconds"])
    sys.exit(0 if receipt["returncode"] == 0 else 1)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        install_retries(sys.argv[2])
        run_cohort.worker(sys.argv[2])
    else:
        main()
