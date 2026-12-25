#!/usr/bin/env python3
"""English pictures, drawn into the originals' own rectangles, palette and size (nothing on the disc moves).
  python -X utf8 tools/pics.py preview        -> work/pv/NAME.png (English) for every changed picture
  pics.write(src, out, iso)                    called by tools/build.py
Text: script/pics.py. Rectangles: the .bnk files (tools/bnk.py). Lettering: Trebuchet, narrowed for the 512-wide screen."""
import functools, hashlib, os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "ps2")]
import bnk, mb, xts
from game import ORIGINAL, ROOT
import importlib.util
_s = importlib.util.spec_from_file_location("pictext", os.path.join(ROOT, "script", "pics.py")); T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
FONT = "C:/Windows/Fonts/trebucbd.ttf"
SX, MINSX = .84, .66
CREDIT = "Translation by shadwolf-labs"


@functools.lru_cache(None)
def font(px): return ImageFont.truetype(FONT, px * 8)


def width(t, px, sx): return font(px).getlength(t) / 8 * sx


def fit(texts, w, px):
    for p in range(px, 8, -1):
        m = max([width(t, p, 1) for t in texts if t] + [1])
        if m * MINSX <= w and (m * .74 <= w or p <= px - 2): return p, min(SX, w / m)
    raise SystemExit("pics: too long: %r (%d)" % (texts, w))


def letters(t, px, sx, h, base):
    """coverage h rows x n columns, baseline at row base"""
    S = 8; n = int(np.ceil(width(t, px, 1))) + 3
    im = Image.new("L", (n * S, h * S), 0); ImageDraw.Draw(im).text((S, base * S), t, font=font(px), fill=255, anchor="ls")
    return np.asarray(im.resize((max(1, int(round(n * sx))), h), Image.LANCZOS), np.float32) / 255


