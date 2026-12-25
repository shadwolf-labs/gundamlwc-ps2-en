#!/usr/bin/env python3
"""
Open test_j.iso in a normal, visible window for the user to play: python -X utf8 -I tools/play.py
Uses the project's private PCSX2 (captures/pcsx2) with sound, an Xbox pad (SDL) and the keyboard, and its own memory
card (memcards/play.ps2). The automation settings are kept in inis/PCSX2.test.ini (made on the first run).
"""
import os
import re
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "captures", "pcsx2")
PAD = dict(Up="DPadUp", Down="DPadDown", Left="DPadLeft", Right="DPadRight", Cross="FaceSouth", Circle="FaceEast",
           Square="FaceWest", Triangle="FaceNorth", Start="Start", Select="Back", L1="LeftShoulder", R1="RightShoulder",
           L2="+LeftTrigger", R2="+RightTrigger", L3="LeftStick", R3="RightStick", LUp="-LeftY", LDown="+LeftY",
           LLeft="-LeftX", LRight="+LeftX", RUp="-RightY", RDown="+RightY", RLeft="-RightX", RRight="+RightX",
           LargeMotor="LargeMotor", SmallMotor="SmallMotor")


def main():
    running = subprocess.run(["tasklist", "/fi", "imagename eq pcsx2-qt.exe", "/fo", "csv", "/nh"],
                             capture_output=True, text=True).stdout
    if "pcsx2-qt" in running:
        print("note: a PCSX2 is already running:", running.strip())
    test, live = (os.path.join(DIR, "inis", n) for n in ("PCSX2.test.ini", "PCSX2.ini"))
    if not os.path.exists(test):
        shutil.copyfile(live, test)
    s = open(test, encoding="utf-8").read()
    for a, b in (("OutputMuted = true", "OutputMuted = false"), ("\nSDL = false", "\nSDL = true"),
                 ("EnablePINE = true", "EnablePINE = false"), ("upscale_multiplier = 1", "upscale_multiplier = 2"),
                 ("ConfirmShutdown = false", "ConfirmShutdown = true"),
                 ("InhibitScreensaver = false", "InhibitScreensaver = true")):
        assert a in s, a
        s = s.replace(a, b, 1)
    head, pad = s.split("[Pad1]", 1)
    pad, rest = pad.split("[Pad2]", 1)
    pad = pad.rstrip() + "\n" + "".join(f"{k} = SDL-0/{v}\n" for k, v in PAD.items()) + "\n\n"
    head = re.sub(r"(?ms)^\[MemoryCards\].*?(?=^\[|\Z)", "", head)
    rest = re.sub(r"(?ms)^\[MemoryCards\].*?(?=^\[|\Z)", "", rest)
    s = (head + "[Pad1]" + pad + "[Pad2]" + rest).rstrip() + "\n\n\n[MemoryCards]\nSlot1_Enable = true\nSlot1_Filename = play.ps2\n"
    open(os.path.join(DIR, "inis", "PCSX2.ini"), "w", encoding="utf-8").write(s)
    p = subprocess.Popen([os.path.join(DIR, "pcsx2-qt.exe"), "-batch", "-fastboot", "--", os.path.join(ROOT, "test_j.iso")],
                         cwd=DIR, creationflags=0x00000008 | 0x00000200, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("started, process", p.pid)


main()
