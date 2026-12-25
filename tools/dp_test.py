#!/usr/bin/env python3
"""Apply a release patch with the real Delta Patcher (invisible desktop) to a temporary copy of the original disc and compare the MD5.
  python -X utf8 tools/dp_test.py normal|limited TEMPFOLDER"""
import ctypes, glob, hashlib, os, re, shutil, sys, time
from ctypes import wintypes as W
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "capture")]
import hidden_desktop
from game import EDITIONS, ROOT
DP = r"D:\Claude\Delta Patcher\DeltaPatcher.exe"
u = ctypes.windll.user32; CB = ctypes.WINFUNCTYPE(ctypes.c_bool, W.HWND, W.LPARAM)
u.SendMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, ctypes.c_wchar_p]; u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]


def text(h, cls=False):
    b = ctypes.create_unicode_buffer(300); (u.GetClassNameW if cls else u.GetWindowTextW)(h, b, 300); return b.value


def tops(pid):
    o = []
    def f(h, l):
        p = W.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u.IsWindowVisible(h): o.append(h)
        return True
    u.EnumWindows(CB(f), 0); return o


def kids(h):
    o = []; u.EnumChildWindows(h, CB(lambda c, l: (o.append(c), True)[1]), 0); return o


def drive(pid, copy, patch):
    for _ in range(40):
        time.sleep(.5); k = [c for t in tops(pid) for c in kids(t)]
        ed = [c for c in k if text(c, True) == "Edit" and u.IsWindowVisible(c)]; ap = [c for c in k if text(c).replace("&", "") == "Apply patch"]
        if len(ed) >= 2 and ap: break
    else: return "window not found"
    def top(c): r = W.RECT(); u.GetWindowRect(c, ctypes.byref(r)); return r.top
    ed.sort(key=top); main = tops(pid)
    u.SendMessageW(ed[0], 0xC, 0, copy); u.SendMessageW(ed[1], 0xC, 0, patch); time.sleep(1); u.PostMessageW(ap[0], 0xF5, 0, 0)
    for _ in range(600):
        time.sleep(.5); s = [text(c) for t in tops(pid) if t not in main for c in kids(t) if text(c, True) == "Static" and text(c)]
        if s: return s
    return "no answer"


def main(ed, tmp):
    work = os.path.join(tmp, "dp_" + ed); os.makedirs(work); copy = os.path.join(work, "copy.iso")
    rel = os.path.join(ROOT, "work", "release"); shutil.copyfile(os.path.join(ROOT, EDITIONS[ed][0]), copy)
    patch = [p for p in glob.glob(os.path.join(glob.escape(rel), "*.xdelta")) if ("Limited" in p) == (ed == "limited")][0]
    part = open(os.path.join(rel, "README.txt"), encoding="utf-8").read().split(os.path.basename(patch))[1]
    want = re.findall(r"MD5 (\w{32})", part)[1]
    p = hidden_desktop.HiddenProcess([DP], cwd=work)
    try: print(ed, "Delta Patcher says:", hidden_desktop.on_desktop(lambda: drive(p.pid, copy, patch)))
    finally: p.terminate(); time.sleep(1)
    h = hashlib.md5()
    with open(copy, "rb") as f:
        while b := f.read(1 << 24): h.update(b)
    print(ed, "IDENTICAL" if h.hexdigest() == want else "DIFFERENT", h.hexdigest(), "wanted", want, os.listdir(work)); shutil.rmtree(work)


main(*sys.argv[1:])
