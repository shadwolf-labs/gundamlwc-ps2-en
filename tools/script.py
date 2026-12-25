#!/usr/bin/env python3
"""script/en/*.txt -> script/subs/voice.json + movies.json.   "# clip", then "START English" lines (seconds; a cue ends where the next
starts, at "START-END", or at the clip's end). "=" + clip as the only line: same text as that clip."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "ps2")]; ROOT = os.path.dirname(HERE)


def lens(n): return {l.split("\t")[0]: float(l.split("\t")[1]) for l in open(os.path.join(ROOT, "work", n), encoding="utf-8") if l.strip()}


def fits(t, k, mov):
    """the same limits as subs.record"""
    import subs
    if mov:
        hud = k[:-2] in ("tut", "demo"); f, lim, n = subs.FM, 340 if hud else 600 if k in subs.SIZE720 else 560, 4 if hud else 2
    else:
        f, n = subs.FG, 3; lim = subs.place(k)[3]
    lines, cur = 1, ""
    for w in subs.clean(t).split():                             # greedy = fewest lines
        if cur and f.width(cur + " " + w) > lim: lines += 1; cur = w
        else: cur = (cur + " " + w).strip()
    return lines <= n


def split(c, k, mov):
    """cues too long for the screen -> several, cut at a sentence or clause end, time shared by length"""
    out = []
    for a, z, t in c:
        w = t.split(); cut = [0]
        while cut[-1] < len(w):
            i = cut[-1]; ok = [j for j in range(i + 1, len(w) + 1) if fits(" ".join(w[i:j]), k, mov)]
            if ok[-1] == len(w): cut.append(len(w)); break
            half = max(len(w) - i, 1) / 2 if fits(" ".join(w[i + (len(w) - i) // 2 - 1:]), k, mov) else ok[-1] - i
            rank = lambda j: (0 if w[j - 1][-1] in ".!?" else 8 if w[j - 1][-1] in ",:;" else 14 if w[j] in ("and", "but", "so", "that", "which", "to", "of", "in", "for", "from", "with") else 30) + abs(j - i - half) * 4
            cut.append(min(ok, key=rank))
        parts = [" ".join(w[i:j]) for i, j in zip(cut, cut[1:])]; n = sum(map(len, parts)); p = a
        for x in parts: q = p + (z - a) * len(x) / n; out.append([round(p, 2), round(q, 2), x]); p = q
    return out


doubt = []


def load():
    V, M = lens("voc_len.tsv"), lens("movies_len.tsv"); out = {}, {}; warn = []
    for f in sorted(glob.glob(os.path.join(ROOT, "script", "en", "*.txt"))):
        cur, raw = None, {}
        for i, l in enumerate(open(f, encoding="utf-8")):
            l = l.rstrip("\n")
            if l.startswith("# "): cur = l[2:].strip(); raw[cur] = []; continue
            if not l.strip() or l.startswith("//"): continue
            if l.startswith("="): raw[cur] = l[1:].strip(); continue
            m = re.match(r"([a-z_]+\d\d+): ?(\??)(.+)", l)            # "clip: text" = one cue for the whole clip; "?" = heard doubtfully
            if m:
                k = m[1] if m[1] in V else "ev_" + m[1]
                if m[2]: doubt.append(k)
                raw[k] = [[0.0, None, m[3]]]; continue
            m = re.match(r"([\d.]+)(?:-([\d.]+))? (.+)", l)
            if not m: raise SystemExit("%s:%d %r" % (f, i + 1, l))
            raw[cur].append([float(m[1]), float(m[2]) if m[2] else None, m[3]])
        for k, c in raw.items():
            mov = k in M and k not in V; T = M if mov else V
            if k not in T: raise SystemExit("%s: no clip %s" % (f, k))
            if isinstance(c, str): c = [list(x) for x in raw[c]]
            for i, x in enumerate(c):
                nxt = c[i + 1][0] if i + 1 < len(c) else T[k] + (0 if mov else .4)
                if x[1] is None: x[1] = min(nxt, x[0] + max(2.0, len(x[2]) / 11 + 1.5)) if i + 1 == len(c) and mov else nxt
                d = x[1] - x[0]
                if d <= 0: raise SystemExit("%s %s: bad times %r" % (f, k, x))
                if len(x[2]) / d > 25: warn.append("%s %.1f: %.0f letters/s: %s" % (k, x[0], len(x[2]) / d, x[2]))
            out[1 if mov else 0][k] = split(c, k, mov)
    return out[0], out[1], warn, V, M


if __name__ == "__main__":
    v, m, warn, V, M = load(); d = os.path.join(ROOT, "script", "subs"); os.makedirs(d, exist_ok=True)
    for n, x in (("voice", v), ("movies", m)): json.dump(x, open(os.path.join(d, n + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("voices %d of %d, movies %d of %d" % (len(v), len(V), len(m), len(M))); print("doubtful:", len(doubt), *doubt); print("\n".join(warn))
    if "-m" in sys.argv: print("missing:", [k for k in list(V) + list(M) if k not in v and k not in m])
