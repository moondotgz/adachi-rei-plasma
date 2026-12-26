#!/usr/bin/env python3
"""Draws liquid glass app icons and installs them as the icon theme "AdachiRei-Glass".

Add an app: put its one-colour logo in logos/ (simpleicons.org, 24x24), add a line to ICONS, run this again.
"""
import base64
import colorsys
import concurrent.futures
import io
import os
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image

from apps import EXTRA, LOGOS, SKIP, SYMBOLS

HERE = Path(__file__).resolve().parent
THEME = Path.home() / ".local/share/icons/AdachiRei-Glass"
SIZES = (32, 48, 64, 96, 128, 256, 512)

grid = "".join(f'<rect x="{33 + 23 * x}" y="{33 + 23 * y}" width="16" height="16" rx="5"/>' for x in range(3) for y in range(3))
folder = '<path d="M30 45c0-5 3-8 8-8h15l7 8h30c5 0 8 3 8 8v30c0 5-3 8-8 8H38c-5 0-8-3-8-8z"/>'
gear = "".join(f'<rect x="59" y="27" width="10" height="18" rx="3.5" transform="rotate({a} 64 64)"/>' for a in range(0, 360, 45)) \
    + '<path fill-rule="evenodd" d="M64 37a27 27 0 1 0 0 54a27 27 0 1 0 0-54zm0 16a11 11 0 1 1 0 22a11 11 0 1 1 0-22z"/>'


def logo(name):
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', (HERE / f"logos/{name}.svg").read_text())
    return '<g transform="translate(28.5 28.5) scale(2.96)">' + "".join(f'<path d="{d}"/>' for d in paths) + "</g>"


# name: (artwork, light colour, dark colour, icon names it replaces)
ICONS = {
    "apps": (grid, "#6b6e88", "#2b303a", ["adachi-rei-apps"]),
    "settings": (gear, "#9a97ab", "#4a4d5e", ["preferences-system", "systemsettings"]),
    "files": (folder, "#f0907a", "#b9503f", ["org.kde.dolphin", "system-file-manager"]),
    "ghostty": (logo("ghostty"), "#6f86c9", "#2f3a5c", ["com.mitchellh.ghostty"]),
    "zen": (logo("zenbrowser"), "#e88a6f", "#7a3b38", ["zen-browser"]),
    "discord": (logo("discord"), "#aab4f2", "#5a64a8", ["com.discord.libdiscord", "discord"]),
    "steam": (logo("steam"), "#6f9fb0", "#26404c", ["steam"]),
    "claude": (logo("claude"), "#f3b08a", "#cf604e", ["claude-desktop"]),
    "keepassxc": (logo("keepassxc"), "#a9a6bb", "#3b4358", ["keepassxc"]),
    "spotify": (logo("spotify"), "#9dcaba", "#46796a", ["spotifast"]),
}

