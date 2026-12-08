"""Pull single members out of the official GeoDE zip by byte range, checking each CRC32."""
import json
import os
import struct
import sys
import urllib.request
import zlib

from zip_index import URL


def fetch(a, b):
    req = urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}"})
    with urllib.request.urlopen(req, timeout=120) as f:
        return f.read()


def read_member(entry):
    head = fetch(entry["offset"], entry["offset"] + 29)
    nlen, xlen = struct.unpack("<HH", head[26:30])
    start = entry["offset"] + 30 + nlen + xlen
    raw = fetch(start, start + entry["csize"] - 1)
    data = zlib.decompress(raw, -15) if entry["method"] == 8 else raw
    if zlib.crc32(data) & 0xFFFFFFFF != entry["crc"]:
        raise ValueError(f"CRC mismatch for {entry['name']}")
    return data


def main(index_path, names_path, out_dir):
    entries = {e["name"]: e for e in json.load(open(index_path))["entries"]}
    for name in [n.strip() for n in open(names_path) if n.strip()]:
        dest = os.path.join(out_dir, name)
        if os.path.exists(dest):
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        data = read_member(entries[name])
        with open(dest + ".part", "wb") as f:
            f.write(data)
        os.replace(dest + ".part", dest)


if __name__ == "__main__":
    main(*sys.argv[1:4])
