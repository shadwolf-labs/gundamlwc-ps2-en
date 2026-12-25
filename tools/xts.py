#!/usr/bin/env python3
"""XTS picture packs. python -X utf8 tools/xts.py dump  -> work/pics/*.png + work/pics.tsv (GAME.MB, 2D packs only)

"XTSAA\\0", u16 1, u32 0, u16 pictures, u16 palettes; palettes x 48 (name[32], u32 offset, u32 bytes, u16 w, u16 h,
u32 bpp); pictures x 80 (name[32], palette name[32], u32 offset, u32 bytes, u16 w, u16 h, u32 bpp); then data."""
import hashlib, os, struct, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "ps2")]
from game import ROOT, ORIGINAL
SKIP3D = ("basemodel", "fix_pg", "ms_all_", "map_", "hang")


def s(b): return b.split(b"\0")[0].decode("cp932", "replace")


def parse(d):
    assert d[:4] == b"XTSA", d[:16]
    a, b = struct.unpack_from("<2H", d, 12)
    return a, b


def entries(d, npal, npic):
    P = []; p = 16
    for i in range(npal): P.append((s(d[p:p + 32]),) + struct.unpack_from("<2I2HI", d, p + 32)); p += 48
    T = []
    for i in range(npic): T.append((s(d[p:p + 32]), s(d[p + 32:p + 64])) + struct.unpack_from("<2I2HI", d, p + 64)); p += 80
    return P, T


def split(d):
    a, b = parse(d)
    for npal, npic in ((b, a), (a, b)):
        try:
            P, T = entries(d, npal, npic)
        except struct.error:
            continue
        if all(o + z <= len(d) and w * h * bp // 8 == z for *_, o, z, w, h, bp in P + T): return P, T
    raise ValueError("layout")


def image(d, P, t):
    import numpy as np
    from PIL import Image
    n, pn, o, z, w, h, bp = t; raw = np.frombuffer(d, np.uint8, z, o)
    if bp == 32: px = raw.reshape(h, w, 4).copy()
    elif bp == 24: return Image.fromarray(raw.reshape(h, w, 3))
    else:
        pal = next((p for p in P if p[0] == pn), P[0]); c = np.frombuffer(d, np.uint8, pal[2], pal[1]).reshape(-1, 4)
        if bp == 4: raw = np.stack([raw & 15, raw >> 4], 1).reshape(-1)
        else:
            i = np.arange(256); i = (i & 0xE7) | ((i & 8) << 1) | ((i & 16) >> 1); c = c[i] if len(c) >= 256 else c
        px = c[np.minimum(raw, len(c) - 1)].reshape(h, w, 4).copy()
    px[..., 3] = np.minimum(px[..., 3].astype(int) * 255 // 128, 255)
    return Image.fromarray(px)


def one(job):
    i, name, pos, size = job; out = []
    with open(ORIGINAL, "rb") as f: f.seek(pos); d = f.read(size)
    try: P, T = split(d)
    except Exception as e: return [f"{i}\t{name}\tBAD {e} {d[:16].hex()}"]
    for k, t in enumerate(T):
        h = hashlib.md5(d[t[2]:t[2] + t[3]]).hexdigest()[:10]; fn = f"{i:04d}_{name[:-4]}_{k:02d}.png"
        image(d, P, t).save(os.path.join(ROOT, "work", "pics", fn))
        out.append(f"{i}\t{name}\t{k}\t{t[0]}\t{t[1]}\t{t[4]}\t{t[5]}\t{t[6]}\t{h}\t{fn}")
    return out


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "work", "pics"), exist_ok=True)
    jobs = []
    for l in open(os.path.join(ROOT, "work", "mb.tsv"), encoding="utf-8"):
        a, i, n, p, z, x = l.rstrip("\n").split("\t")
        if a == "GAME" and n.endswith(".xts") and not any(k in n for k in SKIP3D): jobs.append((int(i), n, int(p), int(z)))
    with ProcessPoolExecutor(6) as ex, open(os.path.join(ROOT, "work", "pics.tsv"), "w", encoding="utf-8") as o:
        rows = [r for rs in ex.map(one, jobs, chunksize=8) for r in rs]; o.write("\n".join(rows) + "\n")
    print(len(jobs), "packs", len(rows), "pictures", len({r.split("\t")[8] for r in rows if "BAD" not in r}), "unique; bad:", [r for r in rows if "BAD" in r][:5])
