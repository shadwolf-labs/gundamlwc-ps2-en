"""Which game this project is (Kidou Senshi Gundam Senki: Lost War Chronicles, Bandai 2002): the one place that names
the original discs. Two editions, same data: only the program's file name and mastering sectors differ."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITIONS = {
    "normal": ("Mobile Suit Gundam - Lost War Chronicles (Japan).iso", "SLPS_251.23"),                  # CRC32 BB35BADD
    "limited": ("Mobile Suit Gundam - Lost War Chronicles (Japan) (Limited Box).iso", "SLPS_251.22"),   # CRC32 1C8C6230
}
ISO_NAME, BOOT = EDITIONS["normal"]
ORIGINAL = os.path.join(ROOT, ISO_NAME)
TEST = os.path.join(ROOT, "test_j.iso")    # the one test disc, rebuilt in place


def local_path(name, root=ROOT):
    return os.path.join(root, "work", "disc", *name.split("/"))
