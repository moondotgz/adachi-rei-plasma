#!/usr/bin/env python3
"""Recolours installed copies of MacTahoe (icons and GTK) from blue to Adachi Rei orange.

The originals are only read. Results: icon theme "AdachiRei" and GTK theme "AdachiRei-Dark".
"""
import colorsys
import os
import re
import shutil
import sys
from pathlib import Path

HOME = Path.home()
DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share"))
BASE, ACCENT = (0x31, 0x5B, 0xEF), (0xCF, 0x60, 0x4E)
FOLDER = {"88ccf2": "f0907a", "7cc1ea": "e27a64", "67b1de": "cf604e", "56a1d3": "b75040"}


def hls(rgb):
    return colorsys.rgb_to_hls(*[c / 255 for c in rgb])


def convert(rgb):
    """Blue to orange with the same relative lightness, or None if it isn't a real blue."""
    h, l, s = hls(rgb)
    if not (195 / 360 <= h <= 240 / 360 and s >= 0.45 and 0.12 < l < 0.93):
        return None
    ah, al, as_ = hls(ACCENT)
    nl = min(0.92, max(0.15, al + (l - hls(BASE)[1]) * 0.8))
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(ah, nl, as_ if nl < 0.75 else 0.8))


def recolour(text):
    def from_hex(m):
        new = convert([int(m[1][i:i + 2], 16) for i in (0, 2, 4)])
        return "#%02x%02x%02x" % new + (m[2] or "") if new else m[0]

    def from_rgb(m):
        new = convert([int(v) for v in m.groups()[1:]])
        return m[1] + "%d, %d, %d" % new if new else m[0]

    text = re.sub(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?(?![0-9a-fA-F])", from_hex, text)
    return re.sub(r"(rgba?\(\s*)(\d+),\s*(\d+),\s*(\d+)", from_rgb, text)


def find(name, *roots):
    return next((r / name for r in roots if (r / name).is_dir()), None)


def build_icons():
    src = find("MacTahoe-dark", DATA / "icons", HOME / ".icons", Path("/usr/share/icons"))
    if not src:
        return print("icons: MacTahoe-dark isn't installed, skipped")
    dst = DATA / "icons/AdachiRei"
    shutil.rmtree(dst, ignore_errors=True)
    out = dst / "places/scalable"
    out.mkdir(parents=True)
    pattern = re.compile("#(" + "|".join(FOLDER) + ")", re.I)
    names = set()
    for f in sorted((src / "places/scalable").glob("*.svg")):
        text = f.read_text(errors="ignore")  # follows links, so every alias gets its own file
        if pattern.search(text) and not re.match(r"(blue|cyan)-|folder_color_|folder-(blue|cyan)", f.name):
            (out / f.name).write_text(pattern.sub(lambda m: "#" + FOLDER[m[1].lower()], text))
            names.add(f.name)
    # Keep MacTahoe's line icons at small sizes, or Plasma would shrink the big ones.
    sizes = [d for d in ("16", "22", "24") if (src / "places" / d).is_dir()]
    for d in sizes:
        (dst / "places" / d).mkdir()
        for n in names:
            if (src / "places" / d / n).is_file():
                shutil.copyfile(src / "places" / d / n, dst / "places" / d / n)
    index = ["[Icon Theme]", "Name=Adachi Rei", "Comment=MacTahoe dark with orange folders",
             "Inherits=MacTahoe-dark,hicolor,breeze", "Example=folder",
             "FollowsColorScheme=true",  # lets Plasma tint the small line icons, they are black without it
             "Directories=" + ",".join(["places/scalable"] + ["places/" + d for d in sizes]), "",
             "[places/scalable]", "Size=64", "MinSize=32", "MaxSize=512", "Type=Scalable", "Context=Places"]
    for d in sizes:
        index += ["", f"[places/{d}]", f"Size={d}", "Type=Fixed", "Context=Places"]
    (dst / "index.theme").write_text("\n".join(index) + "\n")
    print(f"icons: {len(names)} folders recoloured")


def build_gtk():
    src = find("MacTahoe-Dark", HOME / ".themes", DATA / "themes", Path("/usr/share/themes"))
    if not src:
        return print("gtk: MacTahoe-Dark isn't installed, skipped")
    dst = HOME / ".themes/AdachiRei-Dark"
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, symlinks=True)
    for version in ("gtk-3.0", "gtk-4.0"):
        for f in (dst / version).rglob("*"):
            if f.suffix in (".css", ".svg") and f.is_file() and not f.is_symlink():
                f.write_text(recolour(f.read_text()))
    index = dst / "index.theme"
    index.write_text(index.read_text().replace("MacTahoe-Dark", "AdachiRei-Dark"))
    print("gtk: done")


if __name__ == "__main__":
    what = sys.argv[1:] or ["icons", "gtk"]
    if "icons" in what:
        build_icons()
    if "gtk" in what:
        build_gtk()
