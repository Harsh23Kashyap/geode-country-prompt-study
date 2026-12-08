"""Find cohort members whose byte-range fetch fails to inflate or CRC-check, and show what the server returned."""
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
PKG = os.path.dirname(SCRIPTS)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, SCRIPTS)
import geode_clip as gc  # noqa: E402
import run_cohort  # noqa: E402
import zip_fetch  # noqa: E402

rows = gc.read_index(os.path.join(PKG, "data", "geode", "index.csv"))
entries = {e["name"]: e for e in json.load(open(os.path.join(PKG, "data", "zip_index.json")))["entries"]}
items = run_cohort.cohort(rows)
lo, hi = int(sys.argv[1]), min(int(sys.argv[2]), len(items))
for k in range(lo, hi):
    e = entries["geode/images/" + items[k][2]]
    head = zip_fetch.fetch(e["offset"], e["offset"] + 29)
    nlen, xlen = struct.unpack("<HH", head[26:30])
    start = e["offset"] + 30 + nlen + xlen
    raw = zip_fetch.fetch(start, start + e["csize"] - 1)
    try:
        data = zlib.decompress(raw, -15) if e["method"] == 8 else raw
        result = "ok" if zlib.crc32(data) & 0xFFFFFFFF == e["crc"] else "crc mismatch"
    except zlib.error as err:
        result = f"zlib: {err}"
    if result != "ok":
        print(json.dumps({"k": k, "name": e["name"], "offset": e["offset"], "csize": e["csize"], "got": len(raw),
                          "method": e["method"], "sig": head[:4].hex(), "flags": struct.unpack("<H", head[6:8])[0],
                          "local_csize": struct.unpack("<I", head[18:22])[0], "nlen": nlen, "xlen": xlen,
                          "result": result}), flush=True)
print("scanned", lo, hi, flush=True)
