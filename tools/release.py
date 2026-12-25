#!/usr/bin/env python3
"""Release files, made locally only (nothing is published): one patch per edition with tools/smallpatch.py + README.txt with checksums.
  python -X utf8 tools/release.py VERSION normal=DISC limited=DISC      -> work/release/"""
import hashlib, os, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from game import EDITIONS, ROOT
NAME = {"normal": "", "limited": ".Limited.Box"}


def sums(p):
    def run(k):
        h = 0 if k == "crc" else hashlib.new(k)
        with open(p, "rb") as f:
            while b := f.read(1 << 24):
                if k == "crc": h = zlib.crc32(b, h)
                else: h.update(b)
        return "%08X" % h if k == "crc" else h.hexdigest()
    with ThreadPoolExecutor(3) as ex: return "%d bytes, CRC32 %s, MD5 %s, SHA-1 %s" % (os.path.getsize(p), *ex.map(run, ("crc", "md5", "sha1")))


def one(ver, ed, disc):
    src = os.path.join(ROOT, EDITIONS[ed][0]); out = os.path.join(ROOT, "work", "release", "Gundam.Lost.War.Chronicles.PS2.English.%s%s.xdelta" % (ver, NAME[ed]))
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "smallpatch.py"), "make", src, disc, out], capture_output=True, text=True, encoding="utf-8")
    print("==", ed, "\n", r.stdout, r.stderr, flush=True); assert r.returncode == 0
    return "%s\n  apply to: %s\n    %s\n  patched:\n    %s\n" % (os.path.basename(out), EDITIONS[ed][0], sums(src), sums(disc))


def main(a):
    os.makedirs(os.path.join(ROOT, "work", "release"), exist_ok=True)
    parts = [one(a[0], *x.split("=", 1)) for x in a[1:]]
    open(os.path.join(ROOT, "work", "release", "README.txt"), "w", encoding="utf-8", newline="\r\n").write(
        "Mobile Suit Gundam: Lost War Chronicles (PS2) - English translation %s by shadwolf-labs\n(original title: Kidou Senshi Gundam Senki, Bandai 2002)\n\n"
        "Choose the patch for your edition and apply it with Delta Patcher or another xdelta patcher.\n\n" % a[0] + "\n".join(parts))


if __name__ == "__main__": main(sys.argv[1:])
