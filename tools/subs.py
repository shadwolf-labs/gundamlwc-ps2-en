#!/usr/bin/env python3
r"""
Subtitles drawn by the game itself: over the movies, and while a voice clip plays (briefings, radio, narrator, bridge).
Font, wrapping and letter drawing after ..\\tools\\subs.py (Ichinen Sensou); the hooks are this game's own.

Our block (code + fonts + text) loads at ORG = 0x500000: the C heap (0x428F00 up) uses 8 KB and the game's own pools start
at 0x600000 (pxMemInit), so the space between is never used. In the program file it replaces the developers' symbol
tables after the loaded part (never read by the console): same file size, nothing on the disc moves.

Hooks (each a replaced "jal"):
  0x238B24  MksMoviePlay_EasyRun -> himpg_Main (s1 = movie file name)    -> sub_mopen: which movie; frame counter = 0
  0x245C24  playPss -> loadImage (a0 = upload chain, s4 = parameters)    -> sub_movie: upload, count the frame, draw
  0x165EF4  paxMainDraw -> paxVif1EndList (end of the drawing list)      -> sub_game: which clip plays, draw last
Playing voice: ghiEeMnStream 0x394B00 (the one mono stream): +0 0x100 = in use, +4 file name, +0x28 status.

Text: script/subs/movies.json {"op": [[start s, end s, "English"], ...]}, script/subs/voice.json {"ev_amr00": [...]}
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import mipsasm  # noqa: E402
from game import ROOT  # noqa: E402

TTF = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")
ORG, LIMIT = 0x500000, 0x600000
BASE = 0x100000 - 0x100
FPS = 30000 / 1001
MAXL = 220


class Font:
    """W x H texture (4 bit), cells GH texels high. sx, sy = texels per TV pixel (640 x 480 screen)."""

    def __init__(self, px, w, h, gh, line, sx, sy, out=2):
        self.px, self.w, self.h, self.gh, self.line, self.sx, self.sy, self.out = px, w, h, gh, line, sx, sy, out
        import hashlib, inspect                                     # drawing takes 8 s: kept in work/ until a size or this class changes
        k = hashlib.md5(repr((TTF, px, w, h, gh, line, sx, sy, out, palette(), inspect.getsource(Font))).encode()).hexdigest()[:12]
        c = os.path.join(ROOT, "work", "font_%s.npz" % k)
        if os.path.exists(c):
            z = np.load(c); self.tex = z["tex"]; self.box = tuple(map(int, z["box"])); self.table = {int(r[0]): tuple(map(int, r[1:])) for r in z["tab"]}
            return
        self.build()
        np.savez(c, tex=self.tex, box=np.array(self.box), tab=np.array([(k, *v) for k, v in self.table.items()]))

    def glyph(self, ch, font):
        from PIL import Image, ImageDraw, ImageFilter
        S = 8
        adv = font.getlength(ch) / S
        box = font.getbbox(ch)
        tvw = int(np.ceil(max(adv, box[2] / S))) + 2 * self.out + 3
        w = int(np.ceil(tvw * self.sx))
        tvh = self.gh / self.sy
        big = Image.new("L", (int(round(w / self.sx * S)), int(round(tvh * S))), 0)
        ImageDraw.Draw(big).text(((self.out + 1) * S, (self.out + self.px) * S), ch, font=font, fill=255, anchor="ls")
        fill = np.asarray(big.resize((w, self.gh), Image.LANCZOS), dtype=np.float32) / 255
        ring = big.filter(ImageFilter.MaxFilter(2 * self.out * S + 1))
        edge = np.asarray(ring.resize((w, self.gh), Image.LANCZOS), dtype=np.float32) / 255
        a = np.clip(np.maximum(edge, fill), 0, 1)
        lum = np.where(a > .01, fill / np.maximum(a, .01), 0)
        pal = palette()
        pa, pl = np.array([p[1] for p in pal]), np.array([p[0] * p[1] for p in pal])
        idx = ((a[..., None] - pa) ** 2 + ((lum * a)[..., None] - pl) ** 2).argmin(2).astype(np.uint8)
        cols = np.nonzero(idx.any(0))[0]
        adv = adv * self.sx
        if len(cols) == 0:
            return np.zeros((self.gh, 0), np.uint8), int(round(adv)), 0
        x0 = int(cols.min())
        return idx[:, x0:cols.max() + 1], int(round(adv)), x0 - int(round((self.out + 1) * self.sx))

    def build(self):
        from PIL import ImageFont
        font = ImageFont.truetype(TTF, self.px * 8)
        self.tex = np.zeros((self.h, self.w), np.uint8)
        self.table = {}
        u = v = 0
        for code in range(32, 127):
            img, adv, xo = self.glyph(chr(code), font)
            w = img.shape[1]
            if not w:
                self.table[code] = (0, 0, 0, adv, 0)
                continue
            if u + w > self.w:
                u, v = 0, v + self.gh
            assert v + self.gh <= self.h, "font texture full"
            self.tex[v:v + self.gh, u:u + w] = img
            self.table[code] = (u, v, w, adv, xo)
            u += w + 1
        if u + 4 > self.w:
            u, v = 0, v + self.gh
        assert v + 4 <= self.h
        self.tex[v:v + 4, u:u + 4] = 15              # half see-through black (the box)
        self.box = (u + 1, v + 1)

    def width(self, s):
        return sum(self.table[ord(c)][3] for c in s)

    def bytes(self):
        return (self.tex[:, 0::2] | (self.tex[:, 1::2] << 4)).astype(np.uint8).tobytes()

    def glyphs(self):
        out = bytearray(128 * 8)
        for c, (u, v, w, adv, xo) in self.table.items():
            struct.pack_into("<HHBbBB", out, 8 * c, u, v, w, xo, adv, 0)
        return bytes(out)


def palette():
    """16 (brightness, opacity): 0 clear, 1-4 black 1/4..1, 5-14 grey..white, 15 black 0.62 (box)."""
    return [(0., 0.)] + [(0., a / 4) for a in range(1, 5)] + [(l / 10, 1.) for l in range(1, 11)] + [(0., .62)]


FM = Font(21, 256, 256, 29, 26, 1.0, 1.0)                       # movies: full TV lines
FG = Font(18, 256, 256, 25, 22, 512 / 640, 448 / 480)           # game: 512 x 448

# where voice subtitles go, by clip name prefix: centre x, y, "top" (first line there) or "bottom" (last line there), widest line
PLACE = {"ev": (250, 52, "top", 330), "bri": (256, 396, "bottom", 440), "na": (256, 396, "bottom", 440),
         "tb": (256, 396, "bottom", 440)}
MENU = {"tbe%d" % i for i in range(137, 142)} | {"tbz%d" % i for i in range(141, 146)}    # operator lines of the menus (bottom; found in briefing.olm, title.olm); the others play in missions
SIZE720 = {"noel09", "anie08", "rach09", "ed_e1", "ed_e2", "yuki09", "may07", "jane09", "ed_z1", "ed_z2"}    # 720-wide movies


def place(name):
    if name in ("tbe140", "tbz144"):                                # pilot select: above the bar with the button help
        return (256, 368, "bottom", 440)
    return PLACE["ev" if name[:2] == "tb" and name not in MENU else name.split("_")[0] if "_" in name else name[:2]]


def clean(t):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("…", "..."), ("—", "--"), ("–", "-"), ("é", "e")):
        t = t.replace(a, b)
    assert all(32 <= ord(c) < 127 or c == "\n" for c in t), t
    return t


def wrap(text, f, limit):
    text = clean(text)
    if "\n" in text:
        return text.split("\n")
    if f.width(text) <= limit:
        return [text]
    w, best = text.split(), None
    for i in range(1, len(w)):
        a, b = " ".join(w[:i]), " ".join(w[i:])
        wa, wb = f.width(a), f.width(b)
        if wa <= limit and wb <= limit:
            s = abs(wa - wb) + (0 if wa <= wb else 20) - (25 if a[-1] in ",.!?-;" else 0)
            if best is None or s < best[0]:
                best = (s, a, b)
    if best is None:
        raise SystemExit("subs: too long for 2 lines: %r" % text)
    return [best[1], best[2]]




def wrapn(text, f, limit, most=4):
    """fewest lines no wider than limit, as even as possible"""
    text = clean(text)
    if "\n" in text:
        return text.split("\n")
    w = text.split()
    for n in range(1, most + 1):
        best = None

        def go(i, lines):
            nonlocal best
            if i == len(w):
                s = max(f.width(x) for x in lines) + sum(0 if x[-1] in ",.!?" else 12 for x in lines[:-1])
                if best is None or s < best[0]:
                    best = (s, lines)
                return
            if len(lines) < n:
                for j in range(i + 1, len(w) + 1):
                    x = " ".join(w[i:j])
                    if f.width(x) > limit:
                        break
                    go(j, lines + [x])
        go(0, [])
        if best:
            return best[1]
    raise SystemExit("subs: does not fit: %r" % text)


def record(items, name, movie):
    """-> u16 start, end (movie: frames, voice: 1/100 s), size, parts; parts: x, y, letters | 0x8000 box x1 y1."""
    out = bytearray()
    f, scale = (FM, FPS) if movie else (FG, 100)
    for s, e, text in sorted((i[:3] for i in items), key=lambda i: i[0]):
        if not text:
            continue
        if movie:
            big = name in SIZE720
            cx, limit = (360, 600) if big else (320, 560)
            hud = name[:-2] in ("tut", "demo")                     # play footage: under the TUTORIAL label, left of the pad picture
            if hud:
                cx, limit = 220, 340
            lines = wrapn(text, f, limit, 4 if hud else 2)
            y = 56 if hud else (480 - 40 if big else 448 - 46 if name in ("efsf", "zeon") else 448 - 24) - f.line * len(lines)
        else:
            cx, y, how, limit = place(name)
            lines = wrapn(text, f, limit)
            if how == "bottom":
                y -= f.line * (len(lines) - 1)
        body, n = bytearray(), 0
        if not movie or hud:
            w = max(f.width(x) for x in lines)
            body += struct.pack("<5H", cx - w // 2 - 6, y - 1, 0x8000, cx - w // 2 + w + 6, y + f.line * len(lines) + 4)
            n += 1
        for x in lines:
            b = x.encode("ascii")
            body += struct.pack("<3H", cx - f.width(x) // 2, y, len(b)) + b + b"\0" * (len(b) & 1)
            y += f.line
            n += 1
        assert sum(len(x) for x in lines) < MAXL, text
        a, z = int(round(s * scale)), int(round(e * scale))
        assert 0 <= a < z < 0xFFFF, (name, s, e, text)
        out += struct.pack("<4H", a, z, 8 + len(body), n) + body
    return bytes(out + struct.pack("<4H", 0xFFFF, 0xFFFF, 8, 0))


# ------------------------------------------------------------------------------- graphics packets
def gif(nloop, eop, flg, nreg, regs):
    return struct.pack("<QQ", nloop | (eop << 15) | (flg << 58) | (nreg << 60), regs)


def ad(r, v):
    return struct.pack("<QQ", v, r)


def dma(qwc, tid, addr=0):
    """DMA tag; upper half = VIF codes NOP, DIRECT qwc."""
    return struct.pack("<IIII", qwc | (tid << 28), addr, 0, 0x50000000 | qwc if qwc else 0)


def upload(dbp, dbw, psm, w, h):
    return (gif(4, 0, 0, 1, 0xE) + ad(0x50, (dbp << 32) | (dbw << 48) | (psm << 56)) + ad(0x51, 0)
            + ad(0x52, w | (h << 32)) + ad(0x53, 0))


def prefix(f, font_addr, page):
    """static chain: font + colours to graphics memory, drawing state (not FRAME: that is in the letters' chain)"""
    tbp, cbp = page * 32, (page + 4) * 32
    lw, lh = f.w.bit_length() - 1, f.h.bit_length() - 1
    n = f.w * f.h // 32
    head = upload(tbp, f.w // 64, 0x14, f.w, f.h) + gif(n, 0, 2, 0, 0)
    first = bytearray(dma(len(head) // 16, 1))
    struct.pack_into("<I", first, 8, 0x11000000)          # VIF FLUSH: wait for the game's last drawing
    out = bytes(first) + head + dma(n, 3, font_addr)
    clut = b"".join(struct.pack("<4B", *(int(round(l * 255)),) * 3, int(round(a * 128))) for l, a in palette())
    tex0 = tbp | (f.w // 64 << 14) | (0x14 << 20) | (lw << 26) | (lh << 30) | (1 << 34) | (1 << 35) | (cbp << 37) | (1 << 61)
    env = [(0x3F, 0), (0x14, 0), (0x06, tex0), (0x08, 5), (0x42, 0x44), (0x47, 0x30000), (0x49, 0), (0x1A, 1), (0x46, 1),
           (0x4E, 0x1000000A8 | 0x31 << 24), (0x18, 0), (0x40, 719 << 16 | 479 << 48),
           (0x00, 6 | (1 << 4) | (1 << 6) | (1 << 8))]          # PRIM: sprite, textured, blended, UV
    body = (upload(cbp, 1, 0, 8, 2) + gif(4, 0, 2, 0, 0) + clut + gif(len(env), 1, 0, 1, 0xE)
            + b"".join(ad(r, v) for r, v in env))
    return out + dma(len(body) // 16, 6) + body


CODE = r"""
key8:                               # a0 = name -> t6, t7 = its first 8 bytes (zero after its end)
    addiu t6, zero, 0
    addiu t7, zero, 0
    addiu t0, zero, 0
k8_loop:
    lbu t1, 0(a0)
    beq t1, zero, k8_end
    addiu a0, a0, 1
    sll t2, t0, 3
    sllv t1, t1, t2
    sltiu t3, t0, 4
    beq t3, zero, k8_hi
    nop
    b k8_next
    or t6, t6, t1
k8_hi:
    or t7, t7, t1
k8_next:
    addiu t0, t0, 1
    sltiu t3, t0, 8
    bne t3, zero, k8_loop
    nop
k8_end:
    jr ra
    nop

lookup:                             # t6, t7 = key, a1 = table of key, key, record, 0 -> v0 = record or 0
    lw t0, 0(a1)
    beq t0, zero, lk_none
    addiu a1, a1, 16
    bne t0, t6, lookup
    lw t1, -12(a1)
    bne t1, t7, lookup
    nop
    jr ra
    lw v0, -8(a1)
lk_none:
    jr ra
    addiu v0, zero, 0

sub_mopen:                          # s1 = movie file name; a0 for the game's function
    addiu sp, sp, -32
    sd ra, 0(sp)
    sd a0, 8(sp)
    lui t0, %hi(FRAMENO)
    sw zero, %lo(FRAMENO)(t0)
    jal key8
    move a0, s1
    lui a1, %hi(MOVTAB)
    jal lookup
    addiu a1, a1, %lo(MOVTAB)
    lui t0, %hi(CURMOV)
    sw v0, %lo(CURMOV)(t0)
    ld ra, 0(sp)
    ld a0, 8(sp)
    j HIMPG
    addiu sp, sp, 32

sub_movie:                          # a0 = upload chain, s0 = 0: first buffer, s4 = parameters (+0x34 buffer width)
    addiu sp, sp, -32
    sd ra, 0(sp)
    jal LOADIMAGE
    nop
    lui t0, %hi(FRAMENO)
    lw a1, %lo(FRAMENO)(t0)
    addiu t1, a1, 1
    sw t1, %lo(FRAMENO)(t0)
    lui t0, %hi(CURMOV)
    lw a0, %lo(CURMOV)(t0)
    beq a0, zero, mv_out
    lui a2, %hi(DYNU)
    addiu a2, a2, %lo(DYNU)
    lw t0, 0x34(s4)
    srl t1, t0, 6                   # FBW: 10 or 12
    if s0 pages
    sll t1, t1, 16
    or t9, t2, t1                   # FRAME value, 32 bit
    lui a3, %hi(GLYPHM)
    addiu a3, a3, %lo(GLYPHM)
    addiu t0, zero, GHM16
    lui t1, %hi(BOXM)
    jal draw
    lw t1, %lo(BOXM)(t1)
    beq v0, zero, mv_out
    lui t5, 0x1000
    ori t5, t5, 0xa000              # GIF channel: wait for the picture upload
mv_wait:
    lw t6, 0(t5)
    andi t6, t6, 0x100
    bne t6, zero, mv_wait
    nop
    lui t7, %hi(MCHAIN)
    addiu t7, t7, %lo(MCHAIN)
    sw zero, 0x20(t5)
    sw t7, 0x30(t5)
    addiu t6, zero, 0x105
    sw t6, 0(t5)
    .word 0x0000000f
mv_out:
    ld ra, 0(sp)
    jr ra
    addiu sp, sp, 32

sub_game:
    addiu sp, sp, -32
    sd ra, 0(sp)
    sd s0, 8(sp)
    lui t8, 0x39
    ori t8, t8, 0x4b00              # the mono stream
    lui s0, %hi(VSTATE)
    addiu s0, s0, %lo(VSTATE)       # key, key, last count, time (us), record
    .word 0x400a4800                # mfc0 t2, Count
    lw t4, 8(s0)
    sw t2, 8(s0)
    subu t4, t2, t4
    lw t0, 0(t8)
    addiu t1, zero, 0x100
    bne t0, t1, ga_stop
    addiu t6, zero, 295             # 294.912 cycles = 1 us
    divu t4, t6
    mflo t5
    lw t3, 12(s0)
    addu t5, t5, t3
    jal key8
    addiu a0, t8, 4
    lw t0, 0(s0)
    bne t0, t6, ga_new
    lw t1, 4(s0)
    bne t1, t7, ga_new
    nop
    b ga_have
    sw t5, 12(s0)
ga_new:
    sw t6, 0(s0)
    sw t7, 4(s0)
    sw zero, 12(s0)
    lui a1, %hi(VOCTAB)
    jal lookup
    addiu a1, a1, %lo(VOCTAB)
    sw v0, 16(s0)
ga_have:
    lw a0, 16(s0)
    beq a0, zero, ga_out
    lw a1, 12(s0)
    addiu t2, zero, 10000           # us -> 1/100 s
    divu a1, t2
    mflo a1
    lui t0, %hi(TOGGLE)
    lw t1, %lo(TOGGLE)(t0)
    xori t1, t1, 1
    sw t1, %lo(TOGGLE)(t0)
    lui a2, %hi(DYNU)
    beq t1, zero, ga_buf
    addiu a2, a2, %lo(DYNU)
    addiu a2, a2, DYN_SIZE
ga_buf:
    move s0, a2
    lui t3, 0x32
    lw t4, -15860(t3)               # 0x31C20C: the buffer just drawn
    sll t4, t4, 2
    addu t4, t4, t3
    lw t2, -15892(t4)               # 0x31C1EC: its page
    lui t1, 0x0108                  # 512 wide, 24 bit
    or t9, t2, t1
    lui a3, %hi(GLYPHG)
    addiu a3, a3, %lo(GLYPHG)
    addiu t0, zero, GHG16
    lui t1, %hi(BOXG)
    jal draw
    lw t1, %lo(BOXG)(t1)
    beq v0, zero, ga_out
    nop
    jal OPENDMA                     # closes the game's open packet
    nop
    lui t8, 0x31
    lw v0, -18000(t8)               # write position of the list
    lui t1, 0x5000                  # CALL
    lui t2, %hi(PREFIXG)
    addiu t2, t2, %lo(PREFIXG)
    sw t1, 0(v0)
    sw t2, 4(v0)
    sw zero, 8(v0)
    sw zero, 12(v0)
    sw t1, 16(v0)
    lui t3, 0x0fff
    ori t3, t3, 0xffff
    and t3, s0, t3
    sw t3, 20(v0)
    sw zero, 24(v0)
    sw zero, 28(v0)
    addiu v0, v0, 32
    b ga_out
    sw v0, -18000(t8)
ga_stop:
    sw zero, 0(s0)
    sw zero, 4(s0)
    sw zero, 16(s0)
ga_out:
    ld ra, 0(sp)
    ld s0, 8(sp)
    j ENDLIST
    addiu sp, sp, 32

# draw(a0 = record list, a1 = time, a2 = DYN (uncached), a3 = glyph table, t0 = cell height * 16, t1 = box UV, t9 = FRAME)
# -> v0 = sprites written
draw:
    addiu sp, sp, -16
    sd s0, 0(sp)
    sd s1, 8(sp)
    sw t9, 32(a2)                   # FRAME_1 (quadword 2)
    sw zero, 36(a2)
    addiu s1, a2, 64                # write position
    addiu v0, zero, 0
    addiu s0, zero, 0
dr_loop:
    lhu t2, 0(a0)
    ori t3, zero, 0xffff
    beq t2, t3, dr_done
    sltu t3, a1, t2
    bne t3, zero, dr_done
    lhu t2, 2(a0)
    sltu t3, a1, t2
    beq t3, zero, dr_next
    lhu t4, 6(a0)                   # parts
    addiu t5, a0, 8
dr_part:
    beq t4, zero, dr_next
    addiu t4, t4, -1
    lhu t6, 0(t5)                   # x
    lhu t7, 2(t5)                   # y
    lhu t8, 4(t5)                   # letters or box
    andi t9, t8, 0x8000
    bne t9, zero, dr_box
    addiu t5, t5, 6
    andi t9, t8, 1
    addu t9, t9, t8
    addu v1, t5, t9                 # next part
dr_char:
    beq t8, zero, dr_cend
    lbu t9, 0(t5)
    addiu t5, t5, 1
    addiu t8, t8, -1
    sll t9, t9, 3
    addu t9, a3, t9                 # glyph
    lbu t2, 4(t9)
    beq t2, zero, dr_adv
    sltiu t3, v0, MAXL
    beq t3, zero, dr_adv
    lb t3, 5(t9)
    addu t3, t6, t3
    sll t3, t3, 4                   # x0
    sll t2, t7, 20                  # y0 << 16 (12.4)
    or t3, t3, t2
    addu t3, t3, s0
    sw t3, 8(s1)
    lbu t2, 4(t9)
    sll t2, t2, 4
    addu t3, t3, t2
    sll t2, t0, 16
    addu t3, t3, t2
    sw t3, 24(s1)
    lhu t2, 2(t9)
    sll t2, t2, 20
    lhu t3, 0(t9)
    sll t3, t3, 4
    or t3, t3, t2
    sw t3, 0(s1)
    lbu t2, 4(t9)
    sll t2, t2, 4
    addu t3, t3, t2
    sll t2, t0, 16
    addu t3, t3, t2
    sw t3, 16(s1)
    sw zero, 4(s1)
    sw zero, 12(s1)
    sw zero, 20(s1)
    sw zero, 28(s1)
    addiu s1, s1, 32
    addiu v0, v0, 1
dr_adv:
    lbu t2, 6(t9)
    b dr_char
    addu t6, t6, t2
dr_cend:
    b dr_part
    move t5, v1
dr_box:
    lhu t2, 0(t5)
    lhu t3, 2(t5)
    addiu t5, t5, 4
    sll t6, t6, 4
    sll t7, t7, 20
    or t6, t6, t7
    addu t6, t6, s0
    sll t2, t2, 4
    sll t3, t3, 20
    or t2, t2, t3
    addu t2, t2, s0
    sw t1, 0(s1)
    sw zero, 4(s1)
    sw t6, 8(s1)
    sw zero, 12(s1)
    sw t1, 16(s1)
    sw zero, 20(s1)
    sw t2, 24(s1)
    sw zero, 28(s1)
    addiu s1, s1, 32
    b dr_part
    addiu v0, v0, 1
dr_next:
    lhu t2, 4(a0)
    b dr_loop
    addu a0, a0, t2
dr_done:
    beq v0, zero, dr_out
    sll t2, v0, 1
    addiu t3, t2, 3                 # quadwords after the DMA tag
    lui t4, 0x6000                  # RET
    or t4, t4, t3
    sw t4, 0(a2)
    sw zero, 4(a2)
    sw zero, 8(a2)
    lui t4, 0x5000                  # DIRECT
    or t4, t4, t3
    sw t4, 12(a2)
    addiu t4, zero, 1               # GIF tag: one register, by address
    sw t4, 16(a2)
    lui t4, 0x1000
    sw t4, 20(a2)
    addiu t4, zero, 0xE
    sw t4, 24(a2)
    sw zero, 28(a2)
    addiu t4, zero, 0x4C
    sw t4, 40(a2)
    sw zero, 44(a2)
    ori t4, t2, 0x8000              # GIF tag: 2 loops a sprite, REGLIST UV XYZ2, end
    sw t4, 48(a2)
    lui t4, 0x2400
    sw t4, 52(a2)
    addiu t4, zero, 0x53
    sw t4, 56(a2)
    sw zero, 60(a2)
    .word 0x0000000f
dr_out:
    ld s0, 0(sp)
    ld s1, 8(sp)
    jr ra
    addiu sp, sp, 16
"""
CODE = CODE.replace("    if s0 pages\n", """    beq s0, zero, mv_first
    addiu t2, zero, 0
    sll t2, t1, 3                   # second buffer: FBW * 480 / 32 pages = FBW * 15
    sll t3, t1, 4
    subu t2, t3, t1
mv_first:
""")

HOOKS = {0x238B24: (0x244CB0, "sub_mopen"), 0x245C24: (0x2450C0, "sub_movie"), 0x165EF4: (0x15FE70, "sub_game")}


def load():
    def j(n):
        p = os.path.join(ROOT, "script", "subs", n)
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    return j("movies.json"), j("voice.json")


def block(movies, voice):
    """-> (bytes at ORG, labels)"""
    data = bytearray()
    ext = {"HIMPG": 0x244CB0, "LOADIMAGE": 0x2450C0, "ENDLIST": 0x15FE70, "OPENDMA": 0x15F160, "MAXL": MAXL,
           "GHM16": FM.gh * 16, "GHG16": FG.gh * 16, "DYN_SIZE": 64 + 32 * MAXL}
    names = "FRAMENO CURMOV TOGGLE VSTATE DYNU MCHAIN MOVTAB VOCTAB GLYPHM GLYPHG BOXM BOXG PREFIXG".split()
    size = len(mipsasm.assemble(CODE, ORG, dict(ext, **{n: ORG + 0x10000 for n in names}), ee=True)[0])
    start = ORG + (size + 63 & ~63)

    def put(b, align=16):
        while len(data) % align:
            data.append(0)
        a = start + len(data)
        data.extend(b)
        return a
    sym = dict(ext)
    tex_m, tex_g = put(FM.bytes(), 64), put(FG.bytes(), 64)
    pre_m, pre_g = put(prefix(FM, tex_m, 400), 64), put(prefix(FG, tex_g, 0x150), 64)
    sym["PREFIXG"] = pre_g
    dyn = put(bytes(2 * ext["DYN_SIZE"]), 64)
    sym["DYNU"] = dyn | 0x20000000
    sym["MCHAIN"] = put(dma(0, 5, pre_m) + dma(0, 5, dyn) + dma(0, 7), 64)
    sym["GLYPHM"], sym["GLYPHG"] = put(FM.glyphs()), put(FG.glyphs())
    sym["BOXM"] = put(struct.pack("<I", FM.box[0] * 16 | FM.box[1] * 16 << 16))
    sym["BOXG"] = put(struct.pack("<I", FG.box[0] * 16 | FG.box[1] * 16 << 16))
    sym["FRAMENO"], sym["CURMOV"], sym["TOGGLE"] = put(bytes(4)), put(bytes(4)), put(bytes(4))
    sym["VSTATE"] = put(bytes(32))
    for lab, src, end in (("MOVTAB", movies, ".pss"), ("VOCTAB", voice, ".adi")):
        t = b""
        for n, it in sorted(src.items()):
            if any(i[2] for i in it):
                t += (n + end).encode()[:8].ljust(8, b"\0") + struct.pack("<II", put(record(it, n, lab == "MOVTAB"), 4), 0)
        sym[lab] = put(t + bytes(16))
    code, labels = mipsasm.assemble(CODE, ORG, sym, ee=True)
    assert len(code) == size
    return bytes(code).ljust(start - ORG, b"\0") + bytes(data), {**labels, **sym}


def apply(elf, movies=None, voice=None):
    if movies is None:
        movies, voice = load()
    blk, lab = block(movies, voice)
    elf = bytearray(elf)
    size = len(elf)
    jal = lambda t: 0x0C000000 | t >> 2
    for site, (old, l) in HOOKS.items():
        assert struct.unpack_from("<I", elf, site - BASE)[0] == jal(old), hex(site)
        struct.pack_into("<I", elf, site - BASE, jal(lab[l]))
    ph = struct.unpack_from("<I", elf, 28)[0] + 32 * 5              # last program header: an empty segment
    assert struct.unpack_from("<8I", elf, ph)[4:6] == (0, 0)
    fo = 0x1E2080 + 0xFFF & ~0xFFF                                  # after the loaded part: symbol tables, not loaded
    assert ORG + len(blk) <= LIMIT and fo + len(blk) <= size, "block too big: %x" % len(blk)
    elf[fo:fo + len(blk)] = blk
    elf[fo + len(blk):] = bytes(size - fo - len(blk))               # the rest of the symbols goes too
    struct.pack_into("<8I", elf, ph, 1, fo, ORG, ORG, len(blk), len(blk), 7, 0x1000)
    struct.pack_into("<I", elf, 32, 0)                              # no section table any more
    struct.pack_into("<HH", elf, 48, 0, 0)
    assert len(elf) == size
    return bytes(elf), len(blk), lab
