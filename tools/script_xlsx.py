#!/usr/bin/env python3
"""The whole script in one workbook: script/LWC_script.xlsx (not in git: game text).
Sheets: Voice, Movies (Japanese as heard by the speech models, English, times), Pictures (picture, rectangle, English)."""
import glob, json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pics, script
ROOT = script.ROOT
WHERE = {"bri_e": "Federation briefing", "bri_z": "Zeon briefing", "ev_": "pilot's radio / battle cry", "na_ms": "gallery: narrator", "tbe": "Federation operator", "tbz": "Zeon operator"}


def ja(kind, k):
    for m in ("large-v3", "large-v3-turbo", "anime"):
        p = os.path.join(ROOT, "work", "asr", m, kind, k + ".json")
        if os.path.exists(p): return "".join(s["text"].strip() for s in json.load(open(p, encoding="utf-8"))["segments"])
    return ""


def main():
    v, m, _, V, M = script.load(); wb = Workbook(); wb.remove(wb.active)
    def sheet(t, head, widths, rows):
        ws = wb.create_sheet(t); ws.append(head)
        for r in rows: ws.append(r)
        for c, w in zip("ABCDEF", widths): ws.column_dimensions[c].width = w
        for c in ws[1]: c.font = Font(bold=True)
        for row in ws.iter_rows(min_row=2):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"; return ws.max_row - 1
    def rows(D, T, kind):
        return [[k, next((w for p, w in WHERE.items() if k.startswith(p)), kind), ja("voc" if kind == "voice" else "movies", k),
                 "\n".join("%.1f  %s" % (c[0], c[2]) for c in D.get(k, [])) or "(no words)"] for k in T]
    n = [sheet("Voice", ["clip", "used in", "Japanese (heard)", "English"], (12, 24, 70, 70), rows(v, V, "voice")),
         sheet("Movies", ["movie", "used in", "Japanese (heard)", "English"], (12, 24, 70, 70), rows(m, M, "movie"))]
    P = []
    f = lambda t: "\n".join(f(x) for x in t) if isinstance(t, list) else (f(t[0]) if isinstance(t, tuple) else ("" if t is None else str(t)))
    for a, d in list(pics.T.P.items()) + [("sopere (%s)" % k, x) for k, x in pics.T.SOPERE.items()]:
        for k, t in d.items(): P.append([a, str(k), f(t)])
    for k, t in pics.T.G.items(): P.append(["msgly_" + k, "profile", "\n".join(t)])
    P.append(["tg_title_main", "title screen", pics.CREDIT]); n.append(sheet("Pictures", ["picture", "place", "English"], (26, 26, 80), P))
    out = os.path.join(ROOT, "script", "LWC_script.xlsx"); wb.save(out); print(out, n)


if __name__ == "__main__": main()
