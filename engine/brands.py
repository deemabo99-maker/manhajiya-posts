"""
Brand layer for the shared reel engine (engine/reel.py).

The engine was built for المنهجية (purple, Noto Kufi). A spec that says
"brand": "nabigha" re-skins it for المؤسسة النابغة before any sprite is drawn:
palette, gradients, fonts, logo, WhatsApp number and the scene backgrounds.

    import brands; brands.apply(spec.get("brand", "manhajiya"))

Al-Nabigha's look comes from its own logo (a brushed-steel and sapphire hexagon
around a silver cube) and the Al-Nabigha wing of the website (site/index.html):
navy #0D1D4D, royal #1B3A8F, sapphire #2F6BFF, sky #8FB8FF, ice #F2F6FD, a
60/-60 degree triangle lattice, hexagonal icons. The site sets IBM Plex Sans
Arabic; it is not in brand/fonts, so the reels use Tajawal, the closest clean
geometric sans that is (see nabigha/brand/BRAND.md).
"""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageDraw

import kit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NABIGHA = {
    "palette": {
        "purple": "#1B3A8F",   # royal blue: the brand's main colour
        "violet": "#163080",
        "plum": "#0D1D4D",     # navy
        "night": "#081233",
        "magenta": "#2F6BFF",  # sapphire
        "pink": "#4F8BFF",
        "coral": "#8FB8FF",
        "orange": "#5AA8FF",
        "yellow": "#9FD8FF",
        "gold": "#A9CCFF",     # the light accent used for sub-heads on dark scenes
        "paper": "#F2F6FD",
        "mist": "#E3ECFA",
        "ink": "#0D1A33",
        "muted": "#55627A",
        "green": "#1FAF5A",
        "steel": "#C9D2DE",
    },
    "ring": ["#0D1D4D", "#1B3A8F", "#2F6BFF", "#5AA8FF", "#A9D4FF"],
    "warm": ["#CFE6FF", "#8FB8FF", "#4F8BFF"],
    "fonts": {
        "kufi": "Tajawal-Black.ttf",
        "almarai": "Tajawal-Medium.ttf",
        "almarai-bold": "Tajawal-Bold.ttf",
        "almarai-xb": "Tajawal-Bold.ttf",
    },
    "logo": os.path.join(ROOT, "nabigha", "brand", "logo-full.png"),   # the full original logo: hexagon + name (owner, 22 Dec 2026)
    "contact": {"whatsapp": "00962777034598", "instagram": ""},
}

ACTIVE = "manhajiya"


def apply(name):
    """Re-skin the engine in place. Must run before the first sprite or font is made."""
    global ACTIVE
    ACTIVE = name or "manhajiya"
    if ACTIVE != "nabigha":
        return
    import reel  # the engine module, already imported by the caller
    b = NABIGHA
    kit.C.update(b["palette"])
    kit.RING[:] = b["ring"]
    kit.WARM[:] = b["warm"]
    kit.FONT_FILES.update(b["fonts"])
    kit.font.cache_clear()
    kit.LOGO = b["logo"]
    kit.CONTACT.update(b["contact"])
    reel.background = nabigha_background
    reel.edge_texture = nabigha_edge


# ------------------------------------------------------------------ Al-Nabigha backgrounds
_LAT = {}


def _lattice(RW, RH):
    """Triangle lattice (lines at 60 and -60 degrees plus horizontals) with a small
    hexagon at every other node: the pattern of the Al-Nabigha wing of the website."""
    if "l" not in _LAT:
        lay = Image.new("L", (RW, RH), 0)
        d = ImageDraw.Draw(lay)
        step = 70
        t60 = math.tan(math.radians(60))
        for k in range(-RH, RW + RH, step):
            d.line([(k, 0), (k + RH / t60, RH)], fill=150, width=2)
            d.line([(k, 0), (k - RH / t60, RH)], fill=150, width=2)
        hy = step * t60 / 2
        for j, y in enumerate(np.arange(0, RH + hy, hy)):
            d.line([(0, y), (RW, y)], fill=70, width=1)
            for i, x in enumerate(np.arange(0, RW + step, step)):
                xx = x + (step / 2 if j % 2 else 0)
                if (i + j) % 3 == 0:
                    r = 7
                    pts = [(xx + r * math.cos(math.radians(60 * q + 30)), y + r * math.sin(math.radians(60 * q + 30)))
                           for q in range(6)]
                    d.polygon(pts, outline=255)
        a = np.asarray(lay, dtype=np.float32) / 255.0
        yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
        edge = np.minimum.reduce([xx, RW - 1 - xx, yy, RH - 1 - yy])
        w = 0.30 + 0.70 * np.clip(1 - edge / 280.0, 0, 1)   # strongest at the edges (Meta border guard)
        _LAT["l"] = a * w
    return _LAT["l"]


def nabigha_edge(bg, kind):
    RW, RH = bg.size
    a = _lattice(RW, RH)
    col = (210, 228, 255) if kind != "light" else (27, 58, 143)
    strength = 0.38 if kind != "light" else 0.36
    base = np.asarray(bg.convert("RGB"), dtype=np.float32)
    m = (a * strength)[..., None]
    out = base * (1 - m) + np.array(col, dtype=np.float32) * m
    return Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")


def nabigha_background(kind, seed=0, tint=None):
    from kit import linear_gradient
    RW, RH = 1080, 1920
    C = kit.C
    if kind == "flat":
        cols = tint if isinstance(tint, list) else [tint or C["purple"], tint or C["purple"]]
        return linear_gradient((RW, RH), cols, 115)
    if kind == "dark":
        bg = linear_gradient((RW, RH), [C["night"], C["plum"], "#12286A"], 115)
    elif kind == "purple":     # the brand's royal-blue scene
        bg = linear_gradient((RW, RH), [C["purple"], "#14307A", C["plum"]], 125)
    else:
        bg = linear_gradient((RW, RH), ["#FFFFFF", C["paper"], C["mist"]], 90)
    # a large faint steel hexagon in a corner, echoing the logo (drawn on its own layer so it blends)
    lay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = (930, 230) if seed % 2 == 0 else (150, 1690)
    col = (255, 255, 255, 34) if kind != "light" else (27, 58, 143, 26)
    for r, w in ((210, 10), (160, 4)):
        pts = [(cx + r * math.cos(math.radians(60 * q)), cy + r * math.sin(math.radians(60 * q))) for q in range(6)]
        d.line(pts + [pts[0]], fill=col, width=w)
    bg = Image.alpha_composite(bg.convert("RGBA"), lay)
    return nabigha_edge(bg, kind)
