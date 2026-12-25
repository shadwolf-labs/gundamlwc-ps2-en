#!/usr/bin/env python3
"""The game's .MB archives (GAME, STREAM, OLM, MOVIE1-3), read straight from the disc image.

  python -X utf8 -I tools/mb.py list            -> work/mb.tsv (archive, index, name, offset, size, extra)
  python -X utf8 -I tools/mb.py get ARC NAME..  -> work/mb/ARC/NAME   (NAME may use * ?)

Format: "MB11CDVD", u32 count, u32 table bytes, u32 data offset, "ARCC", count x 44 bytes (name[32], u32 sector
from the data offset, u32 bytes, u32 extra), then "AEXC".
"""
import fnmatch, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "ps2")]
from game import ORIGINAL, ROOT
import ps2disc
ARCS = ("GAME", "STREAM", "OLM", "MOVIE1", "MOVIE2", "MOVIE3")


def lbas(image=ORIGINAL):
    with ps2disc.DiscImage(image) as d:
        return {os.path.basename(e.path).split(".")[0]: (e.lba, e.size) for e in d.walk() if e.path.upper().endswith(".MB")}


def table(f, lba):
    f.seek(lba * 2048); h = f.read(24)
    assert h[:8] == b"MB11CDVD" and h[20:24] == b"ARCC", h
    n, tb, off = struct.unpack("<3I", h[8:20]); t = f.read(n * 44); out = []
    for i in range(n):
        nm, s, z, x = struct.unpack("<32s3I", t[i * 44:i * 44 + 44])
        out.append((nm.split(b"\0")[0].decode("latin1"), lba * 2048 + off + s * 2048, z, x))
    return out


def main(a):
    L = lbas(); f = open(ORIGINAL, "rb")
    if a[0] == "list":
        os.makedirs(os.path.join(ROOT, "work"), exist_ok=True)
        with open(os.path.join(ROOT, "work", "mb.tsv"), "w", encoding="utf-8") as o:
            for arc in ARCS:
                t = table(f, L[arc][0]); end = (L[arc][0] * 2048 + L[arc][1])
                bad = [n for n, p, z, x in t if p + z > end]
                kinds = {}
                for i, (n, p, z, x) in enumerate(t):
                    o.write(f"{arc}\t{i}\t{n}\t{p}\t{z}\t{x}\n")
                    k = n.rsplit(".", 1)[-1]; c = kinds.setdefault(k, [0, 0]); c[0] += 1; c[1] += z
                print(arc, len(t), "files; outside archive:", len(bad), {k: tuple(v) for k, v in kinds.items()})
    else:
        for n, p, z, x in table(f, L[a[1]][0]):
            if any(fnmatch.fnmatch(n, q) for q in a[2:]):
                d = os.path.join(ROOT, "work", "mb", a[1]); os.makedirs(d, exist_ok=True)
                f.seek(p); open(os.path.join(d, n), "wb").write(f.read(z))


if __name__ == "__main__":
    main(sys.argv[1:])