TILE = '<rect x="8" y="8" width="112" height="112" rx="27" {}/>'  # same tile as MacTahoe
GLASS = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="512" height="512"><defs>
<linearGradient id="b" x1=".2" x2=".8" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="r" x1=".1" x2=".9" y2="1"><stop stop-color="#fff" stop-opacity=".95"/><stop offset=".3" stop-color="#fff" stop-opacity=".18"/><stop offset=".7" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#fff" stop-opacity=".7"/></linearGradient>
<radialGradient id="h" cx=".28" cy=".08" r=".85"><stop stop-color="#fff" stop-opacity=".42"/><stop offset=".55" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="w" cx=".75" cy="1.05" r=".6"><stop stop-color="{a}" stop-opacity=".9"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="{y2}"><stop offset=".2" stop-color="#fff"/><stop offset=".85" stop-color="#dcdbe4"/></linearGradient>
<filter id="s" x="-.3" y="-.3" width="1.6" height="1.6"><feGaussianBlur stdDeviation="2.4"/></filter><clipPath id="c">{plain}</clipPath></defs>
{fill}<g clip-path="url(#c)"><rect width="128" height="128" fill="url(#w)"/><rect width="128" height="128" fill="url(#h)"/>{edge}</g>
<g transform="translate(64 64) scale(.96) translate(-64 -64)"><g fill="#10121a" fill-opacity=".42" transform="translate(0 3)" filter="url(#s)">{art}</g><g fill="{paint}">{art}</g></g>{rim}</svg>"""


# Every other installed app: colours are the closest Rei shade to the app's own.
SHADES = [(10, "#f0907a", "#b9503f"), (24, "#f3b08a", "#cf604e"), (42, "#f2c48a", "#b98146"), (150, "#9dcaba", "#46796a"),
          (192, "#7fabbb", "#2b4854"), (222, "#7f95d6", "#36446e"), (245, "#aab4f2", "#5a64a8"), (300, "#c9a0c4", "#6f4a72"), (340, "#dc9aae", "#874559")]
SLATE = ("#9a97ab", "#4a4d5e")


def shade(rgb):
    h, _, s = colorsys.rgb_to_hsv(*[c / 255 for c in rgb])
    if s < 0.22 or max(rgb) < 45:
        return SLATE
    return min(SHADES, key=lambda x: min(abs(h * 360 - x[0]), 360 - abs(h * 360 - x[0])))[1:]


def symbol(name):
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', (HERE / f"symbols/{name}.svg").read_text())
    return '<g transform="translate(25.6 25.6) scale(.3)">' + "".join(f'<path d="{d}"/>' for d in paths) + "</g>"


def installed():
    """Icon names of all apps that show up in the menu."""
    home, found, seen = Path.home(), set(), set()
    for root in (home / ".local/share", home / ".local/share/flatpak/exports/share", Path("/var/lib/flatpak/exports/share"),
                 Path("/usr/local/share"), Path("/usr/share")):
        for f in sorted((root / "applications").rglob("*.desktop")):
            key = str(f.relative_to(root / "applications"))
            if key in seen:
                continue
            seen.add(key)
            entry = dict(re.findall(r"^(\w+)=(.*)$", f.read_text(errors="replace").split("\n[Desktop Action")[0], re.M))
            if entry.get("NoDisplay") != "true" and entry.get("Hidden") != "true":
                found.add(entry.get("Icon", ""))
    return {n for n in found if not n.startswith("/") and n not in SKIP}


def own_art(name):
    """The app's original icon, preferring its own over MacTahoe's version."""
    home, best = Path.home(), []
    roots = [home / ".local/share/icons/hicolor", home / ".local/share/flatpak/exports/share/icons/hicolor",
             Path("/var/lib/flatpak/exports/share/icons/hicolor"), Path("/usr/share/icons/hicolor")]
    for r in roots:
        for f in r.glob(f"*/apps/{glob_safe(name)}.*"):
            if f.suffix in (".png", ".svg"):
                size = 512 if f.suffix == ".svg" or "scalable" in f.parts else int(re.match(r"\d+", f.parts[-3])[0]) if f.parts[-3][0].isdigit() else 0
                best.append((min(size, 512), f))
    for r in (Path("/usr/share/pixmaps"), home / ".local/share/icons/MacTahoe-dark/apps/scalable", Path("/usr/share/icons/breeze/apps/48")):
        best += [(65, f) for f in r.glob(f"{glob_safe(name)}.*") if f.suffix in (".png", ".svg")]
    for size, f in sorted(best, key=lambda x: -x[0]):
        try:
            data = subprocess.run(["rsvg-convert", "-w", "512", "-h", "512", "-a", str(f)], check=True, capture_output=True).stdout if f.suffix == ".svg" else f.read_bytes()
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            box = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
            if box:
                return im.crop(box)
        except Exception:
            continue
    return None


def glob_safe(name):
    return re.sub(r"([\[\]*?])", r"[\1]", name)


def average(im):
    small = im.resize((32, 32)).convert("RGBA")
    px = [(p[0], p[1], p[2], colorsys.rgb_to_hsv(*[c / 255 for c in p[:3]])[1] * p[3] + 1) for p in small.getdata() if p[3] > 100]
    total = sum(p[3] for p in px) or 1
    return tuple(sum(p[i] * p[3] for p in px) / total for i in range(3)) if px else (90, 90, 100)


def art_svg(im):
    """Square artwork fills the tile, anything else sits on glass."""
    alpha = im.getchannel("A").resize((64, 64))
    solid = sum(v > 200 for v in alpha.getdata()) / 4096
    im.thumbnail((448, 448), Image.LANCZOS)
    if solid > 0.86 and 0.85 < im.width / im.height < 1.18:
        box = 'x="8" y="8" width="112" height="112" preserveAspectRatio="xMidYMid slice"'
        a, b, full = "#444", "#333", True
    else:
        box = 'x="28" y="28" width="72" height="72"'
        (a, b), full = shade(average(im)), False
    buf = io.BytesIO()
    im.save(buf, "PNG")
    image = f'<image {box} href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
    svg = GLASS.format(a=a, b=b, art="", y2=128, paint="url(#g)", plain=TILE.format(""), fill=TILE.format('fill="url(#b)" fill-opacity=".93"'),
                       edge=TILE.format('fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="9" filter="url(#s)"'),
                       rim=TILE.format('fill="none" stroke="url(#r)" stroke-width="1.7"'))
    if full:  # under the shine, which is toned down so the art stays readable
        svg = svg.replace('<rect width="128" height="128" fill="url(#w)"/>', image).replace('stop-opacity=".42"/><stop offset=".55"', 'stop-opacity=".24"/><stop offset=".55"')
    else:
        svg = svg.replace('<g transform="translate(64 64) scale(.96)', f'<g opacity=".4" transform="translate(0 3)" filter="url(#s)">{TILE.format("fill=\'none\'")}</g>{image}<g transform="translate(64 64) scale(.96)')
    return svg


def glyph_svg(art, a, b, span):
    return GLASS.format(a=a, b=b, art=art, y2=span, paint="url(#g)", plain=TILE.format(""), fill=TILE.format('fill="url(#b)" fill-opacity=".93"'),
                        edge=TILE.format('fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="9" filter="url(#s)"'),
                        rim=TILE.format('fill="none" stroke="url(#r)" stroke-width="1.7"'))


def build_other(name):
    key = next((k for k in LOGOS if name == k or (k.startswith("jetbrains-") and name.startswith(k + "-"))), None)
    im = own_art(name)
    colours = shade(average(im)) if im else SLATE
    if key and (HERE / f"logos/{LOGOS[key]}.svg").exists():
        svg, kind = glyph_svg(logo(LOGOS[key]), *colours, 24), "logo"
    elif name in SYMBOLS:
        svg, kind = glyph_svg(symbol(SYMBOLS[name]), *colours, 256), "symbol"
    elif im:
        svg, kind = art_svg(im), "own art"
    else:
        return name, None
    path = HERE / f"svg/{name}.svg"
    path.write_text(svg)
    for size in SIZES[:-1]:
        render(path, THEME / f"apps/{size}/{name}.png", size)
    return name, kind


def render(svg, png, size):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(svg), "-o", str(png)], check=True)


def main():
    shutil.rmtree(THEME, ignore_errors=True)
    for d in ("svg", "layers"):
        shutil.rmtree(HERE / d, ignore_errors=True)
        (HERE / d).mkdir()
    for size in SIZES:
        (THEME / f"apps/{size}").mkdir(parents=True)
    notes = ["Logo layers for Icon Composer: white, 1024x1024, transparent. Suggested background gradients:", ""]
    for name, (art, a, b, targets) in ICONS.items():
        svg = HERE / f"svg/{name}.svg"
        # Gear and grid are several shapes, logos have their own scale, so each gets a gradient that spans it.
        svg.write_text(GLASS.format(a=a, b=b, art=art, y2=128 if "scale(2.96)" not in art else 24, paint="url(#g)",
                                    plain=TILE.format(""), fill=TILE.format('fill="url(#b)" fill-opacity=".93"'),
                                    edge=TILE.format('fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="9" filter="url(#s)"'),
                                    rim=TILE.format('fill="none" stroke="url(#r)" stroke-width="1.7"')))
        if name == "apps":  # the dashboard widget draws its icon 2 px lower than the task manager does
            svg.write_text(svg.read_text().replace('viewBox="0 0 128 128"', 'viewBox="0 5.3 128 128"', 1))
        for size in SIZES:
            first = THEME / f"apps/{size}/{targets[0]}.png"
            render(svg, first, size)
            for alias in targets[1:]:
                shutil.copyfile(first, THEME / f"apps/{size}/{alias}.png")
        layer = HERE / f"layers/{name}.svg"
        layer.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 128 128"><g fill="#fff">{art}</g></svg>\n')
        render(layer, layer.with_suffix(".png"), 1024)
        notes.append(f"{name:<10} {a} -> {b}")
    done = {t for *_, targets in ICONS.values() for t in targets}
    with concurrent.futures.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        results = list(pool.map(build_other, sorted((installed() | EXTRA) - done)))
    for kind in ("logo", "symbol", "own art", None):
        names = [n for n, k in results if k == kind]
        print(f"{kind or 'no icon found, skipped'}: {len(names)}", names if not kind else "")
    (HERE / "layers/COLOURS.txt").write_text("\n".join(notes) + "\n")
    index = ["[Icon Theme]", "Name=Adachi Rei Glass", "Comment=Liquid glass app icons in Adachi Rei colours",
             "Inherits=AdachiRei,MacTahoe-dark,hicolor,breeze", "FollowsColorScheme=true", "Directories=" + ",".join(f"apps/{s}" for s in SIZES)]
    for i, s in enumerate(SIZES):
        low = 24 if i == 0 else SIZES[i - 1] + 1
        index += ["", f"[apps/{s}]", f"Size={s}", f"MinSize={low}", f"MaxSize={s if s < 512 else 1024}", "Type=Scalable", "Context=Applications"]
    (THEME / "index.theme").write_text("\n".join(index) + "\n")
    print(f"{len(ICONS)} icons built")


if __name__ == "__main__":
    main()
