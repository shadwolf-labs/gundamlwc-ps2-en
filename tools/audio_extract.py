"""Speech of the game -> work/audio/{voc,movies}/NAME.wav (16 kHz mono, for speech tools).
  python -X utf8 tools/audio_extract.py voc|movies
voc = STREAM.MB clips except music; .adi = "SShd" (type 0x10 PS2 ADPCM, 24 kHz mono) + "SSbd" data from 0x800 or right after."""
import os, struct, sys, wave
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "ps2")]
import pss
from game import ORIGINAL, ROOT
A = os.path.join(ROOT, "work", "audio")
F = np.array([[0, 0], [60, 0], [115, -52], [98, -55], [122, -60]]) / 64.0


def save(path, x, rate):
    n = int(len(x) * 16000 / rate); k = np.hanning(7 if rate < 40000 else 9); k /= k.sum()
    if rate > 16000: x = np.interp(np.arange(n) * rate / 16000, np.arange(len(x)), np.convolve(x, k, "same"))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(np.clip(x, -32768, 32767).astype("<i2").tobytes())


def adpcm(b):
    d = np.frombuffer(b[:len(b) // 16 * 16], np.uint8).reshape(-1, 16); sh = d[:, 0] & 15; ft = np.minimum(d[:, 0] >> 4, 4)
    n = np.stack([d[:, 2:] & 15, d[:, 2:] >> 4], 2).reshape(len(d), 28).astype(int); n = np.where(n > 7, n - 16, n)
    v = (n * 4096.0) / (2.0 ** sh)[:, None]; out = []; a = c = 0.0
    for (f0, f1), row in zip(F[ft].tolist(), v.tolist()):
        for s in row:
            s += a * f0 + c * f1; c = a; a = s; out.append(s)
    return np.array(out)


def job(j):
    kind, name, off, size = j
    with open(ORIGINAL, "rb") as f: f.seek(off); d = f.read(size)
    if kind == "movies":
        _, s, _ = pss.split(d)
        if not s: return name, 0.0          # no sound track
        i, p = pss.parse_sound_header(s)
        x = np.frombuffer(pss.deinterleave_pcm16(s[p:p + i["data_size"]], i["channels"], i["interleave"]).tobytes(), "<i2").reshape(-1, i["channels"]).mean(1); rate = i["rate"]
    else:
        ty, rate, ch = struct.unpack_from("<3I", d, 8); z = struct.unpack_from("<I", d, 0x24)[0]
        assert d[:4] == b"SShd" and ty == 0x10 and ch == 1, name
        x = adpcm(d[len(d) - z:] if len(d) - z >= 0x28 else d[0x28:])
    save(os.path.join(A, kind, name + ".wav"), x, rate); return name, round(len(x) / rate, 2)


if __name__ == "__main__":
    kind = sys.argv[1]; os.makedirs(os.path.join(A, kind), exist_ok=True); J = []
    for l in open(os.path.join(ROOT, "work", "mb.tsv"), encoding="utf-8"):
        a, i, n, p, z, x = l.rstrip("\n").split("\t")
        if kind == "voc" and a == "STREAM" and not n.startswith(("bgm", "gs_se")) or kind == "movies" and a.startswith("MOVIE"): J.append((kind, n[:-4], int(p), int(z)))
    J.sort(key=lambda j: -j[3])
    with ProcessPoolExecutor(6 if kind == "voc" else 3) as ex: R = list(ex.map(job, J))
    with open(os.path.join(ROOT, "work", kind + "_len.tsv"), "w") as o: o.writelines("%s\t%s\n" % r for r in sorted(R))
    print(kind, len(R), "files", round(sum(r[1] for r in R) / 60, 1), "min")