class Pic:
    def __init__(self, idx, pal):
        self.idx = idx.copy(); c = pal.astype(np.float32).copy(); a = np.minimum(c[:, 3], 128) / 128
        self.pm = np.concatenate([c[:, :3] / 255 * a[:, None], a[:, None]], 1); self.changed = False

    def colours(self, r):
        x, y, w, h = r; v, n = np.unique(self.idx[y:y + h, x:x + w], return_counts=True); bg = v[n.argmax()]
        d = np.abs(self.pm[v] - self.pm[bg]).sum(1); ok = d > .6 * d.max()
        if d.max() < .05: raise SystemExit("pics: empty rectangle %r" % (r,))
        ok &= n >= max(2, .03 * n[d > .1].sum()); d = np.where(ok, d, 0)
        return bg, v[d.argmax()]

    def bands(self, r, bg, want):
        x, y, w, h = r; ink = (np.abs(self.pm[self.idx[y:y + h, x:x + w]] - self.pm[bg]).sum(2) > .12).any(1); out = []; s = None
        for i, v in enumerate(list(ink) + [False]):
            if v and s is None: s = i
            if not v and s is not None: out.append([s, i]); s = None
        while len(out) > want:
            k = min(range(len(out) - 1), key=lambda i: (out[i + 1][0] - out[i][1]) * 100 + out[i + 1][1] - out[i][0]); out[k][1] = out.pop(k + 1)[1]
        if len(out) < want: out = [[h * i // want, h * (i + 1) // want] for i in range(want)]
        return [(y + a, y + b) for a, b in out]

    def put(self, r, x, cy, t, px, sx, bg, fg):
        if not t: return
        X, Y, W, H = r; base = 20; m = letters(t, px, sx, 32, base); top = int(round(cy + px * .36)) - base; cap = m
        for j in range(32):
            y = top + j
            if not Y <= y < Y + H: continue
            for i in np.nonzero(cap[j] > .02)[0]:
                xx = int(round(x)) + int(i)
                if X <= xx < X + W:
                    want = self.pm[bg] + (self.pm[fg] - self.pm[bg]) * min(1, float(cap[j, i]) * 1.1)
                    self.idx[y, xx] = np.abs(self.pm - want).sum(1).argmin()
        self.changed = True

    def field(self, r, text, opt, bul=None):
        x, y, w, h = r; x0 = opt.get("x0", 0); al = opt.get("align", "c"); lines = text if isinstance(text, list) else [text]
        bg, fg = opt["col"] if "col" in opt else self.colours(r); px = opt.get("size", 15)
        B = self.bands(r, bg, len(lines)) if len(lines) > 1 else [(y, y + h)]
        if "rows" in opt: B = [(y + 16 * k, y + 16 * k + 16) for k in opt["rows"]]; self.idx[y:y + h, x:x + w] = bg
        norm = [(l[0], {**opt, **l[1]}) if isinstance(l, tuple) else (l, opt) for l in lines]
        plain = [t for t, o in norm if t and "gap" not in o]; p, sx = fit(plain or ["x"], w - x0 - 2, px)
        for (a, b), (t, o) in zip(B, norm):
            if t is None: continue
            ly = (a, b)
            if len(lines) == 1: a2, b2 = y, y + h
            elif "rows" in opt: a2, b2 = a, b
            else: a2, b2 = max(y, a - 1), min(y + h, b + 1)
            lx = o.get("x0", 0); self.idx[a2:b2, x + lx:x + w] = bg; self.changed = True; cy = (a + b) / 2
            if "gap" in o:
                g0, t0, g1, t1 = o["gap"]; self.put(r, x + g0, cy, t0, p, min(sx, .8), bg, fg); q, s2 = fit([t1], w - g1 - 2, p); self.put(r, x + g1, cy, t1, q, s2, bg, fg); continue
            ww = width(t, p, sx) + 2; left = {"l": x + lx, "r": x + w - ww, "c": x + lx + (w - lx - ww) / 2}[o.get("align", "c")]
            self.put(r, left, cy, t, p, sx, bg, fg)


@functools.lru_cache(None)
def rects():
    R = {}
    with open(ORIGINAL, "rb") as f:
        t = {e[0]: e for e in mb.table(f, mb.lbas(ORIGINAL)["GAME"][0])}
        for b in ("title01", "tbmode01", "mcard01"):
            f.seek(t[b + ".bnk"][1]); d = f.read(t[b + ".bnk"][2])
            for p, n, o, _, _ in bnk.fields(d): R[p, n] = struct.unpack_from("<2H", d, o + 4) + struct.unpack_from("<2H", d, o + 10)
    return R


def gallery(p, key):
    H, W_, PO, TH, AR, info = T.G[key]; r = (0, 38, 300, 96); bg, fg = p.colours(r); p.idx[38:236, 0:302] = bg
    for i, (a, b) in enumerate((("Height:", H), ("Weight:", W_), ("Generator output:", PO), ("Total thrust:", TH), ("Armor:", AR))):
        cy = 38 + 18 * i + 8; p.put((0, 38, 300, 96), 0, cy, a, 14, .84, bg, fg); p.put((0, 38, 300, 96), 118 if i < 4 else 46, cy, b, 14, .84, bg, fg)
    for px, sx in ((14, .84), (14, .8), (14, .76), (14, .72), (13, .74), (13, .7), (12, .7)):
        L = [""]
        for w in info.split():
            t = (L[-1] + " " + w).strip()
            if width(t, px, sx) <= 297: L[-1] = t
            else: L.append(w)
        if len(L) <= 5: break
    else: raise SystemExit("pics: gallery text too long " + key)
    for i, t in enumerate(L): p.put((0, 138, 300, 98), 0, 138 + 18 * i + 8, t, px, sx, bg, fg)


def k_mc(name, k): return name.startswith("mc_bunsho") and "msg" in str(k)


def draw(pack, name, idx, pal):
    """-> new index array or None"""
    p = Pic(idx, pal); base = pack.replace("ace.", "")[:-4]
    if name == "ga_message": gallery(p, base.split("_")[1])
    elif name == "sopere":
        for n, t in T.SOPERE.get(base, {}).items(): p.field(rects()["sopere", n], t, {})
    elif name == "tg_title_main":
        x, y, px, sx = 256 - width(CREDIT, 15, .84) / 2, 396, 15, .84; lum = p.pm[:, :3].sum(1); k, w = lum.argmin(), lum.argmax()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): p.put((0, 0, 512, 448), x + dx, y + dy, CREDIT, px, sx, k, k) if 0 else None
        m = letters(CREDIT, px, sx, 32, 20); e = np.asarray(Image.fromarray((np.pad(m, 2) * 255).clip(0, 255).astype(np.uint8)).filter(__import__("PIL.ImageFilter").ImageFilter.MaxFilter(3)), np.float32) / 255; m = np.pad(m, 2)
        X, Y = int(x) - 2, y - 17
        for j, i in zip(*np.nonzero(e > .05)):
            c = p.pm[p.idx[Y + j, X + i]].copy(); c[:3] = c[:3] * (1 - e[j, i]); c[:3] = c[:3] * (1 - min(1, m[j, i])) + p.pm[w][:3] * min(1, max(0, m[j, i]))
            p.idx[Y + j, X + i] = np.abs(p.pm - c).sum(1).argmin()
        p.changed = True
    elif name in T.P:
        spec = T.P[name]; bul = None; todo = []
        for k, t in spec.items():
            t, o = t if isinstance(t, tuple) else (t, {}); r = rects()[name, k] if isinstance(k, str) else k; o = {**({"align": "l"} if k_mc(name, k) else {}), **o}; todo.append((r, t, dict(o)))
        if name.startswith("tb_misn_gai"):
            r0 = (0, 0, 320, 160); col = p.colours(r0); bul = p.idx[2:16, 0:15].copy() if name.endswith("1") else p.idx[34:48, 0:15].copy()
            for r, t, o in todo:
                x, y, w, h = r; p.idx[y:y + 16, x:x + w] = col[0]
                if o["bullet"]: p.idx[y + 2:y + 16, x:x + 15] = bul
                s = t.lstrip("* "); px, sx = fit([s or "x"], w - 20, 15); p.put(r, x + 18, y + 8, s, px, sx, *col)
        else:
            for r, t, o in todo:
                if o.get("col") is None and name in ("ps_komoku1", "sf_forcenm", "vs1_p1p2", "tb_misn"): o["size"] = 14 if r[2] < 90 else 15
                p.field(r, t, o)
    return p.idx if p.changed else None


def packs(f, iso):
    """every picture pack that holds one of our pictures: (position, name, bytes)"""
    want = set(T.P) | {"ga_message", "sopere", "tg_title_main"}; n = {}
    for l in open(os.path.join(ROOT, "work", "pics.tsv"), encoding="utf-8"):
        r = l.rstrip("\n").split("\t")
        if len(r) > 9 and r[3] in want: n.setdefault(int(r[0]), r[1])
    pos = {}
    for l in open(os.path.join(ROOT, "work", "mb.tsv"), encoding="utf-8"):
        a, i, nm, p, z, x = l.rstrip("\n").split("\t")
        if a == "GAME" and int(i) in n: pos[int(i)] = (int(p), nm, int(z))
    for i in sorted(pos): p, nm, z = pos[i]; f.seek(p); yield p, nm, f.read(z)


def one(job):
    pos, nm, d = job; P, Q = xts.split(d); out = []
    for t in Q:
        n, pn, o, z, w, h, bp = t; pal = next((p for p in P if p[0] == pn), P[0]); c = np.frombuffer(d, np.uint8, pal[2], pal[1]).reshape(-1, 4); raw = np.frombuffer(d, np.uint8, z, o)
        if bp not in (4, 8) or not (n in T.P or n in ("ga_message", "sopere", "tg_title_main")): continue
        if bp == 4: raw = np.stack([raw & 15, raw >> 4], 1).reshape(-1)
        else: i = np.arange(256); i = (i & 0xE7) | ((i & 8) << 1) | ((i & 16) >> 1); c = c[i] if len(c) >= 256 else c
        new = draw(nm, n, raw.reshape(h, w), c)
        if new is None: continue
        v = new.reshape(-1).astype(np.uint8); b = (v[0::2] | v[1::2] << 4).tobytes() if bp == 4 else v.tobytes(); assert len(b) == z
        out.append((pos + o, b, nm, n, (new, c)))
    return out


def all_pics(f, iso):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex: return [x for r in ex.map(one, list(packs(f, iso)), chunksize=4) for x in r]


def write(src, out, iso):
    R = all_pics(src, iso)
    for pos, b, *_ in R: out.seek(pos); out.write(b)
    print("pictures:", len(R), "written, bytes", sum(len(r[1]) for r in R))


if __name__ == "__main__":
    d = os.path.join(ROOT, "work", "pv"); os.makedirs(d, exist_ok=True); seen = set()
    with open(ORIGINAL, "rb") as f:
        for pos, b, nm, n, (idx, c) in all_pics(f, ORIGINAL):
            h = hashlib.md5(b).digest()
            if h in seen: continue
            seen.add(h); px = c[np.minimum(idx, len(c) - 1)].copy(); px[..., 3] = np.minimum(px[..., 3].astype(int) * 255 // 128, 255)
            bg = Image.new("RGBA", (idx.shape[1], idx.shape[0]), (40, 40, 90, 255)); bg.alpha_composite(Image.fromarray(px, "RGBA")); bg.convert("RGB").save(os.path.join(d, "%s_%s.png" % (nm[:-4], n)))
    print(len(seen), "different pictures")
