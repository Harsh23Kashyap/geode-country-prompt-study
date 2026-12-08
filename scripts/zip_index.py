"""Read the central directory of the official GeoDE zip by HTTP byte ranges and write a file index.

The zip is 67,487,583,011 bytes, so only its tail and central directory are fetched.
"""
import json
import struct
import sys
import urllib.request

URL = ("https://www.dropbox.com/scl/fi/iclaw9zaenjm7m1sh1x29/geode.zip"
       "?rlkey=9xf4safo5j4ygedtakfgp6gyp&dl=1")
SIZE = 67487583011


def fetch(a, b):
    req = urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}"})
    with urllib.request.urlopen(req, timeout=120) as f:
        return f.read()


def parse_cd(buf):
    out, i = [], 0
    while i + 46 <= len(buf) and buf[i:i + 4] == b"PK\x01\x02":
        (method, _t, _d, crc, csize, usize, nlen, xlen, clen) = struct.unpack("<HHHIIIHHH", buf[i + 10:i + 34])
        off = struct.unpack("<I", buf[i + 42:i + 46])[0]
        name = buf[i + 46:i + 46 + nlen].decode("utf-8", "replace")
        extra = buf[i + 46 + nlen:i + 46 + nlen + xlen]
        j = 0
        while j + 4 <= len(extra):
            hid, hlen = struct.unpack("<HH", extra[j:j + 4])
            if hid == 1:
                vals, k = extra[j + 4:j + 4 + hlen], 0
                if usize == 0xFFFFFFFF:
                    usize = struct.unpack("<Q", vals[k:k + 8])[0]; k += 8
                if csize == 0xFFFFFFFF:
                    csize = struct.unpack("<Q", vals[k:k + 8])[0]; k += 8
                if off == 0xFFFFFFFF:
                    off = struct.unpack("<Q", vals[k:k + 8])[0]; k += 8
            j += 4 + hlen
        out.append({"name": name, "method": method, "crc": crc, "csize": csize, "usize": usize, "offset": off})
        i += 46 + nlen + xlen + clen
    return out


def main(out_path):
    tail = fetch(SIZE - 65536, SIZE - 1)
    k = tail.rfind(b"PK\x06\x06")
    cd_size, cd_off = struct.unpack("<QQ", tail[k + 40:k + 56])
    entries = parse_cd(fetch(cd_off, cd_off + cd_size - 1))
    with open(out_path, "x") as f:
        json.dump({"url": URL, "size": SIZE, "cd_offset": cd_off, "cd_size": cd_size, "entries": entries}, f)
    print(len(entries), "entries")


if __name__ == "__main__":
    main(sys.argv[1])
