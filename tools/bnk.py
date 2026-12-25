#!/usr/bin/env python3
"""Sprite rectangles (.bnk): "DTGTFBNK", u32 pictures; per picture 36 bytes: name[32], u32 offset (from the end of this
table) of its fields: u32 count, count x 48 bytes: name[32], 16 bytes rectangle.   python tools/bnk.py FILE [picture]"""
import struct, sys


def s(b): return b.split(b"\0")[0].decode("cp932", "replace")


def fields(d):
    """-> [(picture, field, file offset of the rectangle, 4 numbers)]"""
    assert d[:8] == b"DTGTFBNK"; n = struct.unpack_from("<I", d, 8)[0]; base = 12 + 36 * n; out = []
    for i in range(n):
        pic = s(d[12 + 36 * i:44 + 36 * i]); o = base + struct.unpack_from("<I", d, 44 + 36 * i)[0]
        for k in range(struct.unpack_from("<I", d, o)[0]):
            p = o + 4 + 48 * k; out.append((pic, s(d[p:p + 32]), p + 32, struct.unpack_from("<4I", d, p + 32), d[p + 32:p + 48].hex()))
    return out


if __name__ == "__main__":
    for f in fields(open(sys.argv[1], "rb").read()):
        if len(sys.argv) < 3 or sys.argv[2] in f[0]: print(f[0], f[1], hex(f[2]), f[4])
