#!/usr/bin/env python3
"""Writes the translation into the test disc (made once as a copy of the original), in place.
  python -X utf8 tools/build.py [elf] [pics] [--edition limited --out FILE]     (no part named = all)
Every change keeps its file's place and size, so both editions get the same bytes at the same sectors."""
import os, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "ps2")]
from game import EDITIONS, ROOT, TEST
import ps2disc, subs
ELF_LBA = 312
ICON = "ガンダム戦記".encode("cp932")
SAVE = ("Ｇｕｎｄａｍ", "Ｌｏｓｔ　Ｗａｒ　Ｃｈｒｏｎ．")          # the PS2 browser wants wide letters: line 1, line 2


def main(a):
    ed = a[a.index("--edition") + 1] if "--edition" in a else "normal"
    out = a[a.index("--out") + 1] if "--out" in a else TEST
    parts = [x for x in a if x in ("elf", "pics", "icon")] or ["elf", "pics", "icon"]
    src = os.path.join(ROOT, EDITIONS[ed][0])
    if not os.path.exists(out): shutil.copyfile(src, out)
    with open(src, "rb") as s, open(out, "r+b") as o:
        if "elf" in parts:
            s.seek(ELF_LBA * 2048); d, n, lab = subs.apply(s.read(3070852))
            o.seek(ELF_LBA * 2048); o.write(d); print("program: subtitle block", n, "bytes of", subs.LIMIT - subs.ORG)
        if "icon" in parts:
            import mb
            t = {x[0]: x for x in mb.table(s, mb.lbas(src)["GAME"][0])}["icon.sys"]
            s.seek(t[1]); d = bytearray(s.read(t[2])); assert d[0xC0:0xC0 + 4] == "機動".encode("cp932")
            struct.pack_into("<H", d, 6, len(SAVE[0]) * 2); d[0xC0:0xC0 + 68] = "".join(SAVE).encode("cp932").ljust(68, b"\0")
            o.seek(t[1]); o.write(d)
        if "pics" in parts:
            try: import pics
            except ImportError: pics = None
            if pics: pics.write(s, o, src)


if __name__ == "__main__":
    main(sys.argv[1:])
