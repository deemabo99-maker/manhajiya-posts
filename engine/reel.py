"""
Weekly reel renderer for المنهجية (1080 x 1920, 30 fps, H.264 + original music).

    python3 engine/reel.py posts/batch-01/reel.json posts/batch-01/reel.mp4

A reel is a list of scenes. Each scene has a background and elements; every
element is pre-rendered once as a sprite and then animated (slide / pop / fade)
while frames are piped straight into ffmpeg. Text stays inside the Reels safe
zone (y 260-1450) so Instagram/Facebook overlays never cover it.

Batch-03 added the questionnaire `likert` row, the reviewer's pen `mark`, flying
reference cards (`fly`), a world-space `dolly` camera for scale reveals (zoom in
or out by any factor, sprites built hi-res with `res`), the `iris` mask reveal,
a button `press`, a generic `out` exit and new sfx (tick, pen, flick, tap, swell).

Batch-04 added the `phone` chat screen that is typed into (letters land in the input,
the message flies up, "typing…" dots, replies pop, auto-scroll, a WhatsApp contact
bubble), the `proof` page (a magnifying `loupe` that leaves corrected words behind it,
or a `scan` beam with highlighter strokes and source tags), the `snap` page whose
crooked blocks snap onto dashed margin guides, a full-bleed edge texture on every
background (Meta border guard), the lower-third `orbit` imagery, and sfx
send/pop/scan/fix/snap.

Batch-05 added the running `hourglass` (draining sand, grains, mound, flips), the
time-pressure `checklist` (throbbing empty boxes, draw-on ticks, highlighter swipe, progress
bar, a WhatsApp CTA row), the particle `morph` (a line dissolves into grains sampled from
its glyphs and re-forms elsewhere as another line — Arabic into English across a seam),
the presentation `deck` (slides turned over one by one), moods pressure/bridge and sfx
sand/flip/morph/clock.

Batch-06 added the 3-D `book` (a bound thesis projected in true perspective — yaw/pitch/
scale keyframes, a page block that thickens chapter by chapter with coloured index bands on
the fore-edge, a cover that crossfades from blank to typeset, a back cover that carries the
CTA when the book is spun round, contact shadow, face lighting) and the split-flap `flap`
cell (folds through scrambled values before landing, per-value styles, hinge, clack per
fold) for departures boards and flip-clock countdowns; moods bound/depart, sfx flap/riffle.

Batch-09 added the torn split-screen `seam` (per-side layers clipped live at a jagged
tear that can push one world out of frame), the `glitch` animation, the investigation
`board` (felt, swinging pinned cards, red yarn with a twanging sag, a gap slot), moods
split/board and sfx rip/glitch/pin/twang.

Batch-02 added self-drawing ("dynamic") elements — path, chart, typewriter,
scatter, burst — plus box/stamp sprites, the slam/drop/wipe animations, a
scene camera (push-in + shake on impact), hard cuts, per-reel music moods
and synthesised sound effects that follow the edit.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit import C, RING, WARM, font, linear_gradient, rgb  # noqa: E402

RW, RH, FPS = 1080, 1920, 30
SS = 2  # supersampling for sprites (kit fonts are already 2x)
XFADE = 0.35


# ------------------------------------------------------------------ easing
def ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def ease_out_back(x, k=1.7):
    x -= 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


# ------------------------------------------------------------------ sprites
def _finish(img2x):
    return img2x.resize((img2x.width // SS, img2x.height // SS), Image.LANCZOS)


def _kw(t):
    return {"direction": "rtl", "language": "ar"} if any("؀" <= c <= "ۿ" for c in t) else {}


def sprite_text(text, fname, size, wght=None, color="#FFFFFF", gradient=None, shadow=True):
    f = font(fname, size, wght)
    l, t, r, b = f.getbbox(text, **_kw(text))
    pad = 40 * SS
    w, h = (r - l) + pad * 2, (b - t) + pad * 2
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - l, pad - t), text, font=f, fill=255, **_kw(text))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(10 * SS)).point(lambda v: int(v * 0.45))
        shl = Image.new("RGBA", (w, h), (20, 4, 30, 0))
        shl.putalpha(sh)
        img.alpha_composite(shl, (0, 8 * SS))
    if gradient:
        g = linear_gradient((w, h), gradient, 0)
    else:
        g = Image.new("RGBA", (w, h), rgb(color))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(g, (0, 0), mask)
    img.alpha_composite(layer)
    return _finish(img)


def _round_rect(size, radius, fill=None, gradient=None, angle=0, outline=None, width=0, shadow=False):
    w, h = size
    m = 30 * SS if shadow else 0
    img = Image.new("RGBA", (w * SS + 2 * m, h * SS + 2 * m), (0, 0, 0, 0))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=radius * SS, fill=255)
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(14 * SS)).point(lambda v: int(v * 0.35))
        shl = Image.new("RGBA", img.size, (20, 4, 30, 0))
        shl.putalpha(sh)
        img.alpha_composite(shl, (0, 10 * SS))
        img = img.crop((0, 0, img.width, img.height))
    if gradient or fill:
        src = linear_gradient(img.size, gradient, angle) if gradient else Image.new("RGBA", img.size, rgb(fill))
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        layer.paste(src, (0, 0), mask)
        img.alpha_composite(layer)
    if outline:
        ol = Image.new("L", img.size, 0)
        ImageDraw.Draw(ol).rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=radius * SS,
                                             outline=255, width=int(width * SS))
        src = linear_gradient(img.size, outline, 0) if isinstance(outline, list) else Image.new("RGBA", img.size, rgb(outline))
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        layer.paste(src, (0, 0), ol)
        img.alpha_composite(layer)
    return img, m


def sprite_pill(text, size=40, fg="#FFFFFF", bg=None, gradient=None, outline=None, fname="almarai-xb", padx=46, h=None):
    f = font(fname, size)
    l, t, r, b = f.getbbox(text, **_kw(text))
    tw = (r - l) / SS
    ph = h or size * 2.0
    pw = tw + padx * 2
    img, m = _round_rect((int(pw), int(ph)), ph / 2, fill=bg, gradient=gradient, outline=outline, width=3,
                         shadow=bool(bg or gradient))
    d = ImageDraw.Draw(img)
    d.text((m + pw * SS / 2, m + ph * SS / 2), text, font=f, fill=rgb(fg), anchor="mm", **_kw(text))
    return _finish(img)


def sprite_whatsapp(scale=1.0):
    num = kit.CONTACT["whatsapp"]
    fnum = font("latin", 40 * scale)
    flab = font("almarai-xb", 36 * scale)
    nw = (fnum.getbbox(num)[2] - fnum.getbbox(num)[0]) / SS
    lw = (flab.getbbox("واتساب", **_kw("واتساب"))[2] - flab.getbbox("واتساب", **_kw("واتساب"))[0]) / SS
    ph = 104 * scale
    pw = nw + lw + 170 * scale
    img, m = _round_rect((int(pw), int(ph)), ph / 2, fill=C["green"], shadow=True)
    d = ImageDraw.Draw(img)
    gx, gy = m + (pw - 58 * scale) * SS, m + ph / 2 * SS
    r = 30 * scale * SS
    d.polygon([(gx - 0.7 * r, gy + 0.55 * r), (gx - 1.15 * r, gy + 1.15 * r), (gx - 0.15 * r, gy + 0.95 * r)], fill="#FFFFFF")
    d.ellipse([gx - r, gy - r, gx + r, gy + r], fill="#FFFFFF")
    d.text((gx, gy + 2 * SS), "☎", font=font("latin", 34 * scale), fill=rgb(C["green"]), anchor="mm")
    d.text((gx - 52 * scale * SS, gy), "واتساب", font=flab, fill="#FFFFFF", anchor="rm", **_kw("واتساب"))
    d.text((m + 34 * scale * SS, gy + 2 * SS), num, font=fnum, fill="#FFFFFF", anchor="lm")
    return _finish(img)


def sprite_logo(width):
    lg = Image.open(kit.LOGO).convert("RGBA")
    h = int(width * lg.height / lg.width)
    pad = 26
    img, m = _round_rect((width + 2 * pad, h + 2 * pad), 40, fill="#FFFFFF", shadow=True)
    lg2 = lg.resize((width * SS, h * SS), Image.LANCZOS)
    img.alpha_composite(lg2, (m + pad * SS, m + pad * SS))
    return _finish(img)


def sprite_card(icon, title, desc, w=900, h=170, dark=False):
    img, m = _round_rect((w, h), 34, fill="#FFFFFF", shadow=True)
    d = ImageDraw.Draw(img)
    # icon disc (right side, RTL)
    cx, cy, r = m + (w - 88) * SS, m + h / 2 * SS, 52 * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    g = linear_gradient(img.size, RING, 45)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(g, (0, 0), disc)
    img.alpha_composite(layer)
    d.text((cx, cy + 2 * SS), icon, font=font("latin", 44), fill="#FFFFFF", anchor="mm")
    d.text((cx - 90 * SS, cy - 26 * SS), title, font=font("kufi", 36, 800), fill=rgb(C["ink"]), anchor="rm", **_kw(title))
    d.text((cx - 90 * SS, cy + 32 * SS), desc, font=font("almarai", 30), fill=rgb(C["muted"]), anchor="rm", **_kw(desc))
    return _finish(img)


def sprite_doc(w=150, h=186):
    img, m = _round_rect((w, h), 18, fill="#FFFFFF", shadow=True)
    d = ImageDraw.Draw(img)
    x0, y0 = m + 22 * SS, m + 26 * SS
    d.rounded_rectangle([x0, y0, x0 + (w - 44) * SS, y0 + 16 * SS], radius=8 * SS, fill=rgb(C["purple"]))
    for k in range(4):
        yy = y0 + (36 + k * 22) * SS
        ww = (w - 44) * (0.9 if k % 2 == 0 else 0.65)
        d.rounded_rectangle([x0, yy, x0 + ww * SS, yy + 10 * SS], radius=5 * SS, fill=rgb("#E4DAEC"))
    # mini bars
    bx = x0
    for k, hh in enumerate([22, 34, 28, 44]):
        d.rounded_rectangle([bx + k * 24 * SS, m + (h - 24 - hh) * SS, bx + (k * 24 + 14) * SS, m + (h - 24) * SS],
                            radius=4 * SS, fill=rgb([C["gold"], C["orange"], C["pink"], C["purple"]][k]))
    return _finish(img)


def sprite_table_header(cols, w=900, h=96):
    img, m = _round_rect((w, h), 26, gradient=[C["violet"], C["purple"], C["magenta"]], angle=0, shadow=True)
    d = ImageDraw.Draw(img)
    cw = w / len(cols)
    for i, c in enumerate(cols):
        cx = m + (w - cw * (i + 0.5)) * SS
        d.text((cx, m + h / 2 * SS), c, font=font("almarai-xb", 32), fill="#FFFFFF", anchor="mm", **_kw(c))
    return _finish(img)


def sprite_table_row(cells, w=900, h=88, idx=0):
    img, m = _round_rect((w, h), 22, fill="#FFFFFF" if idx % 2 == 0 else "#F7F2FA", shadow=True)
    d = ImageDraw.Draw(img)
    n = len(cells)
    cw = w / n
    for i, c in enumerate(cells):
        cx = m + (w - cw * (i + 0.5)) * SS
        cy = m + h / 2 * SS
        if c == "#bar":
            bw = (cw * 0.55) * SS
            d.rounded_rectangle([cx - bw / 2, cy - 9 * SS, cx + bw / 2, cy + 9 * SS], radius=9 * SS,
                                fill=rgb(["#E9D5F5", "#FBE0C2"][i % 2]))
        elif c == "#ok":
            r = 26 * SS
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(C["green"]))
            d.text((cx, cy + 1 * SS), "✓", font=font("latin", 30), fill="#FFFFFF", anchor="mm")
        else:
            fn = font("latin", 30) if c.isascii() else font("almarai-bold", 30)
            d.text((cx, cy), c, font=fn, fill=rgb(C["ink"]), anchor="mm", **_kw(c))
    return _finish(img)


def sprite_ring(r, width, alpha=255):
    size = int(2 * r + 4)
    img = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    c = size * SS / 2
    d.ellipse([c - r * SS, c - r * SS, c + r * SS, c + r * SS], fill=alpha)
    d.ellipse([c - (r - width) * SS, c - (r - width) * SS, c + (r - width) * SS, c + (r - width) * SS], fill=0)
    img.paste(linear_gradient(img.size, RING, 45), (0, 0), mask)
    return _finish(img)


def sprite_box(w, h, radius=36, fill="#FFFFFF", gradient=None, angle=0, outline=None, width=0, shadow=True):
    grad = RING if gradient == "ring" else (WARM[::-1] if gradient == "warm" else gradient)
    if isinstance(fill, str):
        fill = _rgba(fill)  # allows '#RRGGBBAA' for translucent bands
    img, m = _round_rect((w, h), radius, fill=fill if not grad else None, gradient=grad, angle=angle,
                         outline=outline, width=width, shadow=shadow)
    return _finish(img)


def sprite_stamp(text, sub=None, color="#D7266B", rot=-11, size=78):
    """Rubber stamp: double border, bold text, slightly rough ink, rotated."""
    f = font("kufi", size, 900)
    l, t, r, b = f.getbbox(text, **_kw(text))
    tw, th = (r - l) / SS, (b - t) / SS
    w, h = int(tw + 120), int(th + (150 if sub else 90))
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([6 * SS, 6 * SS, (w - 6) * SS, (h - 6) * SS], radius=26 * SS, outline=255, width=9 * SS)
    d.rounded_rectangle([20 * SS, 20 * SS, (w - 20) * SS, (h - 20) * SS], radius=18 * SS, outline=255, width=3 * SS)
    cy = (h / 2 - (22 if sub else 0)) * SS
    d.text((w / 2 * SS, cy), text, font=f, fill=255, anchor="mm", **_kw(text))
    if sub:
        d.text((w / 2 * SS, (h - 52) * SS), sub, font=font("latin", 30), fill=255, anchor="mm")
    # ink texture: knock out random speckles
    rng = np.random.default_rng(7)
    noise = (rng.random((img.height // 6, img.width // 6)) > 0.16).astype("uint8") * 255
    nimg = Image.fromarray(noise, "L").resize(img.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(2))
    mask = Image.fromarray((np.asarray(mask, dtype=np.uint16) * np.asarray(nimg, dtype=np.uint16) // 255).astype("uint8"))
    layer = Image.new("RGBA", img.size, rgb(color))
    img.paste(layer, (0, 0), mask)
    img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    return _finish(img)


def sprite_chip(text, size=30, color="#FFFFFF", alpha=40):
    """Small translucent data chip (a raw number floating around)."""
    f = font("latin", size)
    l, t, r, b = f.getbbox(text)
    w, h = int((r - l) / SS + 36), int(size * 1.7)
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=h * SS / 2, fill=rgb(color)[:3] + (alpha,),
                        outline=rgb(color)[:3] + (120,), width=2 * SS)
    d.text((w * SS / 2, h * SS / 2), text, font=f, fill=rgb(color)[:3] + (190,), anchor="mm")
    return _finish(img)


def build_sprite(e):
    k = e["type"]
    if k == "box":
        return sprite_box(e["w"], e["h"], e.get("radius", 36), e.get("fill", "#FFFFFF"), e.get("gradient"),
                          e.get("angle", 0), e.get("outline"), e.get("width", 0), e.get("shadow", True))
    if k == "stamp":
        return sprite_stamp(e["text"], e.get("sub"), e.get("color", "#D7266B"), e.get("rot", -11), e.get("size", 78))
    if k == "text":
        return sprite_text(e["text"], e.get("font", "kufi"), e.get("size", 80), e.get("wght"),
                           e.get("color", "#FFFFFF"), WARM[::-1] if e.get("gradient") == "warm" else
                           (RING[::-1] if e.get("gradient") == "ring" else None), e.get("shadow", True))
    if k == "pill":
        grad = RING if e.get("gradient") == "ring" else (WARM[::-1] if e.get("gradient") == "warm" else None)
        return sprite_pill(e["text"], e.get("size", 40), e.get("fg", "#FFFFFF"), e.get("bg"), grad, e.get("outline"),
                           fname=e.get("fname", "almarai-xb"), padx=e.get("padx", 46))
    if k == "whatsapp":
        return sprite_whatsapp(e.get("scale", 1.0))
    if k == "logo":
        return sprite_logo(e.get("width", 300))
    if k == "card":
        return sprite_card(e["icon"], e["title"], e["desc"])
    if k == "doc":
        return sprite_doc(e.get("w", 150), e.get("h", 186))
    if k == "thead":
        return sprite_table_header(e["cols"])
    if k == "trow":
        return sprite_table_row(e["cells"], idx=e.get("idx", 0))
    if k == "refcard":
        return sprite_minicard(e["text"], 250, 110, e.get("band"), e.get("scale", 1.0))
    if k == "ring":
        return sprite_ring(e["r"], e.get("width", 14), e.get("alpha", 255))
    raise ValueError(k)


# ------------------------------------------------------------------ backgrounds
def background(kind, seed=0, tint=None):
    """A kinetic-type scene wants a flat field, not the brand's patterned gradient:
    pass bg "flat" and `tint` (one colour, or two for a soft duotone sweep)."""
    if kind == "flat":
        cols = tint if isinstance(tint, list) else [tint or C["purple"], tint or C["purple"]]
        return linear_gradient((RW, RH), cols, 115)
    if kind == "dark":
        bg = linear_gradient((RW, RH), [C["night"], "#3A1250", C["plum"]], 115)
    elif kind == "purple":
        bg = linear_gradient((RW, RH), [C["purple"], C["violet"], C["plum"]], 125)
    else:
        bg = linear_gradient((RW, RH), ["#FFFFFF", C["paper"], C["mist"]], 90)
    d = ImageDraw.Draw(bg)
    dot = (255, 255, 255, 70) if kind != "light" else rgb(C["purple"])[:3] + (90,)
    ox, oy = (70, 190) if seed % 2 == 0 else (820, 1560)
    for i in range(7):
        for j in range(4):
            cx, cy = ox + i * 26, oy + j * 26
            d.ellipse([cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5], fill=dot)
    ink = (255, 255, 255, 220) if kind != "light" else rgb(C["ink"])
    for (px, py) in ([(960, 240), (110, 1500)] if seed % 2 == 0 else [(120, 260), (980, 1480)]):
        d.rectangle([px - 13, py - 4, px + 13, py + 4], fill=ink)
        d.rectangle([px - 4, py - 13, px + 4, py + 13], fill=ink)
    return edge_texture(bg, kind)


_TEX = {}


def edge_texture(bg, kind):
    """batch-04 — Meta border guard. A full-bleed brand texture (dot lattice + soft diagonal
    ribbons) that is strongest at the frame edges and quiet behind the text, so no edge of
    any frame is ever a flat band of colour (Instagram read the old flat edges as a
    "border"). Every scene background goes through this."""
    if kind not in _TEX:
        lay = Image.new("L", (RW, RH), 0)
        d = ImageDraw.Draw(lay)
        for yy in range(-30, RH + 60, 60):          # diagonal ribbons, 45 degrees
            d.line([(-60, yy), (RW + 60, yy - RW - 120)], fill=40, width=16)
        for yy in range(-RW, RH, 60):
            d.line([(-60, yy), (RW + 60, yy - RW - 120)], fill=40, width=16)
        for j in range(0, RH + 30, 30):              # dot lattice, offset rows
            for i in range(0, RW + 30, 30):
                cx = i + (15 if (j // 30) % 2 else 0)
                d.ellipse([cx - 3.2, j - 3.2, cx + 3.2, j + 3.2], fill=255)
        a = np.asarray(lay, dtype=np.float32) / 255.0
        yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
        edge = np.minimum.reduce([xx, RW - 1 - xx, yy, RH - 1 - yy])
        w = 0.35 + 0.65 * np.clip(1 - edge / 260.0, 0, 1)   # 1.0 at the edge, 0.35 inside
        _TEX[kind] = (a * w)
    a = _TEX[kind]
    col = (255, 255, 255) if kind != "light" else rgb(C["purple"])[:3]
    strength = 0.36 if kind != "light" else 0.34
    base = np.asarray(bg.convert("RGB"), dtype=np.float32)
    m = (a * strength)[..., None]
    out = base * (1 - m) + np.array(col, dtype=np.float32) * m
    return Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")


def glow_sprite(color, r, alpha):
    size = int(r * 4.4)  # room for the blur tail (r*3 clipped it into a visible square on light scenes)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=rgb(color)[:3] + (alpha,))
    return img.filter(ImageFilter.GaussianBlur(r * 0.45))


# ------------------------------------------------------------------ dynamic elements (batch-02)
# These are redrawn every frame instead of being a single pre-rendered sprite,
# so they can *draw themselves*: a line that is traced on, bars that grow,
# words typed one by one, data points that drift and then snap into a trend.

def _partial(pts, p):
    """First fraction p (0..1) of a polyline, by length. Returns points + head."""
    if p <= 0:
        return [], None
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(seg) or 1
    want = total * clamp(p)
    out = [pts[0]]
    for i, L in enumerate(seg):
        if want >= L:
            out.append(pts[i + 1])
            want -= L
        else:
            a = want / L if L else 0
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * a
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * a
            out.append((x, y))
            break
    return out, out[-1]


def _rgba(c):
    """'#RRGGBB' or '#RRGGBBAA'."""
    c = c.lstrip("#")
    if len(c) == 8:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4, 6))
    return rgb("#" + c)


def _bezier(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        u = i / n
        a, b, c, d = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


def _overlay_draw(frame, box, fn):
    """Draw with fn(draw, ox, oy, k) on a 2x RGBA layer covering box, then composite."""
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, RW), min(y1, RH)
    if x1 <= x0 or y1 <= y0:
        return
    k = 2
    lay = Image.new("RGBA", ((x1 - x0) * k, (y1 - y0) * k), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay), x0, y0, k)
    lay = lay.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    frame.alpha_composite(lay, (x0, y0))


class DynPath:
    """`path`: a line traced on over time (polyline `pts` or cubic `bezier`), with a glowing head."""

    def __init__(self, e):
        self.e = e
        self.pts = _bezier(*e["bezier"]) if "bezier" in e else [tuple(p) for p in e["pts"]]
        xs, ys = [p[0] for p in self.pts], [p[1] for p in self.pts]
        pad = e.get("width", 12) + 30
        self.box = (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
        self.cols = [_rgba(c) for c in (e.get("colors") or [e.get("color", C["gold"])])]

    def progress(self, t):
        e = self.e
        p = clamp((t - e.get("t", 0)) / e.get("dur", 1.0))
        return ease_out_cubic(p) if e.get("ease", True) else p

    def head_at(self, t):
        """Where the travelling head is at scene time t (used by the follow camera)."""
        part, head = _partial(self.pts, max(self.progress(t), 1e-4))
        return head

    def draw(self, frame, t):
        e = self.e
        p = clamp((t - e.get("t", 0)) / e.get("dur", 1.0))
        if p <= 0:
            return
        part, head = _partial(self.pts, self.progress(t))
        w = e.get("width", 12)

        def fn(d, ox, oy, k):
            P = [((x - ox) * k, (y - oy) * k) for x, y in part]
            n = len(P)
            for i in range(n - 1):
                c = self.cols[min(int(i / max(n - 1, 1) * len(self.cols)), len(self.cols) - 1)]
                d.line([P[i], P[i + 1]], fill=c, width=int(w * k))
                r = w * k / 2
                d.ellipse([P[i][0] - r, P[i][1] - r, P[i][0] + r, P[i][1] + r], fill=c)
            if e.get("head", True) and head:
                hx, hy = (head[0] - ox) * k, (head[1] - oy) * k
                R = e.get("head_r", w * 1.25) * k
                d.ellipse([hx - R, hy - R, hx + R, hy + R], fill=(255, 255, 255, 255), outline=self.cols[-1], width=int(4 * k))

        _overlay_draw(frame, self.box, fn)


class DynChart:
    """`chart`: a white card whose axes draw on, bars grow one by one and a trend line traces their tops."""

    def __init__(self, e):
        self.e = e
        w, h = e.get("w", 900), e.get("h", 700)
        self.card = sprite_box(w, h, 44, "#FFFFFF")
        self.labels = [sprite_text(l, "almarai-xb", 28, color=C["ink"], shadow=False) for l in e.get("labels", [])]
        self.w, self.h = w, h

    def geom(self):
        e = self.e
        cx, cy, w, h = e["x"], e["y"], self.w, self.h
        x0, y0 = cx - w / 2, cy - h / 2
        ax0, ay1 = x0 + 80, y0 + h - 110
        ax1, ay0 = x0 + w - 60, y0 + 90
        return x0, y0, ax0, ax1, ay0, ay1

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        pc = clamp((t - t0) / 0.45)
        place(frame, self.card, e["x"], e["y"] + (1 - ease_out_cubic(pc)) * 120, pc)
        x0, y0, ax0, ax1, ay0, ay1 = self.geom()
        vals = e["bars"]
        n = len(vals)
        pa = clamp((t - t0 - 0.35) / 0.45)
        span = ax1 - ax0 - 30
        bw = span / n * 0.54
        tops = []
        grads = [C["gold"], C["orange"], C["pink"], C["magenta"], C["purple"], C["violet"]]
        bar_start = t0 + 0.75
        line_t = bar_start + n * e.get("stagger", 0.22) + 0.25

        def fn(d, ox, oy, k):
            # axes draw on
            if pa > 0:
                d.line([((ax0 - ox) * k, (ay1 - oy) * k), ((ax0 - ox) * k, (ay1 - (ay1 - ay0) * pa - oy) * k)],
                       fill=rgb("#D9CFE0"), width=5 * k)
                d.line([((ax0 - ox) * k, (ay1 - oy) * k), ((ax0 + (ax1 - ax0) * pa - ox) * k, (ay1 - oy) * k)],
                       fill=rgb("#D9CFE0"), width=5 * k)
                for g in range(1, 4):
                    gy = ay1 - g * (ay1 - ay0) / 4
                    d.line([((ax0 + 6 - ox) * k, (gy - oy) * k), ((ax0 + (ax1 - ax0) * pa - ox) * k, (gy - oy) * k)],
                           fill=rgb("#F0EAF4"), width=2 * k)
            for i, v in enumerate(vals):
                pb = clamp((t - bar_start - i * e.get("stagger", 0.22)) / 0.5)
                bx = ax0 + 30 + i * span / n + (span / n - bw) / 2
                full = (ay1 - ay0 - 40) * v
                tops.append((bx + bw / 2, ay1 - full - 30))
                if pb <= 0:
                    continue
                hh = full * ease_out_back(pb, 1.2)
                c = rgb(grads[i % len(grads)])
                d.rounded_rectangle([(bx - ox) * k, (ay1 - hh - oy) * k, (bx + bw - ox) * k, (ay1 - 3 - oy) * k],
                                    radius=12 * k, fill=c)

        _overlay_draw(frame, (x0, y0, x0 + self.w, y0 + self.h), fn)
        for i, lab in enumerate(self.labels):
            pb = clamp((t - bar_start - i * e.get("stagger", 0.22)) / 0.4)
            if pb > 0:
                place(frame, lab, tops[i][0], ay1 + 52, pb)
        # trend line through the bar tops, traced on
        pl = clamp((t - line_t) / 0.9)
        if pl > 0:
            part, head = _partial(tops, ease_out_cubic(pl))

            def fl(d, ox, oy, k):
                P = [((x - ox) * k, (y - oy) * k) for x, y in part]
                d.line(P, fill=rgb(C["plum"]), width=7 * k, joint="curve")
                for (px, py) in [((x - ox) * k, (y - oy) * k) for x, y in tops[:len(part) - 1]] + ([P[-1]] if pl >= 1 else []):
                    r = 11 * k
                    d.ellipse([px - r, py - r, px + r, py + r], fill="#FFFFFF", outline=rgb(C["plum"]), width=5 * k)
                if head and pl < 1:
                    hx, hy = P[-1]
                    r = 16 * k
                    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=rgb(C["gold"]))

            _overlay_draw(frame, (x0, y0, x0 + self.w, y0 + self.h), fl)


class DynTypewriter:
    """`typewriter`: Arabic text appears word by word with a blinking caret (right-anchored, RTL)."""

    def __init__(self, e):
        self.e = e
        words = e["text"].split()
        self.sprites = [sprite_text(" ".join(words[:i + 1]), e.get("font", "almarai-xb"), e.get("size", 56),
                                    e.get("wght"), e.get("color", "#FFFFFF"), shadow=e.get("shadow", True))
                        for i in range(len(words))]
        self.n = len(words)
        self.pad = 40  # sprite_text padding (final px)

    def times(self):
        return [self.e.get("t", 0) + i * self.e.get("every", 0.16) for i in range(self.n)]

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        k = min(int((t - t0) / e.get("every", 0.16)), self.n - 1)
        spr = self.sprites[k]
        align = e.get("align", "center")
        if align == "right":
            cx = e["x"] - spr.width / 2 + self.pad
        else:
            cx = e["x"]
        place(frame, spr, cx, e["y"])
        # caret on the left end of the text (RTL writing direction)
        if t >= e.get("caret_until", 1e9):   # batch-08: a finished line hands the caret on
            return
        if (int((t - t0) * 3) % 2 == 0) or k < self.n - 1:
            lx = cx - spr.width / 2 + self.pad - 14
            hgt = e.get("size", 56) * 0.95
            col = rgb(e.get("caret", C["gold"]))
            d = ImageDraw.Draw(frame)
            d.rectangle([lx - 3, e["y"] - hgt / 2, lx + 3, e["y"] + hgt / 2], fill=col)


class DynScatter:
    """`scatter`: raw data points / number chips drifting in chaos, then snapping onto a trend line at `snap`."""

    def __init__(self, e):
        self.e = e
        rng = np.random.default_rng(e.get("seed", 3))
        n = e.get("n", 30)
        x0, y0, x1, y1 = e["area"]
        self.home = []
        avoid = e.get("avoid")  # [y_top, y_bottom] band kept clear (e.g. behind the hook text)
        while len(self.home) < n:
            px, py = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if avoid and avoid[0] < py < avoid[1]:
                continue
            self.home.append((px, py))
        self.phase = rng.uniform(0, 2 * math.pi, (n, 2))
        self.speed = rng.uniform(1.2, 2.6, n)
        vals = e.get("values")
        if vals:
            self.sprites = [sprite_chip(vals[i % len(vals)], e.get("size", 30), e.get("color", "#FFFFFF")) for i in range(n)]
        else:
            self.sprites = []
            for i in range(n):
                r = int(rng.uniform(9, 16))
                s_ = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0))
                ImageDraw.Draw(s_).ellipse([r, r, r * 3, r * 3], fill=rgb([C["gold"], C["pink"], "#FFFFFF", C["orange"]][i % 4]))
                self.sprites.append(s_)
        if "line" in e:
            (lx0, ly0), (lx1, ly1) = e["line"]
            order = sorted(range(n), key=lambda i: self.home[i][0])
            self.target = [None] * n
            for rank, i in enumerate(order):
                u = rank / max(n - 1, 1)
                self.target[i] = (lx0 + (lx1 - lx0) * u, ly0 + (ly1 - ly0) * u + rng.uniform(-14, 14))
        else:
            self.target = None

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        a = clamp((t - t0) / 0.3)
        snap = e.get("snap")
        q = 0.0
        if snap is not None and self.target:
            q = ease_out_back(clamp((t - snap - (0 if True else 0)) / 0.8), 1.1) if t > snap else 0.0
        amp = e.get("jitter", 26) * (1 - min(q, 1))
        for i, (hx, hy) in enumerate(self.home):
            ph = self.phase[i]
            jx = math.sin(t * self.speed[i] * 2.2 + ph[0]) * amp
            jy = math.cos(t * self.speed[i] * 1.7 + ph[1]) * amp
            x, y = hx + jx, hy + jy
            if q > 0:
                tx, ty = self.target[i]
                x, y = x + (tx - x) * q, y + (ty - y) * q
            place(frame, self.sprites[i], x, y, a)


class DynBurst:
    """`burst`: ink rays + an expanding ring, fired on an impact (stamp, CTA)."""

    def __init__(self, e):
        self.e = e

    def draw(self, frame, t):
        e = self.e
        p = clamp((t - e.get("t", 0)) / e.get("dur", 0.6))
        if p <= 0 or p >= 1:
            return
        cx, cy = e["x"], e["y"]
        R = e.get("r", 260)
        col = rgb(e.get("color", C["gold"]))
        al = int(255 * (1 - p))

        def fn(d, ox, oy, k):
            rr = R * (0.5 + 0.7 * ease_out_cubic(p))
            d.ellipse([(cx - rr - ox) * k, (cy - rr - oy) * k, (cx + rr - ox) * k, (cy + rr - oy) * k],
                      outline=col[:3] + (al,), width=int(8 * k * (1 - p) + 2))
            for j in range(14):
                ang = j / 14 * 2 * math.pi + 0.2
                r0, r1 = rr * 1.05, rr * (1.18 + 0.25 * p)
                d.line([((cx + r0 * math.cos(ang) - ox) * k, (cy + r0 * math.sin(ang) - oy) * k),
                        ((cx + r1 * math.cos(ang) - ox) * k, (cy + r1 * math.sin(ang) - oy) * k)],
                       fill=col[:3] + (al,), width=int(9 * k))

        _overlay_draw(frame, (cx - R * 1.9, cy - R * 1.9, cx + R * 1.9, cy + R * 1.9), fn)



# ------------------------------------------------------------------ dynamic elements (batch-03)
# A questionnaire that fills itself in (likert rows whose answer dots get
# picked), a reviewer's red pen that draws annotations on (mark), cards that
# fly from a scattered pile into their slots (fly), plus — in Reel below — a
# world-space "dolly" camera for scale reveals, the iris mask reveal, the
# button press and the generic `out` exit.

def _fit_font(text, fname, size, maxw, wght=None):
    while size > 16:
        f = font(fname, size, wght)
        l, t, r, b = f.getbbox(text, **_kw(text))
        if (r - l) / SS <= maxw:
            return f, size
        size -= 1
    return font(fname, size, wght), size


class DynLikert:
    """`likert`: one questionnaire item — statement on the right, five answer dots on the left.
    The row slides in at `t`; each [time, index] in `picks` moves the chosen answer there
    (several picks = an undecided respondent jumping between answers)."""

    def __init__(self, e):
        self.e = e
        w, h = e.get("w", 860), e.get("h", 104)
        self.w, self.h = w, h
        self.gap = e.get("gap", 74)
        self.r = e.get("r", 21)
        ink = e.get("color", C["ink"])
        img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        if e.get("rule", True):
            d.line([(0, (h - 2) * SS), (w * SS, (h - 2) * SS)], fill=rgb(e.get("rule_color", "#E7DDF0")), width=2 * SS)
        maxw = w - 5 * self.gap - 70
        f, _ = _fit_font(e["text"], e.get("font", "almarai-bold"), e.get("size", 30), maxw)
        d.text(((w - 14) * SS, h / 2 * SS), e["text"], font=f, fill=rgb(ink), anchor="rm", **_kw(e["text"]))
        for i in range(5):
            cx, cy = self.dot_x(i) * SS, h / 2 * SS
            r = self.r * SS
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgb(e.get("ring", "#CBB8D9")), width=3 * SS)
        self.base = _finish(img)

    def dot_x(self, i):
        # i = 0 is "strongly agree" (closest to the statement, RTL), 4 the far left
        return 30 + self.r + (4 - i) * self.gap

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        p = ease_out_cubic(clamp((t - t0) / 0.45))
        x0 = e["x"] - self.w / 2 + (1 - p) * 140
        y0 = e["y"] - self.h / 2
        place(frame, self.base, x0 + self.w / 2, e["y"], clamp(p * 1.6))
        picks = [pk for pk in e.get("picks", []) if pk[0] <= t]
        if not picks:
            return
        tp, idx = picks[-1]
        q = clamp((t - tp) / 0.28)
        cx, cy = x0 + self.dot_x(idx), e["y"]
        col = rgb(e.get("fill", C["purple"]))

        def fn(d, ox, oy, k):
            r = self.r * ease_out_back(q, 2.4) * 0.98
            d.ellipse([(cx - r - ox) * k, (cy - r - oy) * k, (cx + r - ox) * k, (cy + r - oy) * k], fill=col)
            ri = self.r * 0.36
            d.ellipse([(cx - ri - ox) * k, (cy - ri - oy) * k, (cx + ri - ox) * k, (cy + ri - oy) * k], fill="#FFFFFF")
            rq = clamp((t - tp) / 0.5)
            if rq < 1:  # ripple
                rr = self.r * (1 + 1.3 * ease_out_cubic(rq))
                d.ellipse([(cx - rr - ox) * k, (cy - rr - oy) * k, (cx + rr - ox) * k, (cy + rr - oy) * k],
                          outline=col[:3] + (int(200 * (1 - rq)),), width=int(4 * k))

        _overlay_draw(frame, (cx - 60, cy - 60, cx + 60, cy + 60), fn)


class DynMark:
    """`mark`: a reviewer's pen stroke drawn on — kind circle / underline / strike / tick / arrow,
    with a hand-made wobble so it reads as ink, not geometry."""

    def __init__(self, e):
        self.e = e
        rng = np.random.default_rng(e.get("seed", 1))
        k = e.get("kind", "circle")
        if k == "circle":
            cx, cy, rx, ry = e["x"], e["y"], e["rx"], e["ry"]
            n = 70
            a0 = math.radians(-60)
            pts = []
            for i in range(n + 1):
                u = i / n
                a = a0 - u * 2 * math.pi * 1.08  # a little past a full turn, like a real pen loop
                wob = 1 + 0.035 * math.sin(u * 9 + 1) + 0.02 * u
                pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
        elif k in ("underline", "strike"):
            x0, x1, y = e["x1"], e["x0"], e["y"]  # drawn right -> left (RTL)
            n = 30
            pts = [(x0 + (x1 - x0) * i / n, y + 3 * math.sin(i * 0.9) + rng.uniform(-1.5, 1.5) + (i / n) * e.get("slope", 6))
                   for i in range(n + 1)]
        elif k == "tick":
            x, y, s = e["x"], e["y"], e.get("s", 40)
            pts = [(x - s * 0.55, y - s * 0.02), (x - s * 0.12, y + s * 0.42), (x + s * 0.7, y - s * 0.62)]
        else:  # arrow: polyline pts, head added at the end
            pts = [tuple(p) for p in e["pts"]]
        self.pts = pts
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        pad = e.get("width", 8) + 50
        self.box = (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)

    def draw(self, frame, t):
        e = self.e
        p = clamp((t - e.get("t", 0)) / e.get("dur", 0.5))
        if p <= 0:
            return
        part, head = _partial(self.pts, ease_out_cubic(p))
        col = _rgba(e.get("color", "#E0245E"))
        w = e.get("width", 8)

        def fn(d, ox, oy, k):
            P = [((x - ox) * k, (y - oy) * k) for x, y in part]
            if len(P) > 1:
                d.line(P, fill=col, width=int(w * k), joint="curve")
            for q in (P[0], P[-1]):
                r = w * k / 2
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
            if e.get("kind") == "arrow" and p >= 1 and len(P) > 1:
                (ax, ay), (bx, by) = P[-2], P[-1]
                ang = math.atan2(by - ay, bx - ax)
                L = 30 * k
                for s_ in (2.6, -2.6):
                    d.line([(bx, by), (bx + L * math.cos(ang + s_), by + L * math.sin(ang + s_))], fill=col, width=int(w * k))

        _overlay_draw(frame, self.box, fn)


def sprite_minicard(text, w=250, h=110, band=None, k=1.0):
    """Small reference card: coloured top band, a title and two grey text lines (k scales it all)."""
    W_, H_ = int(w * k), int(h * k)
    img, m = _round_rect((W_, H_), 18 * k, fill="#FFFFFF", shadow=True)
    d = ImageDraw.Draw(img)
    band = band or C["purple"]
    d.rounded_rectangle([m, m, m + W_ * SS, m + 18 * k * SS], radius=9 * k * SS, fill=rgb(band))
    d.rectangle([m, m + 9 * k * SS, m + W_ * SS, m + 18 * k * SS], fill=rgb(band))
    fn = font("latin", 22 * k) if text.isascii() else font("almarai-xb", 26 * k)
    d.text((m + (w - 18) * k * SS, m + 46 * k * SS), text, font=fn, fill=rgb(C["ink"]), anchor="rm", **_kw(text))
    for j, ww in enumerate([0.82, 0.58]):
        yy = m + (72 + j * 18) * k * SS
        d.rounded_rectangle([m + (w - 18 - (w - 36) * ww) * k * SS, yy, m + (w - 18) * k * SS, yy + 8 * k * SS],
                            radius=4 * k * SS, fill=rgb("#E4DAEC"))
    return _finish(img)


class DynFly:
    """`fly`: mini reference cards start scattered and tilted, then fly one by one into their slots."""

    def __init__(self, e):
        self.e = e
        rng = np.random.default_rng(e.get("seed", 4))
        self.items = []
        for i, it in enumerate(e["items"]):
            spr = sprite_minicard(it["text"], e.get("w", 250), e.get("h", 110), it.get("band"))
            fx, fy = it.get("from") or (rng.uniform(80, 1000), rng.uniform(300, 1500))
            rot = it.get("rot", rng.uniform(-24, 24))
            rots = [spr.rotate(rot * (1 - j / 6), resample=Image.BICUBIC, expand=True) for j in range(7)]
            self.items.append(dict(rots=rots, fx=fx, fy=fy, tx=it["to"][0], ty=it["to"][1],
                                   go=e.get("go", 1.0) + i * e.get("stagger", 0.12)))

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        a = clamp((t - t0) / 0.3)
        for it in self.items:
            q = clamp((t - it["go"]) / e.get("fly", 0.55))
            qq = ease_out_back(q, 1.3)
            if q <= 0:  # waiting in the pile, drifting slightly
                x = it["fx"] + 6 * math.sin(t * 2 + it["fx"])
                y = it["fy"] + 6 * math.cos(t * 1.7 + it["fy"])
            else:
                x = it["fx"] + (it["tx"] - it["fx"]) * qq
                y = it["fy"] + (it["ty"] - it["fy"]) * qq
            spr = it["rots"][min(int(clamp(q) * 6.99), 6)]
            place(frame, spr, x, y, a, 1.0 + 0.12 * math.sin(math.pi * clamp(q)))


class DynSplit:
    """Two states of the same page, with a divider that sweeps across: right of it the page
    as it came back (red marks and queries), left of it the page after the work (ticks and a
    clean rule). The sweep is the whole idea — one page turning into the other.

    Everything is drawn on a 2x layer and downsampled, because kit's fonts are already 2x:
    drawing them straight onto the 1080x1920 frame renders every label at double size.
    batch-04 format: split screen."""

    K = 2

    def __init__(self, e):
        self.e = e
        self.w = e.get("w", 760)
        self.h = e.get("h", 900)
        self.t0 = e.get("t", 0.0)
        self.dur = e.get("dur", 2.4)
        self.before = e.get("before", "قبل")
        self.after = e.get("after", "بعد")
        self._cache = {}

    def _page(self, clean):
        if clean in self._cache:
            return self._cache[clean]
        k = self.K
        w, h = self.w * k, self.h * k
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26 * k, fill="#FFFFFF")
        d.rounded_rectangle([46 * k, 50 * k, w - 46 * k, 96 * k], radius=10 * k,
                            fill=rgb(C["purple"]) if clean else rgb("#D9D2DE"))
        rng = np.random.default_rng(4)
        rows = int((self.h - 190) // 56)
        for i in range(rows):
            yy = (150 + i * 56) * k
            ww = (self.w - 120) * (0.9 if i % 3 else 0.52) * k
            d.rounded_rectangle([w - 60 * k - ww, yy, w - 60 * k, yy + 14 * k],
                                radius=7 * k, fill=rgb("#E4DEEA") if clean else rgb("#DED7E4"))
            if not clean and i % 3 == 1:
                x0 = w - 60 * k - ww * float(rng.uniform(0.8, 0.95))
                x1 = w - 60 * k - ww * float(rng.uniform(0.08, 0.25))
                d.line([(x0, yy + 22 * k), (x1, yy + 26 * k)], fill=rgb("#E03B3B"), width=5 * k)
            if clean and i % 3 == 1:
                cx, cy = 92 * k, yy + 8 * k
                d.line([(cx - 13 * k, cy), (cx - 3 * k, cy + 12 * k), (cx + 17 * k, cy - 13 * k)],
                       fill=rgb(C["green"]) if "green" in C else rgb("#1FAF5A"), width=6 * k)
        if not clean:
            for (cx, cy) in ((100, 260), (108, 540), (96, 806)):
                if cy > self.h - 60:
                    continue
                d.ellipse([(cx - 21) * k, (cy - 21) * k, (cx + 21) * k, (cy + 21) * k],
                          outline=rgb("#E03B3B"), width=4 * k)
                d.text((cx * k, cy * k), "?", font=font("latin", 22), fill=rgb("#E03B3B"),
                       anchor="mm")
        self._cache[clean] = img
        return img

    def draw(self, frame, t):
        if t < self.t0:
            return
        p = clamp((t - self.t0) / self.dur)
        p = p * p * (3 - 2 * p)
        k = self.K
        x, y = self.e.get("x", 540), self.e.get("y", 960)
        padx, padt, padb = 46, 100, 46
        bx0 = int(x - self.w / 2 - padx)
        by0 = int(y - self.h / 2 - padt)
        bw, bh = self.w + 2 * padx, self.h + padt + padb
        lay = Image.new("RGBA", (bw * k, bh * k), (0, 0, 0, 0))
        px, py = padx * k, padt * k

        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [px + 8 * k, py + 18 * k, px + self.w * k + 8 * k, py + self.h * k + 18 * k],
            radius=26 * k, fill=(20, 6, 28, 120))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16 * k)))
        lay.alpha_composite(self._page(False), (px, py))
        cut = int(self.w * k * p)
        if cut > 0:
            lay.alpha_composite(self._page(True).crop((0, 0, cut, self.h * k)), (px, py))
        d = ImageDraw.Draw(lay)
        if 0 < cut < self.w * k:
            dx = px + cut
            d.rectangle([dx - 3 * k, py - 16 * k, dx + 3 * k, py + (self.h + 16) * k],
                        fill=rgb(C["yellow"]))
            cy = py + self.h * k / 2
            d.ellipse([dx - 27 * k, cy - 27 * k, dx + 27 * k, cy + 27 * k], fill=rgb(C["yellow"]))
            d.polygon([(dx - 14 * k, cy), (dx - 3 * k, cy - 10 * k), (dx - 3 * k, cy + 10 * k)],
                      fill=rgb(C["plum"]))
            d.polygon([(dx + 14 * k, cy), (dx + 3 * k, cy - 10 * k), (dx + 3 * k, cy + 10 * k)],
                      fill=rgb(C["plum"]))
        f = font("almarai-xb", 30)
        for txt, lx, show, col in ((self.after, px + 150 * k, p > 0.14, rgb(C["purple"])),
                                   (self.before, px + (self.w - 150) * k, p < 0.92, rgb("#6B5B74"))):
            if not show:
                continue
            b = f.getbbox(txt, direction="rtl", language="ar")
            ww = (b[2] - b[0]) + 54 * k
            d.rounded_rectangle([lx - ww / 2, py - 84 * k, lx + ww / 2, py - 20 * k],
                                radius=32 * k, fill=col)
            d.text((lx, py - 52 * k), txt, font=f, fill="#FFFFFF", anchor="mm",
                   direction="rtl", language="ar")
        frame.alpha_composite(lay.resize((bw, bh), Image.LANCZOS), (max(bx0, 0), max(by0, 0)))


class DynTimer:
    """A ring that drains to empty, with a label inside: the deadline the work is running
    against. Turns from gold to pink in the last quarter. batch-04 format: a countdown
    driving the edit."""

    K = 2

    def __init__(self, e):
        self.e = e
        self.r = e.get("r", 160)
        self.t0 = e.get("t", 0.0)
        self.dur = e.get("dur", 3.0)

    def draw(self, frame, t):
        if t < self.t0:
            return
        p = clamp((t - self.t0) / self.dur)
        k = self.K
        x, y = self.e.get("x", 540), self.e.get("y", 760)
        r = self.r
        pad = 40
        bw = bh = int((r + pad) * 2)
        lay = Image.new("RGBA", (bw * k, bh * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        c = bw * k / 2
        box = [c - r * k, c - r * k, c + r * k, c + r * k]
        d.ellipse(box, fill=(255, 255, 255, 28))
        d.arc(box, 0, 360, fill=(255, 255, 255, 70), width=3 * k)
        sweep = 360 * (1 - p)
        if sweep > 0.5:
            d.arc(box, -90, -90 + sweep,
                  fill=rgb(C["pink"]) if p > 0.74 else rgb(C["yellow"]), width=20 * k)
        txt = self.e.get("text", "")
        if txt:
            d.text((c, c - 18 * k), txt, font=font("kufi", self.e.get("size", 44), 900),
                   fill="#FFFFFF", anchor="mm", direction="rtl", language="ar")
        sub = self.e.get("sub")
        if sub:
            d.text((c, c + 42 * k), sub, font=font("almarai-xb", 24),
                   fill=rgb(C["yellow"]) if p <= 0.74 else rgb(C["pink"]),
                   anchor="mm", direction="rtl", language="ar")
        frame.alpha_composite(lay.resize((bw, bh), Image.LANCZOS),
                              (max(int(x - bw / 2), 0), max(int(y - bh / 2), 0)))


# ------------------------------------------------------------------ batch-04 elements
# phone  — a chat screen that is typed into: letters land in the input field one by one,
#          the message flies up as a bubble, the other side shows "typing…" dots, replies
#          pop in and the chat auto-scrolls; a `contact` bubble carries the WhatsApp CTA.
# proof  — a page of real Arabic text inspected two ways: `loupe` (a magnifier reads the
#          page right to left and leaves corrected words behind it) and `scan` (a beam
#          sweeps down and highlighter strokes mark quoted passages, each getting a
#          source tag).
# snap   — a page whose blocks start crooked and scattered, then snap one by one onto
#          dashed margin guides (formatting to a university's style guide).

def _wrap(text, f, maxw):
    """Greedy RTL word wrap; widths in the font's own (2x) pixels."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and f.getlength(trial, **_kw(trial)) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _mul_alpha(img, a):
    if a >= 0.999:
        return img
    out = img.copy()
    out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    return out


class DynPhone:
    K = 2

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 600), e.get("h", 950)
        k = self.K
        self.f_msg = font("almarai-bold", e.get("msg_size", 29))
        self.f_in = font("almarai-bold", e.get("msg_size", 29))
        self.bez = 18
        self.sw, self.sh = self.w - 2 * self.bez, self.h - 2 * self.bez
        self.head_h, self.in_h = 118, 108
        self.area_h = self.sh - self.head_h - self.in_h
        self.maxw = (self.sw * 0.74 - 44) * k
        self.msgs = []
        for m in e["messages"]:
            m = dict(m)
            if m.get("from") == "me" and m.get("typed", True):
                m["type0"] = m["t"]
                m["show"] = m["t"] + m.get("type_dur", 0.05 * len(m["text"]))
            else:
                m["dots0"] = m["t"]
                m["show"] = m["t"] + m.get("dots", 0.75 if m.get("from") != "me" else 0)
            m["spr"] = self._bubble(m)
            self.msgs.append(m)
        self.frame_img = self._body()

    # ---- static parts
    def _body(self):
        k = self.K
        W, H = self.w * k, self.h * k
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=74 * k, fill=rgb("#17091F"))
        d.rounded_rectangle([3 * k, 3 * k, W - 4 * k, H - 4 * k], radius=72 * k, outline=rgb("#4B2A5C"), width=3 * k)
        b = self.bez * k
        sx1, sy1 = W - b, H - b
        # wallpaper: soft lilac with a faint dot pattern
        wall = linear_gradient((sx1 - b, sy1 - b), ["#F4EEF8", "#EDE3F3"], 90)
        wd = ImageDraw.Draw(wall)
        for j in range(0, wall.height, 44):
            for i in range(0, wall.width, 44):
                cx = i + (22 if (j // 44) % 2 else 0)
                wd.ellipse([cx - 3, j - 3, cx + 3, j + 3], fill=rgb("#DCCBE6"))
        mask = Image.new("L", wall.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, wall.width - 1, wall.height - 1], radius=58 * k, fill=255)
        img.paste(wall, (b, b), mask)
        # header
        hh = self.head_h * k
        head = linear_gradient((sx1 - b, hh), [C["violet"], C["purple"], C["magenta"]], 0)
        hm = Image.new("L", head.size, 0)
        ImageDraw.Draw(hm).rounded_rectangle([0, 0, head.width - 1, hh + 80 * k], radius=58 * k, fill=255)
        img.paste(head, (b, b), hm)
        d = ImageDraw.Draw(img)
        # logo disc on the right (RTL chat header)
        cx, cy, r = sx1 - 74 * k, b + hh / 2 + 8 * k, 38 * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#FFFFFF")
        lg = Image.open(kit.LOGO).convert("RGBA")
        lw = int(r * 1.5)
        lg = lg.resize((lw, int(lw * lg.height / lg.width)), Image.LANCZOS)
        img.alpha_composite(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)))
        title = self.e.get("title", "المنهجية")
        d.text((cx - 56 * k, cy - 14 * k), title, font=font("kufi", 30, 800), fill="#FFFFFF", anchor="rm", **_kw(title))
        sub = self.e.get("status", "متصل الآن")
        d.text((cx - 56 * k, cy + 26 * k), sub, font=font("almarai", 22), fill=rgb("#F3D9FF"), anchor="rm", **_kw(sub))
        # back chevron on the left
        d.line([(b + 52 * k, cy - 16 * k), (b + 36 * k, cy), (b + 52 * k, cy + 16 * k)], fill="#FFFFFF", width=5 * k)
        # notch
        d.rounded_rectangle([W / 2 - 70 * k, b + 10 * k, W / 2 + 70 * k, b + 34 * k], radius=12 * k, fill=rgb("#17091F"))
        return img

    def _bubble(self, m):
        k = self.K
        me = m.get("from") == "me"
        if m.get("kind") == "contact":
            w, h = int(self.sw * 0.78) * k, 214 * k
            img = Image.new("RGBA", (w + 24 * k, h + 24 * k), (0, 0, 0, 0))
            sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([12 * k, 18 * k, w + 12 * k, h + 18 * k], radius=30 * k, fill=(40, 10, 50, 70))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * k)))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([12 * k, 10 * k, w + 12 * k, h + 10 * k], radius=30 * k, fill="#FFFFFF")
            d.rounded_rectangle([12 * k, 10 * k, w + 12 * k, 96 * k], radius=30 * k, fill=rgb(C["green"]))
            d.rectangle([12 * k, 60 * k, w + 12 * k, 96 * k], fill=rgb(C["green"]))
            lab = m.get("label", "راسلنا على واتساب")
            d.text((w - 18 * k, 53 * k), lab, font=font("almarai-xb", 28), fill="#FFFFFF", anchor="rm", **_kw(lab))
            gx, gy, gr = 62 * k, 53 * k, 24 * k
            d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill="#FFFFFF")
            d.text((gx, gy + 2 * k), "☎", font=font("latin", 24), fill=rgb(C["green"]), anchor="mm")
            d.text((w / 2 + 12 * k, 146 * k), kit.CONTACT["whatsapp"], font=font("latin", 38), fill=rgb(C["ink"]), anchor="mm")
            sub = m.get("text", "الاستشارة الأولى مجانية")
            d.text((w / 2 + 12 * k, 192 * k), sub, font=font("almarai-xb", 24), fill=rgb(C["purple"]), anchor="mm", **_kw(sub))
            return img
        lines = _wrap(m["text"], self.f_msg, self.maxw)
        lh = 44 * k
        tw = max(self.f_msg.getlength(l, **_kw(l)) for l in lines)
        w, h = int(tw + 44 * k), int(len(lines) * lh + 34 * k)
        img = Image.new("RGBA", (w + 24 * k, h + 24 * k), (0, 0, 0, 0))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([12 * k, 16 * k, w + 12 * k, h + 16 * k], radius=26 * k, fill=(40, 10, 50, 50))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * k)))
        d = ImageDraw.Draw(img)
        fill = rgb("#D9FDD3") if me else rgb(m.get("bg", "#FFFFFF"))
        d.rounded_rectangle([12 * k, 10 * k, w + 12 * k, h + 10 * k], radius=26 * k, fill=fill)
        ink = rgb(m.get("color", C["ink"]))
        for i, l in enumerate(lines):
            d.text((w - 10 * k, 10 * k + 17 * k + lh * i + lh / 2), l, font=self.f_msg, fill=ink, anchor="rm", **_kw(l))
        if me:   # double tick, bottom-left
            for o in (0, 9):
                x0, y0 = 26 * k + o * k, h - 4 * k
                d.line([(x0, y0 - 6 * k), (x0 + 6 * k, y0), (x0 + 16 * k, y0 - 12 * k)], fill=rgb("#34B7F1"), width=3 * k)
        return img

    def times(self):
        """(time, sfx) pairs: a key click per typed letter, a send swoosh, a pop per reply."""
        out = []
        for m in self.msgs:
            if "type0" in m:
                n = len(m["text"])
                step = (m["show"] - m["type0"]) / max(n, 1)
                out += [(m["type0"] + i * step, "click") for i in range(0, n, 2)]
                out.append((m["show"], "send"))
            else:
                out.append((m["show"], "pop"))
        return out

    # ---- per frame
    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        k = self.K
        p_in = ease_out_cubic(clamp((t - t0) / e.get("in_dur", 0.5)))
        lay = self.frame_img.copy()
        b = self.bez * k
        ax0, ay0 = b, b + self.head_h * k
        aw, ah = self.sw * k, self.area_h * k
        # chat area
        area = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
        gap = 14 * k
        items = []
        for m in self.msgs:
            if t >= m["show"]:
                q = clamp((t - m["show"]) / 0.32)
                items.append((m, m["spr"], q))
            elif "dots0" in m and t >= m["dots0"] and m["show"] > m["dots0"]:
                items.append((m, None, 1.0))
        heights = []
        for m, spr, q in items:
            hh = (spr.height if spr is not None else 74 * k) + gap
            heights.append(hh * (ease_out_cubic(q) if spr is not None else 1))
        total = sum(heights) + 24 * k
        off = max(0.0, total - ah)
        y = 18 * k - off
        for (m, spr, q), hh in zip(items, heights):
            me = m.get("from") == "me"
            if spr is None:   # typing dots bubble on the right
                bw_, bh_ = 128 * k, 64 * k
                bx = aw - 22 * k - bw_
                dd = ImageDraw.Draw(area)
                dd.rounded_rectangle([bx, y, bx + bw_, y + bh_], radius=30 * k, fill="#FFFFFF")
                for i in range(3):
                    ph = (t * 4.2 - i * 0.55)
                    lift = max(0.0, math.sin(ph * math.pi)) * 9 * k
                    cx = bx + bw_ / 2 + (i - 1) * 28 * k
                    cy = y + bh_ / 2 - lift
                    dd.ellipse([cx - 8 * k, cy - 8 * k, cx + 8 * k, cy + 8 * k], fill=rgb("#9A8AA6"))
                y += hh
                continue
            qq = ease_out_back(q, 1.4)
            s_ = _mul_alpha(spr, clamp(q * 2.2))
            if q < 1:
                s_ = s_.resize((max(1, int(spr.width * (0.7 + 0.3 * qq))), max(1, int(spr.height * (0.7 + 0.3 * qq)))), Image.BILINEAR)
            if me:
                bx = 10 * k
                yy = y + (1 - ease_out_cubic(q)) * 70 * k
            else:
                bx = aw - 10 * k - s_.width
                yy = y
            if yy + s_.height > 1 and yy < area.height:
                area.alpha_composite(s_, (int(bx), int(yy)) if yy >= 0 else (int(bx), 0),
                                     (0, int(-yy)) if yy < 0 else (0, 0))
            y += hh
        amask = Image.new("L", (aw, ah), 0)
        ImageDraw.Draw(amask).rectangle([0, 0, aw, ah], fill=255)
        lay.alpha_composite(area, (ax0, ay0))
        # input bar
        d = ImageDraw.Draw(lay)
        iy0 = ay0 + ah
        d.rectangle([ax0, iy0, ax0 + aw, iy0 + self.in_h * k - 1], fill=rgb("#F7F2FA"))
        fx0, fx1 = ax0 + 18 * k, ax0 + aw - 104 * k
        fy0, fy1 = iy0 + 18 * k, iy0 + 18 * k + 70 * k
        d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=35 * k, fill="#FFFFFF", outline=rgb("#E2D6EA"), width=2 * k)
        sx_, sy_ = ax0 + aw - 54 * k, (fy0 + fy1) / 2
        typing = None
        for m in self.msgs:
            if "type0" in m and m["type0"] <= t < m["show"]:
                typing = m
        send_hot = any("type0" in m and 0 <= t - m["show"] < 0.25 for m in self.msgs)
        rr = 38 * k * (0.86 if send_hot else 1)
        d.ellipse([sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr], fill=rgb(C["green"]))
        d.polygon([(sx_ - 15 * k, sy_ - 15 * k), (sx_ + 17 * k, sy_), (sx_ - 15 * k, sy_ + 15 * k), (sx_ - 8 * k, sy_)], fill="#FFFFFF")
        if typing:
            n = len(typing["text"])
            c = int(n * clamp((t - typing["type0"]) / (typing["show"] - typing["type0"])))
            txt = typing["text"][:c]
            # show the tail that fits, RTL: text grows leftwards from the right edge of the field
            maxw = (fx1 - fx0) - 50 * k
            while txt and self.f_in.getlength(txt, **_kw(txt)) > maxw:
                sp = txt.find(" ")
                txt = txt[sp + 1:] if sp >= 0 else txt[1:]
            tx = fx1 - 26 * k
            if txt:
                d.text((tx, (fy0 + fy1) / 2), txt, font=self.f_in, fill=rgb(C["ink"]), anchor="rm", **_kw(txt))
                lw = self.f_in.getlength(txt, **_kw(txt))
            else:
                lw = 0
            if int(t * 3) % 2 == 0:
                cx = tx - lw - 6 * k
                d.rectangle([cx - 2 * k, (fy0 + fy1) / 2 - 20 * k, cx + 2 * k, (fy0 + fy1) / 2 + 20 * k], fill=rgb(C["purple"]))
        else:
            ph = self.e.get("placeholder", "اكتب رسالة")
            d.text((fx1 - 26 * k, (fy0 + fy1) / 2), ph, font=font("almarai", 26), fill=rgb("#A99BB4"), anchor="rm", **_kw(ph))
        # round the screen corners again (area may have painted over them)
        out = lay.resize((self.w, self.h), Image.LANCZOS)
        if p_in < 1:
            out = _mul_alpha(out, p_in)
        x, y_ = e.get("x", 540), e.get("y", 760) + (1 - p_in) * 160
        # soft shadow
        place(frame, self._shadow(), x, y_ + 26, 0.9 * p_in)
        place(frame, out, x, y_)

    def _shadow(self):
        if not hasattr(self, "_sh"):
            pad = 60
            sh = Image.new("RGBA", (self.w + 2 * pad, self.h + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + self.w, pad + self.h], radius=74, fill=(15, 3, 22, 150))
            self._sh = sh.filter(ImageFilter.GaussianBlur(26))
        return self._sh


class DynProof:
    K = 2

    def __init__(self, e):
        self.e = e
        k = self.K
        self.w, self.h = e.get("w", 860), e.get("h", 620)
        self.mode = e.get("mode", "loupe")
        self.f = font("almarai-bold", e.get("size", 38))
        self.lh = e.get("line_h", 92)
        self.top = e.get("pad_top", 96)
        self.lines = e["lines"]
        self.dirty, self.clean, self.boxes = self._pages()
        self.t0, self.dur = e.get("t", 0.0), e.get("dur", 3.0)
        n = len(self.lines)
        # loupe timing: one line per slice of the duration
        self.slice = self.dur / n

    def _line_words(self, words, y, d, errs, mode):
        """Place words right to left; returns their boxes (2x px)."""
        k = self.K
        x = (self.w - 60) * k
        sp = self.f.getlength(" ")
        boxes = []
        for i, w in enumerate(words):
            wl = self.f.getlength(w, **_kw(w))
            x0, x1 = x - wl, x
            boxes.append((x0, x1))
            col = rgb(C["ink"])
            if mode == "dirty" and i in errs:
                col = rgb("#D7263D")
            if mode == "clean" and i in errs:
                col = rgb("#128A43")
            if d is not None:
                if mode == "clean" and i in errs:
                    d.rounded_rectangle([x0 - 8 * k, y - 30 * k, x1 + 8 * k, y + 30 * k], radius=12 * k, fill=rgb("#DDF6E5"))
                d.text((x1, y), w, font=self.f, fill=col, anchor="rm", **_kw(w))
                if mode == "dirty" and i in errs:   # red wavy underline
                    pts, xx = [], x0
                    while xx <= x1:
                        pts.append((xx, y + 30 * k + 5 * k * math.sin((xx - x0) / (6 * k))))
                        xx += 2 * k
                    if len(pts) > 1:
                        d.line(pts, fill=rgb("#D7263D"), width=3 * k)
            x = x0 - sp
        return boxes

    def _pages(self):
        k = self.K
        W, H = self.w * k, self.h * k
        out, boxes = [], []
        for mode in ("dirty", "clean"):
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([0, 0, W - 1, H - 1], radius=28 * k, fill="#FFFFFF")
            # header strip + page fold motif
            d.rounded_rectangle([60 * k, 34 * k, W - 60 * k, 52 * k], radius=9 * k, fill=rgb(C["purple"]))
            d.rounded_rectangle([W - 260 * k, 34 * k, W - 60 * k, 52 * k], radius=9 * k, fill=rgb(C["pink"]))
            bx = []
            for i, ln in enumerate(self.lines):
                y = (self.top + i * self.lh + self.lh / 2) * k
                if self.mode == "loupe":
                    words = (ln["clean"] if mode == "clean" else ln["dirty"]).split()
                    bx.append(self._line_words(words, y, d, set(ln.get("errs", [])), mode))
                else:
                    words = ln["text"].split()
                    bx.append(self._line_words(words, y, d, set(), "plain"))
            out.append(img)
            boxes.append(bx)
        return out[0], out[1], boxes[0]

    def times(self):
        if self.mode == "scan":
            out = [(self.t0, "scan")]
            for i, ln in enumerate(self.lines):
                if ln.get("quote"):
                    out.append((self._line_t(i) + 0.1, "pen"))
            return out
        out = []
        for i, ln in enumerate(self.lines):
            for j in ln.get("errs", []):
                out.append((self._word_t(i, j), "fix"))
        return out

    # loupe x position along line i at local progress u (RTL: right -> left)
    def _loupe_x(self, u):
        return (self.w - 70) - u * (self.w - 140)

    def _word_t(self, i, j):
        x0, x1 = self.boxes[i][j]
        cx = (x0 + x1) / 2 / self.K
        u = ((self.w - 70) - cx) / (self.w - 140)
        return self.t0 + self.slice * (i + clamp(u))

    def _line_t(self, i):
        return self.t0 + self.dur * (self.top + i * self.lh + self.lh / 2) / self.h

    def draw(self, frame, t):
        e = self.e
        k = self.K
        appear = e.get("appear", self.t0 - 0.5)
        if t < appear:
            return
        pa = ease_out_cubic(clamp((t - appear) / 0.45))
        x, y = e.get("x", 540), e.get("y", 760)
        if self.mode == "loupe":
            page = self.dirty.copy()
            if t > self.t0:
                pos = (t - self.t0) / self.slice
                li = int(pos)
                u = pos - li
                m = Image.new("L", page.size, 0)
                md = ImageDraw.Draw(m)
                for i in range(len(self.lines)):
                    y0 = (self.top + i * self.lh) * k
                    y1 = y0 + self.lh * k
                    if i < li:
                        md.rectangle([0, y0, page.width, y1], fill=255)
                    elif i == li and li < len(self.lines):
                        lx = self._loupe_x(clamp(u)) * k
                        md.rectangle([lx, y0, page.width, y1], fill=255)
                page.paste(self.clean, (0, 0), m)
            out = page.resize((self.w, self.h), Image.LANCZOS)
            place(frame, self._shadow(), x, y + 20 + (1 - pa) * 120, 0.85 * pa)
            place(frame, _mul_alpha(out, pa), x, y + (1 - pa) * 120)
            # the loupe
            if self.t0 <= t < self.t0 + self.dur + 0.6:
                pos = clamp((t - self.t0) / self.slice, 0, len(self.lines) - 1e-3)
                li = int(pos)
                u = clamp(pos - li)
                lx = self._loupe_x(u)
                ly = self.top + li * self.lh + self.lh / 2
                if t >= self.t0 + self.dur:   # leaves to the bottom-left
                    q = ease_out_cubic(clamp((t - self.t0 - self.dur) / 0.6))
                    lx -= 300 * q
                    ly += 260 * q
                self._loupe(frame, x - self.w / 2 + lx, y - self.h / 2 + ly, lx, ly)
        else:
            page = self.dirty.copy()
            d = ImageDraw.Draw(page)
            beam_y = self.h * clamp((t - self.t0) / self.dur) if t >= self.t0 else -1
            for i, ln in enumerate(self.lines):
                if not ln.get("quote"):
                    continue
                lt = self._line_t(i)
                q = ease_out_cubic(clamp((t - lt) / 0.45))
                if q <= 0:
                    continue
                bxs = self.boxes[i]
                xr, xl = bxs[0][1] + 10 * k, bxs[-1][0] - 10 * k
                yc = (self.top + i * self.lh + self.lh / 2) * k
                cur = xr - (xr - xl) * q
                hl = Image.new("RGBA", page.size, (0, 0, 0, 0))
                ImageDraw.Draw(hl).rounded_rectangle([cur, yc - 28 * k, xr, yc + 28 * k], radius=10 * k,
                                                     fill=rgb(ln.get("hl", C["yellow"]))[:3] + (110,))
                page = Image.alpha_composite(page, hl)
                # redraw the words above the highlight
                self._line_words(ln["text"].split(), yc, ImageDraw.Draw(page), set(), "plain")
                tag = ln.get("tag")
                tq = clamp((t - lt - 0.5) / 0.3)
                if tag and tq > 0:
                    d2 = ImageDraw.Draw(page)
                    ft = font("almarai-xb", 22)
                    tw = ft.getlength(tag, **_kw(tag)) + 34 * k
                    tx1 = xl - 8 * k
                    tx0 = tx1 - tw
                    if tx0 < 30 * k:      # no room on the left: hang it under the line end
                        tx0, tx1 = 30 * k, 30 * k + tw
                    col = rgb(ln.get("tagc", C["purple"]))
                    d2.rounded_rectangle([tx0, yc - 22 * k, tx1, yc + 22 * k], radius=22 * k, fill=col[:3] + (int(255 * tq),))
                    d2.text(((tx0 + tx1) / 2, yc), tag, font=ft, fill=(255, 255, 255, int(255 * tq)), anchor="mm", **_kw(tag))
            if 0 <= beam_y <= self.h and t < self.t0 + self.dur:
                by = beam_y * k
                glow = Image.new("RGBA", page.size, (0, 0, 0, 0))
                gd = ImageDraw.Draw(glow)
                for j in range(14):
                    a = int(70 * (1 - j / 14))
                    gd.rectangle([0, by - j * 6 * k, page.width, by - (j - 1) * 6 * k], fill=rgb(C["magenta"])[:3] + (a // 2,))
                gd.rectangle([0, by - 3 * k, page.width, by + 3 * k], fill=rgb(C["pink"]))
                gm = Image.new("L", page.size, 0)
                ImageDraw.Draw(gm).rounded_rectangle([0, 0, page.width - 1, page.height - 1], radius=28 * k, fill=255)
                glow.putalpha(Image.fromarray(np.minimum(np.asarray(glow.getchannel("A")), np.asarray(gm))))
                page = Image.alpha_composite(page, glow)
            out = page.resize((self.w, self.h), Image.LANCZOS)
            place(frame, self._shadow(), x, y + 20 + (1 - pa) * 120, 0.85 * pa)
            place(frame, _mul_alpha(out, pa), x, y + (1 - pa) * 120)

    def _loupe(self, frame, fx, fy, lx, ly):
        """Magnifier at frame (fx, fy) showing page point (lx, ly) of the DIRTY page, 1.9x."""
        k = self.K
        r = self.e.get("loupe_r", 120)
        mag = self.e.get("mag", 1.9)
        src_r = r / mag * k
        cx, cy = lx * k, ly * k
        box = (cx - src_r, cy - src_r, cx + src_r, cy + src_r)
        pad = Image.new("RGBA", (int(2 * src_r) + 2, int(2 * src_r) + 2), (255, 255, 255, 255))
        crop = self.dirty.crop(tuple(int(v) for v in box))
        pad.alpha_composite(crop)
        zoom = pad.resize((2 * r * k, 2 * r * k), Image.LANCZOS)
        S2 = 2 * r * k + 120 * k
        lay = Image.new("RGBA", (S2 + 160 * k, S2 + 160 * k), (0, 0, 0, 0))
        c = S2 / 2
        m = Image.new("L", zoom.size, 0)
        ImageDraw.Draw(m).ellipse([0, 0, zoom.width - 1, zoom.height - 1], fill=255)
        d = ImageDraw.Draw(lay)
        # handle toward bottom-left
        ang = math.radians(135)
        hx0, hy0 = c + (r + 6) * k * math.cos(ang), c + (r + 6) * k * math.sin(ang)
        hx1, hy1 = c + (r + 120) * k * math.cos(ang), c + (r + 120) * k * math.sin(ang)
        d.line([(hx0, hy0), (hx1, hy1)], fill=rgb(C["plum"]), width=30 * k)
        d.ellipse([hx1 - 15 * k, hy1 - 15 * k, hx1 + 15 * k, hy1 + 15 * k], fill=rgb(C["plum"]))
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([c - r * k, c - r * k + 14 * k, c + r * k, c + r * k + 14 * k], fill=(20, 4, 30, 110))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * k)))
        lay.paste(zoom, (int(c - r * k), int(c - r * k)), m)
        d = ImageDraw.Draw(lay)
        d.ellipse([c - r * k, c - r * k, c + r * k, c + r * k], outline=rgb(C["yellow"]), width=12 * k)
        d.ellipse([c - (r - 7) * k, c - (r - 7) * k, c + (r - 7) * k, c + (r - 7) * k], outline=rgb(C["orange"]), width=3 * k)
        # glint
        d.arc([c - (r - 22) * k, c - (r - 22) * k, c + (r - 22) * k, c + (r - 22) * k], 200, 245, fill=(255, 255, 255, 170), width=7 * k)
        out = lay.resize((lay.width // k, lay.height // k), Image.LANCZOS)
        place(frame, out, fx + (out.width / 2 - c / k), fy + (out.height / 2 - c / k))

    def _shadow(self):
        if not hasattr(self, "_sh"):
            pad = 60
            sh = Image.new("RGBA", (self.w + 2 * pad, self.h + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + self.w, pad + self.h], radius=28, fill=(15, 3, 22, 120))
            self._sh = sh.filter(ImageFilter.GaussianBlur(24))
        return self._sh


class DynSnap:
    """Blocks of a page start crooked and scattered; dashed margin guides draw on, then each
    block snaps onto its place with a small overshoot. Blocks: {kind: title|para|figure|num,
    y, h, w?, dx, dy, rot, t}."""
    K = 2

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 700), e.get("h", 880)
        self.m = e.get("margin", 70)
        self.blocks = []
        for b in e["blocks"]:
            self.blocks.append((b, self._block(b)))

    def _block(self, b):
        k = self.K
        bw = b.get("w", self.w - 2 * self.m)
        bh = b["h"]
        img = Image.new("RGBA", ((bw + 20) * k, (bh + 20) * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        o = 10 * k
        kind = b["kind"]
        if kind == "title":
            d.rounded_rectangle([o, o, o + bw * k, o + bh * k], radius=14 * k, fill=rgb(C["purple"]))
            txt = b.get("text", "")
            if txt:
                d.text((o + bw * k / 2, o + bh * k / 2), txt, font=font("kufi", b.get("size", 30), 800),
                       fill="#FFFFFF", anchor="mm", **_kw(txt))
        elif kind == "para":
            n = max(1, int((bh + 6) // 30))
            for i in range(n):
                ww = bw * (0.62 if i == n - 1 else 1.0)
                d.rounded_rectangle([o + (bw - ww) * k, o + i * 30 * k, o + bw * k, o + (i * 30 + 14) * k],
                                    radius=7 * k, fill=rgb("#CFC3D8"))
        elif kind == "figure":
            d.rounded_rectangle([o, o, o + bw * k, o + bh * k], radius=16 * k, fill=rgb("#F1E9F6"),
                                outline=rgb("#D8C6E4"), width=2 * k)
            cols = [C["purple"], C["magenta"], C["pink"], C["orange"], C["yellow"]]
            n = 5
            gw = bw / (n * 1.6)
            for i in range(n):
                hh = bh * (0.3 + 0.12 * ((i * 3) % 5))
                x0 = o + (bw * 0.12 + i * gw * 1.5) * k
                d.rounded_rectangle([x0, o + (bh - 18 - hh) * k, x0 + gw * k, o + (bh - 18) * k], radius=6 * k, fill=rgb(cols[i]))
        elif kind == "num":
            d.ellipse([o, o, o + bw * k, o + bh * k], fill=rgb(C["plum"]))
            d.text((o + bw * k / 2, o + bh * k / 2), b.get("text", "1"), font=font("latin", 20), fill="#FFFFFF", anchor="mm")
        return img.resize((img.width // k, img.height // k), Image.LANCZOS)

    def times(self):
        return [(self.e.get("t", 0) + b["t"] + b.get("dur", 0.45) * 0.8, "snap") for b, _ in self.blocks]

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0 - 0.4:
            return
        lt = t - t0
        pa = ease_out_cubic(clamp((lt + 0.4) / 0.4))
        x, y = e.get("x", 540), e.get("y", 760)
        px0, py0 = x - self.w / 2, y - self.h / 2
        k = 2
        # page
        if not hasattr(self, "_page"):
            pg = Image.new("RGBA", (self.w * k + 120, self.h * k + 140), (0, 0, 0, 0))
            sh = Image.new("RGBA", pg.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([60, 80, 60 + self.w * k, 80 + self.h * k], radius=26 * k, fill=(15, 3, 22, 120))
            pg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24 * k)))
            ImageDraw.Draw(pg).rounded_rectangle([60, 60, 60 + self.w * k, 60 + self.h * k], radius=26 * k, fill="#FFFFFF")
            self._page = pg.resize((pg.width // k, pg.height // k), Image.LANCZOS)
        place(frame, _mul_alpha(self._page, pa), x, y + 10 + (1 - pa) * 100)
        # guides: dashed lines drawn on from the corners
        gq = clamp((lt - e.get("guides_t", 0.0)) / 0.6)
        if gq > 0:
            m = self.m
            col = rgb(C["pink"])
            def fn(d, ox, oy, kk):
                L = gq
                segs = [((px0 + m, py0 + 20), (px0 + m, py0 + 20 + (self.h - 40) * L)),
                        ((px0 + self.w - m, py0 + 20), (px0 + self.w - m, py0 + 20 + (self.h - 40) * L)),
                        ((px0 + 20, py0 + m), (px0 + 20 + (self.w - 40) * L, py0 + m)),
                        ((px0 + 20, py0 + self.h - m), (px0 + 20 + (self.w - 40) * L, py0 + self.h - m))]
                for (a, b) in segs:
                    n = int(math.dist(a, b) // 18)
                    for i in range(n):
                        if i % 2:
                            continue
                        u0, u1 = i / max(n, 1), (i + 1) / max(n, 1)
                        p0 = (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0)
                        p1 = (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
                        d.line([((p0[0] - ox) * kk, (p0[1] - oy) * kk), ((p1[0] - ox) * kk, (p1[1] - oy) * kk)],
                               fill=col[:3] + (200,), width=3 * kk)
            _overlay_draw(frame, (px0, py0, px0 + self.w, py0 + self.h), fn)
        for b, spr in self.blocks:
            q = clamp((lt - b["t"]) / b.get("dur", 0.45))
            qq = ease_out_back(q, 2.0) if q > 0 else 0
            bw = b.get("w", self.w - 2 * self.m)
            tx = px0 + self.w - self.m - bw / 2 + b.get("xoff", 0)
            ty = py0 + b["y"] + b["h"] / 2
            cx = tx + b.get("dx", 0) * (1 - qq)
            cy = ty + b.get("dy", 0) * (1 - qq)
            rot = b.get("rot", 0) * (1 - qq)
            s_ = spr.rotate(rot, resample=Image.BICUBIC, expand=True) if abs(rot) > 0.2 else spr
            place(frame, _mul_alpha(s_, pa), cx, cy)
            if 0 < q < 1 and q > 0.6:   # snap flash
                fl = 1 - (q - 0.6) / 0.4
                def fn2(d, ox, oy, kk, cx=cx, cy=cy, bw=bw, bh=b["h"], fl=fl):
                    d.rounded_rectangle([(cx - bw / 2 - 8 - ox) * kk, (cy - bh / 2 - 8 - oy) * kk,
                                         (cx + bw / 2 + 8 - ox) * kk, (cy + bh / 2 + 8 - oy) * kk],
                                        radius=14 * kk, outline=rgb(C["yellow"])[:3] + (int(255 * fl),), width=4 * kk)
                _overlay_draw(frame, (cx - bw / 2 - 20, cy - b["h"] / 2 - 20, cx + bw / 2 + 20, cy + b["h"] / 2 + 20), fn2)


class DynOrbit:
    """batch-04 `orbit`: decorative imagery for the lower third that Meta's safe zone keeps
    free of words — broken ring-gradient arcs and a satellite dot turning slowly, so the
    bottom of the frame keeps moving without carrying text. May bleed off the frame."""

    def __init__(self, e):
        self.e = e
        r = e.get("r", 300)
        size = int(2 * r + 40)
        k = 2
        img = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
        m = Image.new("L", img.size, 0)
        d = ImageDraw.Draw(m)
        c = size * k / 2
        a = e.get("alpha", 120)
        for rr, w, segs in ((r, e.get("width", 26), [(10, 120), (150, 250), (275, 335)]),
                            (r * 0.72, 8, [(40, 200), (230, 350)])):
            for a0, a1 in segs:
                d.arc([c - rr * k, c - rr * k, c + rr * k, c + rr * k], a0, a1, fill=a, width=int(w * k))
        img.paste(linear_gradient(img.size, RING, 45), (0, 0), m)
        dd = ImageDraw.Draw(img)
        sr = 14 * k
        dd.ellipse([c + r * k - sr, c - sr, c + r * k + sr, c + sr], fill=rgb(C["yellow"])[:3] + (min(255, a + 80),))
        self.spr = img.resize((size, size), Image.LANCZOS)

    def times(self):
        return []

    def draw(self, frame, t):
        e = self.e
        al = clamp((t - e.get("t", 0)) / 0.5)
        if al <= 0:
            return
        ang = e.get("a0", 0) + t * e.get("spin", 14)
        spr = self.spr.rotate(ang, resample=Image.BILINEAR)
        place(frame, spr, e["x"], e["y"], al)


# ------------------------------------------------------------------ batch-05 elements
# hourglass — a glass that is really running: sand drains from the top bulb as a curved
#             surface, a thin stream with falling grains, a mound that grows below, and
#             a `flips` list that turns the whole glass over (sand restarts) with a shake.
# checklist — a clipboard sheet under time pressure: rows wait as hollow boxes that throb
#             pink while time runs, then each one is ticked — the box fills, the tick is
#             drawn on, a highlighter swipes the row right to left and the progress bar
#             at the foot of the sheet advances. A `cta` row turns WhatsApp-green and
#             carries the number: the CTA lands *inside* the checklist.
# morph     — one line of text dissolves into particles that travel (in RTL order) to
#             another place and re-form as a different line: Arabic → English across a
#             split-screen seam. Particles are sampled from the real glyph masks.
# deck      — a presentation deck: a stack of 16:9 slides where each slide is turned
#             over on its vertical axis to reveal the next, with stacked edges behind and
#             progress dots below. Slide kinds: title, bars, bullets, cta.

def _mask_points(spr, step=3, thr=120):
    a = np.asarray(spr.getchannel("A"))
    ys, xs = np.nonzero(a[::step, ::step] > thr)
    return np.stack([xs * step - spr.width / 2, ys * step - spr.height / 2], axis=1).astype(np.float32)


class DynHourglass:
    K = 2

    def __init__(self, e):
        self.e = e
        self.h = e.get("h", 380)
        self.w = self.h * 0.62
        self.t0 = e.get("t", 0.0)
        self.run = e.get("run", 8.0)          # seconds for the top bulb to empty
        self.flips = sorted(e.get("flips", []))
        self.alpha = e.get("alpha", 1.0)

    def times(self):
        return [(f, "flip") for f in self.flips] + [(self.t0 + 0.05, "sand")]

    def _state(self, t):
        """(fill fraction of the top bulb 0..1, rotation degrees)."""
        start, rot = self.t0, 0.0
        if self.flips and t < self.flips[0]:
            return 0.0, 0.0          # before the first turn, the sand sits in the bottom bulb
        for f in self.flips:
            if t >= f + 0.45:
                start = f + 0.45
            elif t >= f:
                q = (t - f) / 0.45
                q = q * q * (3 - 2 * q)
                return None, 180 * q
        el = max(0.0, t - start)
        return clamp(1 - el / self.run), rot

    def _glass(self, fill, k):
        W, H = int(self.w + 60), int(self.h + 40)
        lay = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx = W * k / 2
        top, bot = 30 * k, (H - 30) * k
        mid = (top + bot) / 2
        hw = self.w * k / 2 - 14 * k
        neck = 9 * k

        def outline(y):          # half width of the glass at height y
            u = abs(y - mid) / (mid - top)
            return neck + (hw - neck) * (math.sin(u * math.pi / 2) ** 0.8)

        ys = np.linspace(top, bot, 80)
        left = [(cx - outline(y), y) for y in ys]
        right = [(cx + outline(y), y) for y in ys[::-1]]
        d.polygon(left + right, fill=(255, 255, 255, 46))
        sand = rgb(C["yellow"])
        sand2 = rgb(C["orange"])
        if fill is not None:
            # top bulb sand: from level down to the neck
            lvl = mid - (mid - top - 10 * k) * fill
            if fill > 0.01:
                ys2 = np.linspace(lvl, mid - 4 * k, 40)
                pts = [(cx - outline(y) + 6 * k, y) for y in ys2] + [(cx + outline(y) - 6 * k, y) for y in ys2[::-1]]
                d.polygon(pts, fill=sand)
                # dip in the surface over the neck
                d.ellipse([cx - 22 * k, lvl - 6 * k, cx + 22 * k, lvl + 10 * k], fill=(255, 255, 255, 46))
            # bottom mound grows with what has fallen
            got = 1 - fill
            mh = (bot - mid - 18 * k) * (0.15 + 0.85 * got) if got > 0.002 else 0
            if mh > 0:
                ys3 = np.linspace(bot - 8 * k - mh * 0.55, bot - 8 * k, 30)
                pts = [(cx - outline(y) + 6 * k, y) for y in ys3] + [(cx + outline(y) - 6 * k, y) for y in ys3[::-1]]
                d.polygon(pts, fill=sand2)
                d.polygon([(cx - outline(ys3[0]) + 6 * k, ys3[0]), (cx, ys3[0] - mh * 0.45),
                           (cx + outline(ys3[0]) - 6 * k, ys3[0])], fill=sand2)
            if 0.003 < fill < 0.999:
                d.line([(cx, mid - 4 * k), (cx, bot - 8 * k - mh)], fill=sand, width=4 * k)
        # glass rims and caps
        d.line(left, fill=(255, 255, 255, 200), width=4 * k)
        d.line(right, fill=(255, 255, 255, 200), width=4 * k)
        for yy in (top - 4 * k, bot + 4 * k):
            d.rounded_rectangle([cx - hw - 26 * k, yy - 14 * k, cx + hw + 26 * k, yy + 14 * k],
                                radius=10 * k, fill=rgb(C["purple"]))
            d.rounded_rectangle([cx - hw - 26 * k, yy - 14 * k, cx + hw + 26 * k, yy - 4 * k],
                                radius=6 * k, fill=rgb(C["pink"]))
        # highlight
        d.line([(cx - hw * 0.55, top + 40 * k), (cx - hw * 0.35, mid - 60 * k)], fill=(255, 255, 255, 120), width=6 * k)
        return lay

    def draw(self, frame, t):
        if t < self.e.get("appear", self.t0):
            return
        fill, rot = self._state(t)
        k = self.K
        if fill is None:   # mid-flip: show the emptied state turning
            lay = self._glass(0.0, k).rotate(-rot, resample=Image.BICUBIC, expand=True)
        else:
            lay = self._glass(fill, k)
            # falling grains along the stream
            if 0.003 < fill < 0.999:
                d = ImageDraw.Draw(lay)
                cx = lay.width / 2
                mid = lay.height / 2
                rng = np.random.default_rng(int(t * 30))
                for _ in range(10):
                    gy = mid + rng.uniform(0, self.h * 0.42) * k
                    gx = cx + rng.uniform(-6, 6) * k
                    d.ellipse([gx - 3 * k, gy - 3 * k, gx + 3 * k, gy + 3 * k], fill=rgb(C["yellow"]))
        img = lay.resize((lay.width // k, lay.height // k), Image.LANCZOS)
        place(frame, img, self.e.get("x", 540), self.e.get("y", 960), self.alpha)


class DynChecklist:
    K = 2

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 860), e.get("h", 820)
        self.t0 = e.get("t", 0.0)
        self.rows = e["rows"]
        self.title = e.get("title", "")
        self.row_h = e.get("row_h", 118)
        self.top = e.get("first", 190)
        self.size = e.get("size", 34)
        self._base = None

    def times(self):
        out = []
        for r in self.rows:
            out.append((self.t0 + r["t"], "ding" if r.get("cta") else "tick"))
            out.append((self.t0 + r["t"] + 0.05, "pen"))
        return out

    def _sheet(self):
        if self._base is not None:
            return self._base
        k = self.K
        w, h = self.w * k, self.h * k
        img = Image.new("RGBA", (w, h + 60 * k), (0, 0, 0, 0))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([10 * k, 70 * k, w - 10 * k, h + 50 * k], radius=34 * k, fill=(20, 6, 28, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 40 * k, w - 1, h + 40 * k - 1], radius=34 * k, fill="#FFFFFF")
        # clipboard clip
        d.rounded_rectangle([w / 2 - 120 * k, 0, w / 2 + 120 * k, 84 * k], radius=24 * k, fill=rgb(C["plum"]))
        d.ellipse([w / 2 - 20 * k, 18 * k, w / 2 + 20 * k, 58 * k], fill="#FFFFFF")
        # header
        d.text((w - 60 * k, 140 * k), self.title, font=font("kufi", 52, 900), fill=rgb(C["plum"]),
               anchor="rm", direction="rtl", language="ar")
        d.line([(60 * k, 186 * k), (w - 60 * k, 186 * k)], fill=rgb("#E7E0EC"), width=3 * k)
        self._base = img
        return img

    def draw(self, frame, t):
        lt = t - self.t0
        if lt < 0:
            return
        k = self.K
        lay = self._sheet().copy()
        d = ImageDraw.Draw(lay)
        w = self.w * k
        f = font("almarai-xb", self.size)
        done = 0
        for i, r in enumerate(self.rows):
            y = (40 + self.top + 30 + i * self.row_h) * k
            appear = r.get("appear", 0.15 + i * 0.12)
            if lt < appear:
                continue
            a = clamp((lt - appear) / 0.3)
            p = lt - r["t"]
            ticked = p >= 0
            bx = w - 92 * k
            cta = r.get("cta")
            if ticked:
                done += 1
                q = clamp(p / 0.35)
                # highlighter swipe right → left
                hl = rgb("#DDF5E6") if cta else rgb("#FFF0B8")
                if cta:
                    hl = rgb(C["green"])
                x1 = w - 52 * k
                x0 = x1 - (w - 104 * k) * ease_out_cubic(q)
                d.rounded_rectangle([x0, y - 44 * k, x1, y + 44 * k], radius=22 * k, fill=hl)
            # box
            col_wait = rgb(C["pink"]) if (not ticked and lt > appear + 0.6 and int(lt * 4) % 2 == 0) else rgb("#C9BED2")
            if ticked:
                d.rounded_rectangle([bx - 26 * k, y - 26 * k, bx + 26 * k, y + 26 * k], radius=10 * k,
                                    fill="#FFFFFF" if cta else rgb(C["purple"]))
                q = clamp(p / 0.3)
                pts = [(bx - 14 * k, y + 1 * k), (bx - 4 * k, y + 12 * k), (bx + 16 * k, y - 13 * k)]
                seg = _partial(pts, q)[0] if q < 1 else pts
                if len(seg) >= 2:
                    d.line(seg, fill=rgb(C["green"]) if cta else "#FFFFFF", width=7 * k, joint="curve")
            else:
                d.rounded_rectangle([bx - 26 * k, y - 26 * k, bx + 26 * k, y + 26 * k], radius=10 * k,
                                    outline=col_wait, width=5 * k)
            txt = r["text"]
            col = rgb(C["ink"]) if ticked else rgb("#8E8398")
            if cta and ticked:
                col = (255, 255, 255, 255)
            fx = font("latin", self.size) if r.get("latin") else f
            kw = {} if r.get("latin") else {"direction": "rtl", "language": "ar"}
            tl = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            ImageDraw.Draw(tl).text((bx - 56 * k, y), txt, font=fx, fill=col[:3] + (int(255 * a),),
                                    anchor="rm", **kw)
            lay.alpha_composite(tl)
        # progress bar at the foot
        n = len(self.rows)
        py = (40 + self.h - 64) * k
        d.rounded_rectangle([60 * k, py - 10 * k, w - 60 * k, py + 10 * k], radius=10 * k, fill=rgb("#EEE8F2"))
        target = done / n
        # ease the bar toward the target over the last tick
        last = max([r["t"] for r in self.rows if lt >= r["t"]], default=None)
        if last is not None:
            prev = (done - 1) / n
            target = prev + (target - prev) * ease_out_cubic(clamp((lt - last) / 0.5))
        if target > 0:
            x1 = w - 60 * k
            x0 = x1 - (w - 120 * k) * target
            grad = linear_gradient((max(2, int(x1 - x0)), 20 * k), RING, 0)
            m = Image.new("L", grad.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, grad.width - 1, grad.height - 1], radius=10 * k, fill=255)
            lay.paste(grad, (int(x0), int(py - 10 * k)), m)
        img = lay.resize((lay.width // k, lay.height // k), Image.LANCZOS)
        al = ease_out_cubic(clamp(lt / 0.35))
        place(frame, img, self.e.get("x", 540), self.e.get("y", 960) + (1 - al) * 80, al)


class DynMorph:
    def __init__(self, e):
        self.e = e
        tf = e.get("to_font", "latin")
        self.src = sprite_text(e["src"], e.get("font", "kufi"), e.get("size", 46), e.get("wght", 900),
                               e.get("color", "#FFFFFF"), shadow=False)
        self.dst = sprite_text(e["dst"], tf, e.get("to_size", e.get("size", 46)), e.get("to_wght"),
                               e.get("to_color", e.get("color", "#FFFFFF")), shadow=False)
        self.t0 = e.get("t", 0.0)            # source shown from `appear`; dissolves at t
        self.go = e.get("go", 1.1)           # travel time
        A, B = _mask_points(self.src), _mask_points(self.dst)
        n = min(e.get("n", 900), max(len(A), len(B)))
        rng = np.random.default_rng(e.get("seed", 3))
        self.A = A[rng.integers(0, len(A), n)] + [e["x"], e["y"]]
        self.B = B[rng.integers(0, len(B), n)] + [e.get("x2", e["x"]), e["y2"]]
        # RTL: the rightmost grains leave first
        order = 1 - (self.A[:, 0] - self.A[:, 0].min()) / max(1, np.ptp(self.A[:, 0]))
        self.delay = order * 0.45 + rng.uniform(0, 0.12, n)
        self.bend = rng.uniform(-160, 160, n).astype(np.float32)
        cols = np.array([rgb(c)[:3] for c in RING], dtype=np.uint8)
        self.col = cols[rng.integers(0, len(cols), n)]

    def times(self):
        return [(self.t0, "morph"), (self.t0 + self.go + 0.5, "fix")]

    def draw(self, frame, t):
        e = self.e
        if t < e.get("appear", 0.0):
            return
        lt = t - self.t0
        if lt < 0:
            a = clamp((t - e.get("appear", 0.0)) / 0.3)
            place(frame, self.src, e["x"], e["y"], a)
            return
        span = self.go + 0.57
        if lt < 0.25:
            place(frame, self.src, e["x"], e["y"], 1 - lt / 0.25)
        if lt > span - 0.05:
            place(frame, self.dst, e.get("x2", e["x"]), e["y2"], clamp((lt - span + 0.05) / 0.3))
            if lt > span + 0.3:
                return
        u = np.clip((lt - self.delay) / self.go, 0, 1)
        u = u * u * (3 - 2 * u)
        P = self.A + (self.B - self.A) * u[:, None]
        P[:, 0] += self.bend * np.sin(np.pi * u)
        fade = 1.0 if lt < span else max(0.0, 1 - (lt - span) / 0.3)
        xs = P[:, 0].astype(int)
        ys = P[:, 1].astype(int)
        ok = (xs > 1) & (xs < RW - 3) & (ys > 1) & (ys < RH - 3)
        xs, ys, cl = xs[ok], ys[ok], self.col[ok]
        x0, x1 = max(xs.min() - 2, 0) if len(xs) else 0, min(xs.max() + 4, RW) if len(xs) else 1
        y0, y1 = max(ys.min() - 2, 0) if len(ys) else 0, min(ys.max() + 4, RH) if len(ys) else 1
        if len(xs) == 0:
            return
        buf = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        for dx in range(3):
            for dy in range(3):
                buf[ys - y0 + dy, xs - x0 + dx, :3] = cl
                buf[ys - y0 + dy, xs - x0 + dx, 3] = int(235 * fade)
        frame.alpha_composite(Image.fromarray(buf, "RGBA"), (int(x0), int(y0)))


class DynDeck:
    K = 2

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 840), e.get("h", 472)
        self.t0 = e.get("t", 0.0)
        self.slides = e["slides"]
        self.flips = e.get("flips", [1.5 + 1.5 * i for i in range(len(self.slides) - 1)])
        self._spr = [self._slide(s) for s in self.slides]
        self._edge = sprite_box(self.w, self.h, 28, "#FFFFFF", shadow=True)

    def times(self):
        return [(self.t0 + f, "flick") for f in self.flips] + [(self.t0 + 0.05, "whoosh")]

    def _slide(self, s):
        k = self.K
        w, h = self.w * k, self.h * k
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        kind = s.get("kind", "title")
        if kind == "cta":
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=28 * k, fill=rgb(C["green"]))
        else:
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=28 * k, fill="#FFFFFF")
        ar = {"direction": "rtl", "language": "ar"}
        if kind == "title":
            g = linear_gradient((w, int(h * 0.5)), [C["purple"], C["plum"]], 0)
            m = Image.new("L", g.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, g.height + 40 * k], radius=28 * k, fill=255)
            img.paste(g, (0, 0), m)
            d.text((w / 2, h * 0.25), s["text"], font=font("kufi", 56, 900), fill="#FFFFFF", anchor="mm", **ar)
            d.text((w / 2, h * 0.64), s.get("sub", ""), font=font("almarai-xb", 38), fill=rgb(C["plum"]), anchor="mm", **ar)
            for i, c in enumerate(RING):
                d.rounded_rectangle([w / 2 - 150 * k + i * 62 * k, h * 0.8, w / 2 - 102 * k + i * 62 * k, h * 0.8 + 12 * k],
                                    radius=6 * k, fill=rgb(c))
        elif kind == "bars":
            d.text((w - 50 * k, 60 * k), s["text"], font=font("kufi", 46, 900), fill=rgb(C["plum"]), anchor="rm", **ar)
            base = h - 60 * k
            vals = s.get("bars", [0.45, 0.7, 0.55, 0.9])
            bw = (w - 200 * k) / len(vals)
            for i, v in enumerate(vals):
                x0 = 100 * k + i * bw + bw * 0.18
                d.rounded_rectangle([x0, base - (h - 190 * k) * v, x0 + bw * 0.64, base], radius=10 * k,
                                    fill=rgb(RING[i % len(RING)]))
            d.line([(80 * k, base), (w - 80 * k, base)], fill=rgb("#CFC6D8"), width=4 * k)
        elif kind == "bullets":
            d.text((w - 50 * k, 70 * k), s["text"], font=font("kufi", 46, 900), fill=rgb(C["plum"]), anchor="rm", **ar)
            for i, b in enumerate(s.get("items", [])):
                yy = 170 * k + i * 96 * k
                d.ellipse([w - 76 * k, yy - 13 * k, w - 50 * k, yy + 13 * k], fill=rgb(RING[i * 2 % 5]))
                d.text((w - 100 * k, yy), b, font=font("almarai-xb", 38), fill=rgb(C["ink"]), anchor="rm", **ar)
        elif kind == "cta":
            d.text((w / 2, h * 0.24), s["text"], font=font("kufi", 54, 900), fill="#FFFFFF", anchor="mm", **ar)
            d.rounded_rectangle([w / 2 - 300 * k, h * 0.42, w / 2 + 300 * k, h * 0.42 + 104 * k], radius=52 * k, fill="#FFFFFF")
            d.text((w / 2, h * 0.42 + 54 * k), kit.CONTACT["whatsapp"], font=font("latin", 46), fill=rgb(C["green"]), anchor="mm")
            d.text((w / 2, h * 0.84), s.get("sub", ""), font=font("almarai-xb", 38), fill="#FFFFFF", anchor="mm", **ar)
        sh = Image.new("RGBA", (w + 80 * k, h + 80 * k), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([40 * k, 56 * k, w + 40 * k, h + 56 * k], radius=28 * k, fill=(20, 6, 28, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(16 * k))
        sh.alpha_composite(img, (40 * k, 40 * k))
        return sh.resize((sh.width // k, sh.height // k), Image.LANCZOS)

    def draw(self, frame, t):
        lt = t - self.t0
        if lt < 0:
            return
        x, y = self.e.get("x", 540), self.e.get("y", 800)
        al = ease_out_cubic(clamp(lt / 0.4))
        dy = (1 - al) * 120
        # current slide index and flip progress
        idx, q = 0, None
        for i, f in enumerate(self.flips):
            if lt >= f + 0.5:
                idx = i + 1
            elif lt >= f:
                idx, q = i, (lt - f) / 0.5
                break
        left = len(self.slides) - 1 - idx
        for j in range(min(left, 3), 0, -1):       # stacked edges behind
            place(frame, self._edge, x + 14 * j, y + dy - 16 * j, al * (0.8 - 0.18 * j), 1 - 0.015 * j)
        if q is None:
            place(frame, self._spr[idx], x, y + dy, al)
        else:
            qq = q * q * (3 - 2 * q)
            if qq < 0.5:
                place(frame, self._spr[idx], x, y + dy, al, 1.0 + 0.04 * qq, max(math.cos(qq * math.pi), 0.02))
            else:
                place(frame, self._spr[idx + 1], x, y + dy, al, 1.0 + 0.04 * (1 - qq), max(-math.cos(qq * math.pi), 0.02))
        # progress dots
        n = len(self.slides)
        cur = idx + (1 if (q is not None and q > 0.5) else 0)
        dot = self.e.get("dots_y", y + self.h / 2 + 70)
        lay = Image.new("RGBA", (n * 44 * 2, 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for i in range(n):
            cx = lay.width - 22 - i * 44 * 2 // 2 * 1
            cx = lay.width / 2 + (n - 1) * 22 - i * 44
            c = rgb(C["yellow"]) if i == cur else (255, 255, 255, 110) if self.e.get("dark", True) else rgb("#CFC6D8")
            r = 11 if i == cur else 8
            d.ellipse([cx - r, 20 - r, cx + r, 20 + r], fill=c)
        place(frame, lay, x, dot + dy, al)


# ------------------------------------------------------------------ batch-06 elements
# book — a real 3-D object: a bound thesis projected in perspective (yaw, pitch, scale and
#        position keyframed), its page block thickening chapter by chapter while coloured
#        index bands appear on the fore-edge, the cover crossfading from a blank board to a
#        typeset title, and a back cover that carries the CTA when the book is spun round.
# flap — a split-flap (airport departures board) cell: each change folds the top half down
#        over a few scrambled values before it lands, with a clack per fold. Rows of these
#        make a departures board; single digits make a flip-clock countdown.

def _persp_coeffs(dst, src):
    """PIL PERSPECTIVE coefficients mapping output points dst -> input points src."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, dtype=float), np.array(B, dtype=float)).tolist()


def _keys_at(keys, t):
    """Smoothstep between keyframes [[t, v1, v2, ...], ...]."""
    if t <= keys[0][0]:
        return list(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(b[0] - a[0], 1e-6)
            u = u * u * (3 - 2 * u)
            return [x + (y - x) * u for x, y in zip(a[1:], b[1:])]
    return list(keys[-1][1:])


class DynBook:
    K = 2
    D = 2300.0     # camera distance (px): enough perspective to read as an object, not a card

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 460), e.get("h", 640)
        self.t0 = e.get("t", 0.0)
        self.keys = e.get("keys", [[0, 20, -10, 1.0, 0, 0]])
        self.thick = e.get("thick", [[0, 16]])
        self.bands = e.get("bands", [])           # [[t, colour], ...] one per chapter
        self.covers = e.get("covers", [[0, "title"]])
        k = self.K
        W, H = self.w * k, self.h * k
        self.tex = {"blank": self._blank(W, H), "title": self._title(W, H), "back": self._back(W, H)}

    # --- textures --------------------------------------------------------------
    def _board(self, W, H, cols):
        img = linear_gradient((W, H), cols, 110)
        d = ImageDraw.Draw(img)
        k = self.K
        d.rectangle([W - 26 * k, 0, W, H], fill=(0, 0, 0, 60))         # hinge groove by the spine
        return img, d

    def _blank(self, W, H):
        k = self.K
        img, d = self._board(W, H, ["#FFFFFF", "#ECE6F0"])
        for i in range(5):
            y = H * 0.3 + i * 46 * k
            ww = W * (0.62 if i % 2 else 0.5)
            d.rounded_rectangle([W / 2 - ww / 2, y, W / 2 + ww / 2, y + 16 * k], radius=8 * k, fill=(200, 190, 210, 150))
        d.text((W / 2, H * 0.72), "؟", font=font("kufi", 150, 900), fill=(150, 39, 196, 70), anchor="mm",
               direction="rtl", language="ar")
        return img

    def _title(self, W, H):
        k = self.K
        e = self.e
        img, d = self._board(W, H, [C["night"], C["plum"], "#5E1F78"])
        gold = rgb(C["gold"])
        d.rectangle([22 * k, 22 * k, W - 48 * k, H - 22 * k], outline=gold, width=3 * k)
        d.rectangle([32 * k, 32 * k, W - 58 * k, H - 32 * k], outline=gold[:3] + (120,), width=1 * k)
        ar = {"direction": "rtl", "language": "ar"}
        cx = (W - 26 * k) / 2
        d.text((cx, 96 * k), e.get("degree", "رسالة ماجستير"), font=font("almarai-xb", 26), fill=gold, anchor="mm", **ar)
        lines = e.get("title_lines", ["عنوان مبتكر", "يناسب تخصصك"])
        for i, ln in enumerate(lines):
            d.text((cx, H * 0.36 + i * 70 * k), ln, font=font("kufi", 44, 900), fill="#FFFFFF", anchor="mm", **ar)
        y = H * 0.36 + len(lines) * 70 * k + 6 * k
        for i, c in enumerate(RING):
            d.rounded_rectangle([cx - 140 * k + i * 58 * k, y, cx - 96 * k + i * 58 * k, y + 10 * k], radius=5 * k, fill=rgb(c))
        r = 58 * k
        ey = H * 0.78
        d.ellipse([cx - r, ey - r, cx + r, ey + r], outline=gold, width=4 * k)
        d.ellipse([cx - r + 14 * k, ey - r + 14 * k, cx + r - 14 * k, ey + r - 14 * k], outline=gold[:3] + (150,), width=2 * k)
        # mortarboard in the seal
        mw = 40 * k
        d.polygon([(cx - mw, ey - 8 * k), (cx, ey - 26 * k), (cx + mw, ey - 8 * k), (cx, ey + 10 * k)], fill=gold)
        d.rectangle([cx - 22 * k, ey + 2 * k, cx + 22 * k, ey + 22 * k], fill=gold)
        d.line([(cx + mw - 6 * k, ey - 8 * k), (cx + mw - 6 * k, ey + 22 * k)], fill=gold, width=3 * k)
        d.text((cx, H - 70 * k), e.get("foot", "من العنوان حتى المناقشة"), font=font("almarai-xb", 22),
               fill=(255, 255, 255, 190), anchor="mm", **ar)
        return img

    def _back(self, W, H):
        k = self.K
        e = self.e
        img = linear_gradient((W, H), [C["plum"], C["night"]], 70)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 26 * k, H], fill=(0, 0, 0, 60))
        ar = {"direction": "rtl", "language": "ar"}
        cx = (W + 26 * k) / 2
        bk = e.get("back", {})
        d.text((cx, 110 * k), bk.get("text", "ابدأ رسالتك"), font=font("kufi", 46, 900), fill="#FFFFFF", anchor="mm", **ar)
        d.text((cx, 172 * k), bk.get("text2", "من العنوان حتى المناقشة"), font=font("almarai-xb", 28), fill=rgb(C["gold"]), anchor="mm", **ar)
        # WhatsApp panel
        py = H * 0.47
        d.rounded_rectangle([46 * k, py - 76 * k, W - 20 * k, py + 76 * k], radius=34 * k, fill=rgb(C["green"]))
        d.text((cx, py - 30 * k), "واتساب", font=font("almarai-xb", 30), fill="#FFFFFF", anchor="mm", **ar)
        d.text((cx, py + 26 * k), kit.CONTACT["whatsapp"], font=font("latin", 36), fill="#FFFFFF", anchor="mm")
        d.text((cx, H * 0.66), bk.get("sub", "استشارتك الأولى مجانية"), font=font("kufi", 32, 800), fill="#FFFFFF", anchor="mm", **ar)
        # barcode — it is the back of a book
        bx, by = cx - 110 * k, H - 150 * k
        rng = np.random.default_rng(3)
        d.rectangle([bx - 14 * k, by - 14 * k, bx + 234 * k, by + 96 * k], fill="#FFFFFF")
        x = bx
        while x < bx + 220 * k:
            wv = int(rng.integers(1, 4)) * k
            d.rectangle([x, by, x + wv, by + 70 * k], fill=rgb(C["ink"]))
            x += wv + int(rng.integers(1, 4)) * k
        return img

    def _edge(self, T, t):
        """Fore-edge texture: page lines across the thickness + chapter index bands."""
        k = self.K
        W, H = max(int(T * k), 2), self.h * k
        img = Image.new("RGBA", (W, H), (246, 240, 228, 255))
        d = ImageDraw.Draw(img)
        for x in range(0, W, 3 * k):
            d.line([(x, 0), (x, H)], fill=(214, 204, 190, 255), width=1)
        landed = [b for b in self.bands if t >= b[0]]
        n = len(self.bands) or 1
        th = _keys_at(self.thick, t)[0]
        base = _keys_at(self.thick, -1)[0]
        for i, (bt, col) in enumerate(landed):
            # chapter i occupies a slab of the thickness; its tab sits lower each time (thumb index)
            seg = (th - base) / max(len(landed), 1)
            z0 = (base + i * seg) * k
            z1 = (base + (i + 1) * seg) * k
            y0 = H * (0.1 + 0.8 * i / n)
            a = clamp((t - bt) / 0.3)
            c = rgb(col)[:3] + (int(255 * a),)
            d.rectangle([W - z1, y0, W - z0, y0 + H * 0.8 / n], fill=c)
        return img

    def _top(self, T, t):
        k = self.K
        W, H = self.w * k, max(int(T * k), 2)
        img = Image.new("RGBA", (W, H), (250, 245, 234, 255))
        d = ImageDraw.Draw(img)
        for y in range(0, H, 3 * k):
            d.line([(0, y), (W, y)], fill=(220, 210, 196, 255), width=1)
        return img

    def _spine(self, T):
        k = self.K
        W, H = max(int(T * k), 2), self.h * k
        img = linear_gradient((W, H), [C["night"], C["plum"]], 90)
        d = ImageDraw.Draw(img)
        gold = rgb(C["gold"])
        d.line([(0, H * 0.12), (W, H * 0.12)], fill=gold, width=2 * k)
        d.line([(0, H * 0.88), (W, H * 0.88)], fill=gold, width=2 * k)
        return img

    # --- projection --------------------------------------------------------------
    def times(self):
        out = [(self.t0, "whoosh")]
        prev = self.keys[0]
        for kf in self.keys[1:]:
            if abs(kf[1] - prev[1]) >= 90:
                out.append((self.t0 + prev[0], "whoosh"))
            prev = kf
        out += [(self.t0 + b[0], "riffle") for b in self.bands]
        return out

    def draw(self, frame, t):
        lt = t - self.t0
        if lt < 0:
            return
        k = self.K
        yaw, pitch, sc, dx, dy = _keys_at(self.keys, lt)
        app = ease_out_back(clamp(lt / 0.45))
        sc *= 0.6 + 0.4 * app
        T = _keys_at(self.thick, lt)[0]
        w2, h2, t2 = self.w / 2, self.h / 2, T / 2
        cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        ox, oy = self.e.get("x", 540) + dx, self.e.get("y", 900) + dy

        def proj(p):
            x, y, z = p
            x1, z1 = x * cy_ + z * sy_, -x * sy_ + z * cy_
            y2, z2 = y * cp - z1 * sp, y * sp + z1 * cp
            f = self.D / (self.D - z2 * sc)
            return (ox + x1 * sc * f, oy + y2 * sc * f), z2

        def rot(n):
            x, y, z = n
            x1, z1 = x * cy_ + z * sy_, -x * sy_ + z * cy_
            return (x1, y * cp - z1 * sp, y * sp + z1 * cp)

        # cover texture (crossfade between cover states)
        cur, prv, q = self.covers[0][1], None, 1.0
        for i, (ct, name) in enumerate(self.covers):
            if lt >= ct:
                cur = name
                prv = self.covers[i - 1][1] if i > 0 else None
                q = clamp((lt - ct) / 0.4)
        front = self.tex[cur] if (prv is None or q >= 1) else Image.blend(self.tex[prv], self.tex[cur], q)
        faces = [
            (front, [(-w2, -h2, t2), (w2, -h2, t2), (w2, h2, t2), (-w2, h2, t2)], (0, 0, 1)),
            (self.tex["back"], [(w2, -h2, -t2), (-w2, -h2, -t2), (-w2, h2, -t2), (w2, h2, -t2)], (0, 0, -1)),
            (None, [(w2, -h2, t2), (w2, -h2, -t2), (w2, h2, -t2), (w2, h2, t2)], (1, 0, 0)),          # spine
            ("edge", [(-w2, -h2, -t2), (-w2, -h2, t2), (-w2, h2, t2), (-w2, h2, -t2)], (-1, 0, 0)),   # fore-edge
            ("top", [(-w2, -h2, -t2), (w2, -h2, -t2), (w2, -h2, t2), (-w2, -h2, t2)], (0, -1, 0)),
            ("top", [(-w2, h2, t2), (w2, h2, t2), (w2, h2, -t2), (-w2, h2, -t2)], (0, 1, 0)),
        ]
        drawn = []
        for tex, pts, n in faces:
            rn = rot(n)
            sp_pts = [proj(p) for p in pts]
            cz = sum(z for _, z in sp_pts) / 4
            # visible when the face normal points towards the camera at (0, 0, D)
            c3 = [rot(p) for p in pts]
            cx3 = sum(p[0] for p in c3) / 4
            cy3 = sum(p[1] for p in c3) / 4
            cz3 = sum(p[2] for p in c3) / 4
            v = (-cx3 * sc, -cy3 * sc, self.D - cz3 * sc)
            if rn[0] * v[0] + rn[1] * v[1] + rn[2] * v[2] <= 0:
                continue
            drawn.append((cz, tex, [p for p, _ in sp_pts], rn))
        drawn.sort(key=lambda r: r[0])
        allp = [p for _, _, ps, _ in drawn for p in ps]
        if not allp:
            return
        x0, y0 = int(min(p[0] for p in allp)) - 4, int(min(p[1] for p in allp)) - 4
        x1, y1 = int(max(p[0] for p in allp)) + 4, int(max(p[1] for p in allp)) + 4
        # contact shadow on the "table" under the book
        sh_w = (x1 - x0) * 0.9
        shy = y1 + 10
        sh = Image.new("RGBA", (int(sh_w + 160), 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([80, 40, 80 + sh_w, 80], fill=(30, 6, 40, int(110 * app)))
        place(frame, sh.filter(ImageFilter.GaussianBlur(18)), (x0 + x1) / 2, shy)
        lay = Image.new("RGBA", ((x1 - x0) * k, (y1 - y0) * k), (0, 0, 0, 0))
        for cz, tex, pts, rn in drawn:
            if tex == "edge":
                img = self._edge(T, lt)
            elif tex == "top":
                img = self._top(T, lt)
            elif tex is None:
                img = self._spine(T)
            else:
                img = tex
            dst = [((px - x0) * k, (py - y0) * k) for px, py in pts]
            src = [(0, 0), (img.width, 0), (img.width, img.height), (0, img.height)]
            bx0, by0 = int(min(p[0] for p in dst)), int(min(p[1] for p in dst))
            bx1, by1 = int(math.ceil(max(p[0] for p in dst))), int(math.ceil(max(p[1] for p in dst)))
            if bx1 - bx0 < 2 or by1 - by0 < 2:
                continue
            loc = [(px - bx0, py - by0) for px, py in dst]
            try:
                co = _persp_coeffs(loc, src)
            except np.linalg.LinAlgError:
                continue
            patch = img.transform((bx1 - bx0, by1 - by0), Image.PERSPECTIVE, co, Image.BICUBIC)
            # light from the upper left/front
            light = 0.62 + 0.38 * max(0.0, rn[2] * 0.85 - rn[0] * 0.25 - rn[1] * 0.35)
            if light < 0.995:
                arr = np.asarray(patch, dtype=np.float32)
                arr[..., :3] *= light
                patch = Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGBA")
            m = Image.new("L", patch.size, 0)
            ImageDraw.Draw(m).polygon(loc, fill=255)
            patch.putalpha(Image.fromarray(np.minimum(np.asarray(patch.getchannel("A")), np.asarray(m))))
            lay.alpha_composite(patch, (bx0, by0))
        lay = lay.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        if app < 0.999:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * clamp(app * 1.4))))
        frame.alpha_composite(lay, (max(x0, 0), max(y0, 0)), (max(-x0, 0), max(-y0, 0)))


class DynFlap:
    K = 2
    STYLE = {"bg": "#24132E", "color": "#FFC21A"}

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 400), e.get("h", 64)
        self.t0 = e.get("t", 0.0)
        self.step = e.get("step", 0.075)
        self.nscr = e.get("scramble", 3)
        pool = e.get("pool") or ["", "—"]
        rng = np.random.default_rng(int(e.get("seed", 1)))
        # build the fold sequence: each value change folds through `scramble` other values
        seq = []                    # [(time of fold, from-state, to-state)]
        prev = ("", {})
        for v in e["values"]:
            vt, txt = v[0], v[1]
            sty = v[2] if len(v) > 2 else {}
            states = [(pool[int(rng.integers(len(pool)))], sty) for _ in range(v[3] if len(v) > 3 else self.nscr)]
            states.append((txt, sty))
            for j, st in enumerate(states):
                seq.append((vt + j * self.step, prev, st))
                prev = st
        self.seq = seq
        self._cache = {}

    def times(self):
        return [(self.t0 + s[0], "flap") for s in self.seq]

    def _cell(self, state):
        txt, sty = state
        key = (txt, tuple(sorted(sty.items())))
        if key in self._cache:
            return self._cache[key]
        k = self.K
        e = self.e
        W, H = self.w * k, self.h * k
        bg = sty.get("bg", e.get("bg", self.STYLE["bg"]))
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        r = e.get("radius", 10) * k
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=rgb(bg))
        # lower half a shade darker, like a real flap
        lo = Image.new("RGBA", (W, H // 2), (0, 0, 0, 38))
        msk = Image.new("L", (W, H), 0)
        ImageDraw.Draw(msk).rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=255)
        img.paste(Image.alpha_composite(img.crop((0, H // 2, W, H)), lo), (0, H // 2), msk.crop((0, H // 2, W, H)))
        if txt:
            fname = sty.get("font", e.get("font", "kufi"))
            size = sty.get("size", e.get("size", 34))
            f, _ = _fit_font(txt, fname, size, (self.w - 30), e.get("wght", 800) if fname == "kufi" else None)
            col = rgb(sty.get("color", e.get("color", self.STYLE["color"])))
            al = sty.get("align", e.get("align", "center"))
            ax = {"center": W / 2, "right": W - 18 * k, "left": 18 * k}[al]
            an = {"center": "mm", "right": "rm", "left": "lm"}[al]
            d.text((ax, H / 2 + 2 * k), txt, font=f, fill=col, anchor=an, **_kw(txt))
        out = img.resize((self.w, self.h), Image.LANCZOS)
        self._cache[key] = out
        return out

    def draw(self, frame, t):
        lt = t - self.t0
        e = self.e
        if lt < e.get("appear", 0.0):
            return
        x, y = e.get("x", 540), e.get("y", 900)
        W, H = self.w, self.h
        hh = H // 2
        # find current fold
        state, fold = ("", {}), None
        for ft, a, b in self.seq:
            if lt >= ft + self.step:
                state = b
            elif lt >= ft:
                fold = (a, b, (lt - ft) / self.step)
                break
        lay = Image.new("RGBA", (W, H + 6), (0, 0, 0, 0))
        if fold is None:
            lay.alpha_composite(self._cell(state), (0, 0))
        else:
            a, b, q = fold
            A, B = self._cell(a), self._cell(b)
            lay.alpha_composite(B.crop((0, 0, W, hh)), (0, 0))
            lay.alpha_composite(A.crop((0, hh, W, H)), (0, hh))
            if q < 0.5:
                s = math.cos(q * math.pi)
                fl = A.crop((0, 0, W, hh))
                hs = max(1, int(hh * s))
                fl = fl.resize((W, hs), Image.BILINEAR)
                fl = _mul_rgb(fl, 0.55 + 0.45 * s)
                lay.alpha_composite(fl, (0, hh - hs))
            else:
                s = -math.cos(q * math.pi)
                fl = B.crop((0, hh, W, H))
                hs = max(1, int((H - hh) * s))
                fl = fl.resize((W, hs), Image.BILINEAR)
                fl = _mul_rgb(fl, 0.6 + 0.4 * s)
                lay.alpha_composite(fl, (0, hh))
        d = ImageDraw.Draw(lay)
        d.line([(0, hh), (W, hh)], fill=(0, 0, 0, 150), width=2)       # the hinge
        d.rectangle([0, hh - 4, 3, hh + 4], fill=(90, 80, 96, 255))        # hinge pins
        d.rectangle([W - 4, hh - 4, W - 1, hh + 4], fill=(90, 80, 96, 255))
        app = ease_out_cubic(clamp((lt - e.get("appear", 0.0)) / 0.25))
        place(frame, lay, x, y + 3, app)


# ------------------------------------------------------------------ batch-07
# The mechanical `odometer` (drums that really roll: cylinder projection, motion blur,
# staggered settle with a latch bounce), the live spreadsheet `ledger` (an Excel-style
# cursor hops cell to cell, each number counts up as it is keyed in, the formula bar
# echoes the active cell, rows are verified with a green sweep), the questionnaire
# `formcard` that folds itself into a paper plane and is launched, and the paper-plane
# `flight` (Catmull-Rom route through waypoints, banking on turns, dashed contrail,
# waypoint pins that ripple green with a reply bubble as the plane passes; it also
# drives the follow camera through head_at).

def _ease_latch(p):
    """Mechanical settle: fast spin, then a small overshoot and a latch back."""
    if p >= 1:
        return 1.0
    return ease_out_back(p, 0.9)


class DynOdometer:
    K = 2
    TH = math.radians(30)          # half of the visible arc of a drum: one digit plus slivers of its neighbours

    def __init__(self, e):
        self.e = e
        self.cw, self.ch = e.get("cw", 60), e.get("ch", 104)
        self.gap = e.get("gap", 6)
        first = e["values"][0][1]
        self.n = len(first)
        self.groups = set(e.get("groups", []))
        self.ggap = e.get("group_gap", 18)
        self.pad = e.get("pad", 18)
        K = self.K
        P, W = self.ch * K, self.cw * K
        strip = Image.new("RGBA", (W, P * 10), rgb(e.get("bg", "#160A1F")))
        d = ImageDraw.Draw(strip)
        f = font(e.get("font", "latin"), e.get("size", int(self.ch * 0.6)))
        for i in range(10):
            d.text((W / 2, P * i + P / 2 + 2 * K), str(i), font=f, fill=rgb(e.get("color", "#FFFFFF")), anchor="mm")
            d.line([(0, P * i), (W, P * i)], fill=(0, 0, 0, 255), width=2 * K)
        self.strip = np.asarray(strip, dtype=np.float32)
        self.P = P
        # cylinder mapping for every output row (computed once)
        H = P
        y = (np.arange(H) + 0.5 - H / 2) / (H / 2)            # -1..1
        th = np.arcsin(np.clip(y * math.sin(self.TH), -1, 1))
        self.du = th / (2 * math.pi / 10)                      # digit offset per row
        shade = 0.22 + 0.78 * np.cos(np.clip(y, -1, 1) * math.pi / 2 * 0.92) ** 1.3
        spec = 60 * np.exp(-((y + 0.42) / 0.12) ** 2)          # glint just above the window centre
        self.shade = shade[:, None, None]
        self.spec = spec[:, None, None]
        # schedule per drum
        pos = [float(int(c)) for c in first]
        self.init = list(pos)
        self.sched = [[] for _ in range(self.n)]
        rng = np.random.default_rng(int(e.get("seed", 7)))
        for v in e["values"][1:]:
            vt, s = v[0], v[1]
            o = v[2] if len(v) > 2 else {}
            settle, stg, spins = o.get("settle", 1.0), o.get("stagger", 0.07), o.get("spins", 1)
            cascade = o.get("cascade", 0)
            order = o.get("order", "ltr")
            for i, c in enumerate(s):
                k = i if order == "ltr" else (self.n - 1 - i if order == "rtl" else int(rng.integers(self.n)))
                cur = pos[i]
                sp = spins + (cascade * (self.n - 1 - i) if cascade else 0)
                b = math.floor(cur / 10) * 10 + int(c)
                while b < cur - 1e-6:
                    b += 10
                b += 10 * sp
                if abs(b - cur) < 1e-6:
                    continue
                self.sched[i].append((vt + o.get("lead", 0.0), settle + k * stg, cur, b))
                pos[i] = b
        self.width = self.n * self.cw + (self.n - 1) * self.gap + len(self.groups) * self.ggap + 2 * self.pad
        self.height = self.ch + 2 * self.pad
        self.housing = self._housing()

    def _housing(self):
        e = self.e
        img, m = _round_rect((int(self.width), int(self.height)), 26, gradient=e.get("frame", ["#3A1650", "#120618"]),
                             angle=90, outline=RING, width=4, shadow=True)
        return _finish(img), m // SS

    def pos_at(self, i, t):
        p = self.init[i]
        for t0, dur, a, b in self.sched[i]:
            if t < t0:
                return a
            if t < t0 + dur:
                return a + (b - a) * _ease_latch((t - t0) / dur)
            p = b
        return p

    def times(self):
        out = []
        t0 = self.e.get("t", 0.0)
        starts = sorted({round(s[0], 2) for sc in self.sched for s in sc})
        for s in starts:
            out.append((t0 + s, "ratchet"))
        for sc in self.sched:
            for s in sc:
                out.append((t0 + s[0] + s[1] * 0.72, "latch"))
        return out

    def drum(self, u, v):
        P = self.P
        span = v / FPS
        m = int(min(7, 1 + abs(span) * P / 10))
        acc = None
        for j in range(m):
            off = span * ((j + 0.5) / m - 0.5) if m > 1 else 0.0
            rows = ((P * (u + off + self.du) + P / 2) % (10 * P)).astype(int)
            g = self.strip[rows]
            acc = g if acc is None else acc + g
        g = acc / m
        rgbp = g[..., :3] * self.shade + self.spec
        out = np.concatenate([rgbp.clip(0, 255), g[..., 3:]], axis=2).astype("uint8")
        return Image.fromarray(out, "RGBA").resize((self.cw, self.ch), Image.LANCZOS)

    def draw(self, frame, t):
        e = self.e
        lt = t - e.get("t", 0.0)
        if lt < 0:
            return
        hous, m = self.housing
        lay = hous.copy()
        x = m + self.pad
        for i in range(self.n):
            u = self.pos_at(i, lt)
            v = (self.pos_at(i, lt + 0.5 / FPS) - self.pos_at(i, lt - 0.5 / FPS)) * FPS
            lay.alpha_composite(self.drum(u, v), (int(x), int(m + self.pad)))
            x += self.cw + self.gap + (self.ggap if i in self.groups else 0)
        # glass window: a soft reflection band over the drums
        d = ImageDraw.Draw(lay)
        y0 = m + self.pad
        d.rectangle([m + self.pad - 4, y0 + self.ch * 0.18, m + self.width - self.pad + 4, y0 + self.ch * 0.26],
                    fill=(255, 255, 255, 22))
        d.line([(m + self.pad - 6, y0 + self.ch / 2), (m + self.pad - 18, y0 + self.ch / 2)],
               fill=rgb(C["yellow"]), width=4)
        d.line([(m + self.width - self.pad + 6, y0 + self.ch / 2), (m + self.width - self.pad + 18, y0 + self.ch / 2)],
               fill=rgb(C["yellow"]), width=4)
        q = clamp(lt / 0.35)
        place(frame, lay, e.get("x", 540), e.get("y", 900), ease_out_cubic(q), 0.8 + 0.2 * ease_out_back(q))


class DynLedger:
    """`ledger`: a live spreadsheet keyed in cell by cell."""
    K = 2
    GREEN = "#1F8A4C"

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 950), e.get("h", 620)
        self.cols, self.rows, self.vals = e["cols"], e["rows"], e["vals"]
        self.lw = e.get("label_w", 300)
        self.bar, self.fx, self.hd = 74, 58, 58
        nr = len(self.rows)
        self.rh = (self.h - self.bar - self.fx - self.hd - 22) / nr
        self.cw = (self.w - 22 - self.lw - 6) / len(self.cols)
        order = []
        for c in range(len(self.cols)):
            for r in range(nr):
                order.append((r, c))
        self.order = order
        self.static = self._static()

    # geometry in card-local px (x grows right; columns run right-to-left after the label column)
    def cell(self, r, c):
        x1 = self.w - 11 - self.lw - c * self.cw
        x0 = x1 - self.cw
        y0 = self.bar + self.fx + self.hd + r * self.rh
        return x0, y0, x1, y0 + self.rh

    def _static(self):
        K, e = self.K, self.e
        W, H = self.w * K, self.h * K
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=30 * K, fill=(255, 255, 255, 255))
        # title bar
        bar = linear_gradient((W, self.bar * K), [C["violet"], C["purple"]], 0)
        msk = Image.new("L", (W, self.bar * K), 0)
        ImageDraw.Draw(msk).rounded_rectangle([0, 0, W - 1, self.bar * K + 40 * K], radius=30 * K, fill=255)
        img.paste(bar, (0, 0), msk)
        for i, col in enumerate(["#FF6B6B", "#FFC21A", "#1FAF5A"]):
            cx = (34 + i * 30) * K
            d.ellipse([cx - 9 * K, self.bar / 2 * K - 9 * K, cx + 9 * K, self.bar / 2 * K + 9 * K], fill=rgb(col))
        d.text(((self.w - 30) * K, self.bar / 2 * K), e.get("title", ""), font=font("almarai-xb", 30),
               fill="#FFFFFF", anchor="rm", **_kw(e.get("title", "")))
        # formula bar frame
        fy0 = self.bar + 10
        d.rounded_rectangle([14 * K, fy0 * K, (self.w - 14) * K, (fy0 + self.fx - 16) * K], radius=10 * K,
                            fill=rgb("#F3EEF7"), outline=rgb("#E2D8EA"), width=2 * K)
        d.text((40 * K, (fy0 + (self.fx - 16) / 2) * K), "fx", font=font("latin", 24), fill=rgb(C["purple"]), anchor="lm")
        # header row
        hy0 = self.bar + self.fx
        d.rectangle([11 * K, hy0 * K, (self.w - 11) * K, (hy0 + self.hd) * K], fill=rgb("#EFE8F4"))
        d.text(((self.w - 11 - self.lw / 2) * K, (hy0 + self.hd / 2) * K), e.get("corner", "البند"),
               font=font("almarai-xb", 26), fill=rgb(C["muted"]), anchor="mm", **_kw(e.get("corner", "البند")))
        for c, lab in enumerate(self.cols):
            x0, _, x1, _ = self.cell(0, c)
            d.text(((x0 + x1) / 2 * K, (hy0 + self.hd / 2) * K), lab, font=font("latin", 24), fill=rgb(C["plum"]), anchor="mm")
        # row labels + grid
        for r, lab in enumerate(self.rows):
            _, y0, _, y1 = self.cell(r, 0)
            if r % 2:
                d.rectangle([11 * K, y0 * K, (self.w - 11) * K, y1 * K], fill=rgb("#FAF7FC"))
            f, _ = _fit_font(lab, "almarai-xb", 28, self.lw - 40)
            d.text(((self.w - 30) * K, (y0 + y1) / 2 * K), lab, font=f, fill=rgb(C["ink"]), anchor="rm", **_kw(lab))
        gy1 = self.bar + self.fx + self.hd + len(self.rows) * self.rh
        for r in range(len(self.rows) + 1):
            yy = (self.bar + self.fx + self.hd + r * self.rh) * K
            d.line([(11 * K, yy), ((self.w - 11) * K, yy)], fill=rgb("#E4DCEB"), width=2 * K)
        for c in range(len(self.cols) + 1):
            xx = (self.w - 11 - self.lw - c * self.cw) * K
            d.line([(xx, (self.bar + self.fx) * K), (xx, gy1 * K)], fill=rgb("#E4DCEB"), width=2 * K)
        return img.resize((self.w, self.h), Image.LANCZOS)

    def k_at(self, lt):
        e = self.e
        return (lt - e.get("start", 1.0)) / e.get("every", 0.2)

    def times(self):
        e = self.e
        t0 = e.get("t", 0.0)
        out = [(t0 + e.get("start", 1.0) + i * e.get("every", 0.2), "key") for i in range(len(self.order))]
        if "verify" in e:
            out += [(t0 + e["verify"] + r * e.get("verify_every", 0.16), "tick") for r in range(len(self.rows))]
        return out

    @staticmethod
    def _fmt(v, q):
        s = v.replace(",", "")
        try:
            n = int(s)
        except ValueError:
            return v
        cur = int(round(n * q))
        return f"{cur:,}"

    def draw(self, frame, t):
        e = self.e
        lt = t - e.get("t", 0.0)
        if lt < 0:
            return
        K = self.K
        lay = self.static.copy().resize((self.w * K, self.h * K), Image.BILINEAR)
        ov = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        dv = ImageDraw.Draw(ov)
        texts = []
        kf = self.k_at(lt)
        cnt = e.get("count", 0.36)
        fval = font("latin", e.get("size", 25))
        active = None
        for i, (r, c) in enumerate(self.order):
            ti = e.get("start", 1.0) + i * e.get("every", 0.2)
            x0, y0, x1, y1 = self.cell(r, c)
            if lt < ti:
                texts.append((((x0 + x1) / 2 * K, (y0 + y1) / 2 * K), "—", font("latin", 20), rgb("#CFC4D8")))
                continue
            q = clamp((lt - ti) / cnt)
            if q < 1:
                dv.rectangle([(x0 + 2) * K, (y0 + 2) * K, (x1 - 2) * K, (y1 - 2) * K], fill=(255, 214, 92, int(170 * (1 - q))))
            txt = self._fmt(self.vals[r][c], ease_out_cubic(q))
            col = rgb(C["ink"]) if q >= 1 else rgb(C["purple"])
            texts.append((((x0 + x1) / 2 * K, (y0 + y1) / 2 * K + 2 * K), txt, fval, col))
            active = (i, r, c, txt)
        ticks = []
        # verification sweep: row tint + tick in the label cell
        if "verify" in e:
            for r in range(len(self.rows)):
                tv = e["verify"] + r * e.get("verify_every", 0.16)
                q = clamp((lt - tv) / 0.3)
                if q <= 0:
                    continue
                _, y0, _, y1 = self.cell(r, 0)
                xr = 11 + (self.w - 22) * (1 - ease_out_cubic(q))
                dv.rectangle([xr * K, (y0 + 2) * K, (self.w - 11) * K, (y1 - 2) * K], fill=(31, 175, 90, 46))
                ticks.append((q, self.w - 11 - self.lw + 26, (y0 + y1) / 2))
        lay.alpha_composite(ov)
        d = ImageDraw.Draw(lay)
        for xy, txt, f_, col in texts:
            d.text(xy, txt, font=f_, fill=col, anchor="mm")
        if True:
            for q, cx, cy in ticks:
                R = 15 * ease_out_back(q)
                d.ellipse([(cx - R) * K, (cy - R) * K, (cx + R) * K, (cy + R) * K], fill=rgb(C["green"]))
                if q > 0.5:
                    d.line([((cx - 7) * K, cy * K), ((cx - 2) * K, (cy + 6) * K), ((cx + 8) * K, (cy - 6) * K)],
                           fill="#FFFFFF", width=4 * K, joint="curve")
        # cursor: glides from the previous cell to the active one, with Excel's fill handle
        if 0 <= kf < len(self.order) + 0.999 and not ("verify" in e and lt >= e["verify"]):
            i = min(int(kf), len(self.order) - 1)
            g = ease_out_cubic(clamp((kf - i) / 0.55))
            r, c = self.order[i]
            a = self.cell(*self.order[i - 1]) if i > 0 else self.cell(r, c)
            b = self.cell(r, c)
            x0, y0, x1, y1 = [a[j] + (b[j] - a[j]) * g for j in range(4)]
            d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], outline=rgb(self.GREEN), width=4 * K)
            d.rectangle([(x0 - 6) * K, (y1 - 6) * K, (x0 + 6) * K, (y1 + 6) * K], fill=rgb(self.GREEN), outline="#FFFFFF", width=2 * K)
            # column + row headers light up
            hy0 = self.bar + self.fx
            d.rectangle([x0 * K, (hy0 + self.hd - 5) * K, x1 * K, (hy0 + self.hd) * K], fill=rgb(self.GREEN))
        # formula bar: cell reference + the value being keyed in
        if active:
            i, r, c, txt = active
            fy = self.bar + 10 + (self.fx - 16) / 2
            ref = f"{self.cols[c]}"
            d.text((80 * K, fy * K), f"= {txt}", font=font("latin", 22), fill=rgb(C["ink"]), anchor="lm")
            lab = f"{self.rows[r]} · {ref}"
            d.text(((self.w - 34) * K, fy * K), lab, font=font("almarai-xb", 22), fill=rgb(C["muted"]), anchor="rm", **_kw(lab))
        lay = lay.resize((self.w, self.h), Image.LANCZOS)
        q = clamp(lt / 0.45)
        al, sc, dy = ease_out_cubic(q), 1.0, (1 - ease_out_cubic(q)) * 120
        if "exit" in e and lt >= e["exit"][0]:
            p = ease_out_cubic(clamp((lt - e["exit"][0]) / e["exit"][1]))
            sc = 1 - (1 - e["exit"][2]) * p
            dy = (e["exit"][3] - e.get("y", 900)) * p
            al = 1 - clamp((p - 0.7) / 0.3)
        place(frame, lay, e.get("x", 540), e.get("y", 900) + dy, al, sc)


def sprite_plane(w=120, h=84):
    """A folded paper plane, nose pointing right (+x)."""
    K = 4
    img = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    W, H = w * K, h * K
    nose = (W - 2 * K, H * 0.46)
    d.polygon([nose, (2 * K, 2 * K), (W * 0.30, H * 0.50)], fill=(255, 255, 255, 255))
    d.polygon([nose, (W * 0.30, H * 0.50), (W * 0.06, H - 2 * K)], fill=rgb("#E7DDF0"))
    d.polygon([nose, (W * 0.30, H * 0.50), (W * 0.20, H * 0.74)], fill=rgb("#B99BD0"))
    d.line([nose, (W * 0.30, H * 0.50)], fill=rgb(C["purple"]), width=3 * K)
    d.line([nose, (2 * K, 2 * K), (W * 0.30, H * 0.50), (W * 0.06, H - 2 * K), nose],
           fill=rgb(C["plum"]), width=2 * K, joint="curve")
    return img.resize((w, h), Image.LANCZOS)


def _catmull(pts, n=26):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out, idx = [], [0]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            u = j / n
            u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u3) for k in (0, 1)))
        idx.append(len(out))
    out.append(tuple(pts[-1]))
    return out, idx


class DynFlight:
    """`flight`: a paper plane flies a smooth route through waypoints."""

    def __init__(self, e):
        self.e = e
        self.pts, idx = _catmull([tuple(p) for p in e["via"]], e.get("smooth", 26))
        seg = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            seg.append(seg[-1] + math.dist(a, b))
        self.cum = np.array(seg)
        self.L = seg[-1] or 1
        self.way_s = [self.cum[min(i, len(self.cum) - 1)] / self.L for i in idx]   # arc fraction per waypoint
        self.plane = sprite_plane(e.get("pw", 110), e.get("ph", 76))
        self.stops = []
        for s in e.get("stops", []):
            spr = sprite_text(s["label"], "almarai-xb", s.get("size", 30), color=s.get("color", "#FFFFFF"), shadow=True)
            bub = sprite_pill(s.get("reply", "رد جديد"), 22, fg=C["ink"], bg="#FFFFFF", padx=22) if s.get("reply", "رد جديد") else None
            self.stops.append((s, spr, bub))

    def s_at(self, lt):
        e = self.e
        p = clamp(lt / e.get("dur", 6.0))
        # smoothstep start and end, steady in between
        a = e.get("ease", 0.12)
        if a <= 0:
            return p
        if p < a:
            q = p * p / (2 * a * (1 - a))
        elif p > 1 - a:
            q = 1 - (1 - p) ** 2 / (2 * a * (1 - a))
        else:
            q = (p - a / 2) / (1 - a)
        return clamp(q)

    def point(self, s):
        d = s * self.L
        i = int(np.searchsorted(self.cum, d)) - 1
        i = max(0, min(i, len(self.pts) - 2))
        L = self.cum[i + 1] - self.cum[i] or 1
        u = (d - self.cum[i]) / L
        a, b = self.pts[i], self.pts[i + 1]
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), math.atan2(b[1] - a[1], b[0] - a[0])

    def head_at(self, t):
        lt = t - self.e.get("t", 0.0)
        return self.point(self.s_at(max(lt, 0)))[0]

    def pass_time(self, s):
        lo, hi = 0.0, self.e.get("dur", 6.0)
        for _ in range(40):
            mid = (lo + hi) / 2
            if self.s_at(mid) < s:
                lo = mid
            else:
                hi = mid
        return hi

    def times(self):
        t0 = self.e.get("t", 0.0)
        out = [(t0, "plane")]
        for s, _, _ in self.stops:
            out.append((t0 + self.pass_time(self.way_s[s["at"]]), "ping"))
        return out

    def draw(self, frame, t):
        e = self.e
        lt = t - e.get("t", 0.0)
        if lt < e.get("appear", 0.0):
            return
        s = self.s_at(max(lt, 0))
        dash, gapl = e.get("dash", 26), e.get("gap", 18)
        col = _rgba(e.get("color", "#FFFFFFD0"))
        plan = _rgba(e.get("plan", "#FFFFFF40"))
        w = e.get("width", 7)
        upto = s * self.L
        xs = [p[0] for p in self.pts]
        ys = [p[1] for p in self.pts]
        box = (min(xs) - 60, min(ys) - 60, max(xs) + 60, max(ys) + 60)
        # the planned route ahead (faint dots) and the travelled contrail (dashes)
        if True:
            def fn(d, ox, oy, k):
                dd = 0.0
                step = dash + gapl
                while dd < self.L:
                    (px, py), _ = self.point(dd / self.L)
                    if dd > upto:
                        if e.get("show_plan", True):
                            r = 3.2 * k
                            d.ellipse([(px - ox) * k - r, (py - oy) * k - r, (px - ox) * k + r, (py - oy) * k + r], fill=plan)
                    else:
                        end = min(dd + dash, upto)
                        (qx, qy), _ = self.point(end / self.L)
                        d.line([((px - ox) * k, (py - oy) * k), ((qx - ox) * k, (qy - oy) * k)], fill=col, width=int(w * k))
                    dd += step if dd <= upto else step / 1.6
            _overlay_draw(frame, box, fn)
        # waypoint pins
        for st, spr, bub in self.stops:
            (px, py) = e["via"][st["at"]]
            tp = self.pass_time(self.way_s[st["at"]])
            q = (lt - tp)
            done = q >= 0

            def pin(d, ox, oy, k, q=q, done=done, px=px, py=py):
                cx, cy = (px - ox) * k, (py - oy) * k
                if done and q < 0.7:
                    rr = (22 + 90 * ease_out_cubic(q / 0.7)) * k
                    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(31, 175, 90, int(230 * (1 - q / 0.7))), width=int(5 * k))
                R = 22 * k * (1 + (0.35 * math.sin(clamp(q / 0.35) * math.pi) if done else 0))
                if done:
                    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgb(C["green"]), outline="#FFFFFF", width=int(4 * k))
                    d.line([(cx - 9 * k, cy), (cx - 2 * k, cy + 8 * k), (cx + 10 * k, cy - 8 * k)], fill="#FFFFFF",
                           width=int(5 * k), joint="curve")
                else:
                    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 255, 255, 40), outline=(255, 255, 255, 170), width=int(4 * k))
            _overlay_draw(frame, (px - 130, py - 130, px + 130, py + 130), pin)
            lx, ly = px + st.get("dx", 0), py + st.get("dy", -62)
            place(frame, spr, lx, ly, 1.0 if done else 0.55)
            if bub is not None and done:
                bq = clamp((q - 0.1) / 0.35)
                if bq > 0:
                    bx, by = px + st.get("bx", 0), py + st.get("by", 58)
                    place(frame, bub, bx, by + (1 - ease_out_cubic(bq)) * 20, bq, 0.6 + 0.4 * ease_out_back(bq))
        # the plane: tangent heading, banked on turns, small bob
        if lt <= e.get("dur", 6.0) + e.get("linger", 0.0) and not (e.get("land", False) and s >= 1):
            (hx, hy), ang = self.point(s)
            (_, _), ang2 = self.point(min(s + 0.02, 1))
            turn = (ang2 - ang + math.pi) % (2 * math.pi) - math.pi
            bank = 1 - min(0.45, abs(turn) * 2.2)
            pl = self.plane.resize((self.plane.width, max(1, int(self.plane.height * bank))), Image.BILINEAR)
            pl = pl.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
            sh = Image.new("RGBA", pl.size, (20, 4, 30, 255))
            sh.putalpha(pl.getchannel("A").point(lambda v: int(v * 0.28)))
            place(frame, sh.filter(ImageFilter.GaussianBlur(6)), hx + 14, hy + 30, 1.0, e.get("scale", 1.0))
            place(frame, pl, hx, hy + 3 * math.sin(lt * 7), 1.0, e.get("scale", 1.0))


class DynFormCard:
    """`formcard`: a questionnaire card that is filled in, sent, folded into a paper plane and launched."""
    K = 2

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 760), e.get("h", 660)
        self.qs = e["questions"]                       # [[question, [opt, opt, opt]], ...]
        self.picks = e.get("picks", [])                # [[t, q, opt], ...]
        self.static = self._static()
        self.plane = sprite_plane(int(e.get("pw", 220)), int(e.get("ph", 152)))

    def layout(self):
        top = 150
        qh = (self.h - top - 130) / len(self.qs)
        return top, qh

    def _static(self):
        K, e = self.K, self.e
        W, H = self.w * K, self.h * K
        img, m = _round_rect((self.w, self.h), 34, fill="#FFFFFF", shadow=True)
        d = ImageDraw.Draw(img)
        # coloured header strip (form theme) + title
        band = linear_gradient((W, 22 * K), RING, 0)
        msk = Image.new("L", (W, 22 * K), 0)
        ImageDraw.Draw(msk).rounded_rectangle([0, 0, W - 1, 60 * K], radius=34 * K, fill=255)
        img.paste(band, (m, m), msk)
        title = e.get("title", "استبيان الدراسة")
        d.text((m + W - 46 * K, m + 70 * K), title, font=font("kufi", 38, 800), fill=rgb(C["ink"]), anchor="rm", **_kw(title))
        sub = e.get("sub", "")
        if sub:
            d.text((m + W - 46 * K, m + 116 * K), sub, font=font("almarai", 24), fill=rgb(C["muted"]), anchor="rm", **_kw(sub))
        d.line([(m + 40 * K, m + 140 * K), (m + W - 40 * K, m + 140 * K)], fill=rgb("#ECE4F2"), width=2 * K)
        top, qh = self.layout()
        for qi, (q, opts) in enumerate(self.qs):
            y = top + qi * qh + 26
            d.text((m + W - 46 * K, m + y * K), q, font=font("almarai-xb", 27), fill=rgb(C["ink"]), anchor="rm", **_kw(q))
            ow = (self.w - 92) / len(opts)
            for oi, o in enumerate(opts):
                ox = self.w - 46 - oi * ow
                cy = y + 50
                d.ellipse([m + (ox - 22) * K, m + (cy - 11) * K, m + (ox) * K, m + (cy + 11) * K],
                          outline=rgb("#A99BB6"), width=3 * K)
                d.text((m + (ox - 32) * K, m + cy * K), o, font=font("almarai", 23), fill=rgb(C["muted"]), anchor="rm", **_kw(o))
        # send button
        bx1, by = self.w - 46, self.h - 70
        bw = 200
        d.rounded_rectangle([m + (bx1 - bw) * K, m + (by - 32) * K, m + bx1 * K, m + (by + 32) * K], radius=32 * K,
                            fill=rgb(C["purple"]))
        d.text((m + (bx1 - bw / 2) * K, m + by * K), e.get("button", "إرسال"), font=font("almarai-xb", 28), fill="#FFFFFF",
               anchor="mm", **_kw(e.get("button", "إرسال")))
        self.m = m // SS
        return _finish(img)

    def times(self):
        e = self.e
        t0 = e.get("t", 0.0)
        out = [(t0 + p[0], "tick") for p in self.picks]
        if "send" in e:
            out.append((t0 + e["send"], "tap"))
        if "fold" in e:
            out.append((t0 + e["fold"], "fold"))
        if "launch" in e:
            out.append((t0 + e["launch"], "plane"))
        return out

    def card(self, lt):
        lay = self.static.copy()
        d = ImageDraw.Draw(lay)
        m = self.m
        top, qh = self.layout()
        for pt, qi, oi in self.picks:
            q = clamp((lt - pt) / 0.18)
            if q <= 0:
                continue
            opts = self.qs[qi][1]
            ow = (self.w - 92) / len(opts)
            ox = self.w - 46 - oi * ow
            cy = top + qi * qh + 26 + 50
            r = 7 * ease_out_back(q)
            cx = ox - 11
            d.ellipse([m + cx - 11, m + cy - 11, m + cx + 11, m + cy + 11], outline=rgb(C["purple"]), width=3)
            d.ellipse([m + cx - r, m + cy - r, m + cx + r, m + cy + r], fill=rgb(C["purple"]))
        return lay

    def draw(self, frame, t):
        e = self.e
        lt = t - e.get("t", 0.0)
        if lt < 0:
            return
        x, y = e.get("x", 540), e.get("y", 880)
        fold, launch = e.get("fold", 1e9), e.get("launch", 1e9)
        if lt < fold:
            q = clamp(lt / 0.4)
            sc = 1.0
            if "send" in e and 0 <= lt - e["send"] < 0.3:
                sc = 1 - 0.03 * math.sin((lt - e["send"]) / 0.3 * math.pi)
            place(frame, self.card(lt), x, y + (1 - ease_out_cubic(q)) * 90, ease_out_cubic(q), sc)
            return
        f = (lt - fold) / e.get("fold_dur", 0.6)
        if f < 0.5:
            # the sheet folds in half along its spine and narrows towards the plane's wedge
            g = f / 0.5
            c = self.card(lt)
            sx = max(0.04, math.cos(g * math.pi / 2))
            sy = 1 - 0.55 * g
            c = c.resize((max(1, int(c.width * sx)), max(1, int(c.height * sy))), Image.BILINEAR)
            c = c.rotate(-18 * g, resample=Image.BICUBIC, expand=True)
            place(frame, _mul_rgb(c, 1 - 0.25 * g), x, y, 1.0)
            return
        if lt < launch:
            g = clamp((f - 0.5) / 0.5)
            pl = self.plane.rotate(18 * (1 - g) - 12 * g, resample=Image.BICUBIC, expand=True)
            place(frame, pl, x, y + 6 * math.sin(lt * 6), clamp(g * 3), 0.4 + 0.6 * ease_out_back(g))
            return
        # launch: a swooping arc off the frame, shrinking into the distance
        g = clamp((lt - launch) / e.get("launch_dur", 0.7))
        u = g * g
        tx, ty = e.get("to", [1180, 260])
        px = x + (tx - x) * u + math.sin(g * math.pi) * -120
        py = y + (ty - y) * u - math.sin(g * math.pi) * 140
        pl = self.plane.rotate(12 + 30 * g, resample=Image.BICUBIC, expand=True)
        place(frame, pl, px, py, 1.0 - clamp((g - 0.85) / 0.15), 1.0 - 0.5 * g)


# ------------------------------------------------------------------ batch-08
def _zs(z, crit, stat, u):
    """Needle journey 0 -> stat with suspense: glide up to just short of the critical value,
    hesitate there, then punch through and land."""
    near = crit - 0.14
    if u <= 0.58:
        return near * ease_out_cubic(u / 0.58)
    if u <= 0.8:
        q = (u - 0.58) / 0.22
        return near + 0.07 * math.sin(q * math.pi) - 0.03 * math.sin(q * math.pi * 3)
    q = (u - 0.8) / 0.2
    return near + (stat - near) * q * q


class DynBell:
    """batch-08 `bell`: a hypothesis test drawn live on a white card. The normal curve traces
    itself on left to right (painting its own fill behind the pen), the two rejection tails are
    swept in from the outside edges with dashed critical lines dropping onto them, then a
    test-statistic needle slides out from zero with its value counting live in a head bubble,
    hesitates just short of the critical value, punches through into the tail and lands — the
    tail flashes, a ripple rings out from the axis and the verdict pill pops."""

    def __init__(self, e):
        self.e = e
        self.w, self.h = e.get("w", 900), e.get("h", 640)
        self.card = sprite_box(self.w, self.h, 40, "#FFFFFF")
        self.title = sprite_text(e["title"], "kufi", 32, 900, C["plum"], shadow=False) if e.get("title") else None
        self.sub = sprite_text(e["sub"], "almarai-xb", 22, color=C["muted"], shadow=False) if e.get("sub") else None
        self.mid = sprite_pill(e.get("mid", "لا نرفض H0"), 22, fg=C["plum"], bg="#EFE6F6", padx=26)
        self.tail = sprite_pill(e.get("tail", "نرفض H0"), 21, fg="#FFFFFF", bg=C["pink"], padx=22)
        self.alpha = sprite_text(e.get("alpha", "α = 0.05"), "latin", 22, color=C["magenta"], shadow=False)
        self.verdict = sprite_pill(e.get("verdict", "p < 0.05"), 30, fname="latin", bg=C["green"], padx=34)
        self.note = sprite_text(e.get("note", "مثال توضيحي"), "almarai-xb", 19, color="#A89BB2", shadow=False)
        self.crit = e.get("crit", 1.96)
        self.ticks = [sprite_text(s, "latin", 20, color=C["muted"], shadow=False)
                      for s in ("-" + f"{self.crit:.2f}", "0", f"{self.crit:.2f}")]
        self._cache = {}
        self.zmax = 3.6
        self.zs = np.linspace(-self.zmax, self.zmax, 181)

    def geom(self):
        e = self.e
        x0, y0 = e["x"] - self.w / 2, e["y"] - self.h / 2
        by = y0 + self.h - 132
        ph = self.h - 330
        px0, px1 = x0 + 60, x0 + self.w - 60
        return x0, y0, by, ph, px0, px1

    def zx(self, z):
        x0, y0, by, ph, px0, px1 = self.geom()
        return px0 + (z + self.zmax) / (2 * self.zmax) * (px1 - px0)

    def zy(self, z):
        x0, y0, by, ph, px0, px1 = self.geom()
        return by - ph * math.exp(-z * z / 2)

    def z_at(self, t):
        e = self.e
        go, hit = e["go"], e["hit"]
        if t < go:
            return 0.0
        if t < hit:
            return _zs(0, self.crit, e["stat"], (t - go) / (hit - go))
        dt = t - hit
        return e["stat"] + 0.09 * math.exp(-dt * 6) * math.sin(dt * 22)

    def head(self, txt):
        if txt not in self._cache:
            self._cache[txt] = sprite_pill(txt, 26, fg=C["gold"], fname="latin", bg=C["plum"], padx=24)
        return self._cache[txt]

    def times(self):
        e, t0 = self.e, self.e.get("t", 0)
        return [(t0 + 0.4, "rise"), (e["shade"], "whoosh"), (e["go"], "sweep"), (e["hit"], "thud"),
                (e["hit"] + 0.35, "ding")]

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        x0, y0, by, ph, px0, px1 = self.geom()
        pc = clamp((t - t0) / 0.45)
        place(frame, self.card, e["x"], e["y"] + (1 - ease_out_cubic(pc)) * 110, pc)
        if pc < 1:
            return
        if self.title:
            place(frame, self.title, x0 + self.w - 44 - self.title.width / 2 + 40, y0 + 52)
        if self.sub:
            place(frame, self.sub, x0 + 44 + self.sub.width / 2 - 40, y0 + 54)
        pa = ease_out_cubic(clamp((t - t0 - 0.2) / 0.5))
        pd = clamp((t - t0 - 0.4) / e.get("draw_dur", 1.5))
        ps = ease_out_cubic(clamp((t - e["shade"]) / 0.7))
        hit = e["hit"]
        flash = math.exp(-(t - hit) * 3.5) if t >= hit else 0.0
        crit = self.crit
        zs = self.zs
        pts = [(self.zx(z), self.zy(z)) for z in zs]
        part, hd = _partial(pts, pd)
        cxm = self.zx(0)

        def fn(d, ox, oy, k):
            P = lambda x, y: ((x - ox) * k, (y - oy) * k)
            # painted fill behind the pen
            if len(part) > 1:
                poly = [P(*q) for q in part] + [P(part[-1][0], by), P(part[0][0], by)]
                d.polygon(poly, fill=rgb(C["purple"])[:3] + (34,))
            # rejection tails swept in from the outside
            if ps > 0:
                zcut = self.zmax - (self.zmax - crit) * ps
                col = rgb(C["pink"])[:3]
                if flash:
                    col = tuple(int(c + (255 - c) * 0.0 + (rgb(C["gold"])[j] - c) * flash * 0.8) for j, c in enumerate(col))
                for sgn in (1, -1):
                    zz = [z for z in zs if z >= zcut] if sgn > 0 else [z for z in zs if z <= -zcut]
                    if len(zz) < 2:
                        continue
                    poly = [P(self.zx(z), self.zy(z)) for z in zz]
                    poly += [P(self.zx(zz[-1]), by), P(self.zx(zz[0]), by)]
                    d.polygon(poly, fill=col + (215,))
                # dashed critical lines dropping in from the top
                for sgn in (1, -1):
                    lx = self.zx(sgn * crit)
                    ytop = by - ph * 0.72
                    yl = ytop + (by - ytop) * (1 - ps)
                    yy = by
                    while yy > yl:
                        d.line([P(lx, yy), P(lx, max(yy - 14, yl))], fill=rgb(C["magenta"]), width=4 * k)
                        yy -= 24
            # axis, drawn out from the centre
            if pa > 0:
                hw = (px1 - px0) / 2 * pa
                d.line([P(cxm - hw, by), P(cxm + hw, by)], fill=rgb("#CFC3D9"), width=5 * k)
                for z in (-crit, 0, crit):
                    if abs(self.zx(z) - cxm) <= hw:
                        d.line([P(self.zx(z), by), P(self.zx(z), by + 12)], fill=rgb("#CFC3D9"), width=4 * k)
            # the curve itself, with a glowing pen head
            if len(part) > 1:
                d.line([P(*q) for q in part], fill=rgb(C["plum"]), width=7 * k, joint="curve")
                if pd < 1 and hd:
                    hx, hy = P(*hd)
                    for r, a in ((26, 70), (14, 255)):
                        d.ellipse([hx - r * k, hy - r * k, hx + r * k, hy + r * k], fill=rgb(C["gold"])[:3] + (a,))
            # ripple from the landing point
            if t >= hit:
                q = clamp((t - hit) / 0.8)
                rx = self.zx(e["stat"])
                r = 20 + 120 * ease_out_cubic(q)
                d.ellipse([(rx - r - ox) * k, (by - r - oy) * k, (rx + r - ox) * k, (by + r - oy) * k],
                          outline=rgb(C["gold"])[:3] + (int(230 * (1 - q)),), width=6 * k)

        _overlay_draw(frame, (x0, y0, x0 + self.w, y0 + self.h), fn)
        # tick labels + tail labels + alpha
        if pa >= 1:
            for z, spr in zip((-crit, 0, crit), self.ticks):
                place(frame, spr, self.zx(z), by + 32)
        if ps > 0:
            for sgn in (1, -1):
                place(frame, self.tail, self.zx(sgn * (crit + self.zmax) / 2 + sgn * 0.05), by + 82, ps)
            place(frame, self.alpha, self.zx(-2.85), by - ph * 0.36, ps)
        if pd >= 1:
            place(frame, self.mid, cxm, by - ph * 0.3, clamp((t - t0 - 0.4 - e.get("draw_dur", 1.5)) / 0.4))
        # the needle
        if t >= e["go"]:
            z = self.z_at(t)
            nx = self.zx(z)
            ytop = by - ph - 52
            pn = clamp((t - e["go"]) / 0.25)

            def fnn(d, ox, oy, k):
                d.line([((nx - ox) * k, (by - oy) * k), ((nx - ox) * k, (ytop + 20 - oy) * k)],
                       fill=rgb(C["gold"])[:3] + (int(255 * pn),), width=6 * k)
                r = 11
                d.ellipse([(nx - r - ox) * k, (by - r - oy) * k, (nx + r - ox) * k, (by + r - oy) * k],
                          fill=rgb(C["plum"]), outline=rgb(C["gold"]), width=4 * k)

            _overlay_draw(frame, (nx - 30, ytop - 10, nx + 30, by + 30), fnn)
            label = f'{e.get("stat_name", "t")} = {abs(z):.2f}'
            hs = self.head(label)
            hx = clamp(nx, x0 + hs.width / 2 + 8, x0 + self.w - hs.width / 2 - 8)
            place(frame, hs, hx, ytop, pn, 1 + 0.18 * (math.exp(-(t - hit) * 6) if t >= hit else 0))
        if t >= hit + 0.3:
            q = clamp((t - hit - 0.3) / 0.45)
            place(frame, self.verdict, self.zx(-2.15), by - ph * 0.62, clamp(q * 2), 0.55 + 0.45 * ease_out_back(q))
        place(frame, self.note, x0 + 44 + self.note.width / 2 - 40, y0 + 88, pa)


class DynTarget:
    """batch-08 `target`: a dartboard of journal quartiles. The rings wipe in clockwise from
    the outside (Q4) to the bullseye (Q1) like a radar sweep, each band labelled as it closes;
    an aiming reticle then glides from band to band with a spring overshoot and locks on
    (the band it holds brightens, the crosshair contracts); finally a dart is thrown from below
    the frame in perspective — big and near, shrinking as it flies — sticks in the chosen band
    with a decaying wobble, a ripple and a flash of that band."""

    def __init__(self, e):
        self.e = e
        self.rings = e["rings"]           # outer -> inner: [label, colour]
        self.n = len(self.rings)
        self.labs = [sprite_text(r[0], "latin", e.get("label_size", 40), color="#FFFFFF",
                                 shadow=True) for r in self.rings]
        self._d = {}

    def radii(self):
        r = self.e["r"]
        return [r * (self.n - i) / self.n for i in range(self.n)]

    def band_point(self, i, ang=-90):
        R = self.radii()
        mid = (R[i] + (R[i + 1] if i + 1 < self.n else 0)) / 2 if i + 1 < self.n else 0
        a = math.radians(ang)
        return self.e["x"] + mid * math.cos(a), self.e["y"] + mid * math.sin(a)

    def ret_at(self, t):
        aims = self.e.get("aims", [])
        if not aims or t < aims[0][0] - 0.6:
            return None
        start = (self.e["x"] + self.e["r"] + 160, self.e["y"] - self.e["r"] * 0.2)
        prev = start
        for i, (ta, bi) in enumerate(aims):
            tgt = self.band_point(bi, aims[i][2] if len(aims[i]) > 2 else -90)
            t_from = ta - 0.6
            if t < ta:
                u = clamp((t - t_from) / 0.6)
                q = ease_out_back(u, 1.4)
                return prev[0] + (tgt[0] - prev[0]) * q, prev[1] + (tgt[1] - prev[1]) * q, 0.0, i - 1
            if i + 1 == len(aims) or t < aims[i + 1][0] - 0.6:
                return tgt[0], tgt[1], t - ta, i
            prev = tgt
        return None

    def times(self):
        e = self.e
        t0, st = e.get("t", 0), e.get("stagger", 0.32)
        out = [(t0 + i * st, "tick") for i in range(self.n)]
        out += [(a[0], "aim") for a in e.get("aims", [])]
        if "throw" in e:
            out += [(e["throw"], "throw"), (e["hit"], "thud")]
        return out

    def dart_state(self, t):
        """(tip_x, tip_y, scale, angle_deg) or None."""
        e = self.e
        if "throw" not in e or t < e["throw"]:
            return None
        lx, ly = self.band_point(e["land"], e.get("land_ang", -60))
        fx, fy = e.get("dart_from", [1200, 2050])
        ang_end = e.get("dart_angle", -128)    # pointing up-left into the board
        if t < e["hit"]:
            u = (t - e["throw"]) / (e["hit"] - e["throw"])
            q = 1 - (1 - u) ** 2.2
            cx, cy = (fx + lx) / 2 + 120, min(fy, ly) - 260
            x = (1 - q) ** 2 * fx + 2 * (1 - q) * q * cx + q * q * lx
            y = (1 - q) ** 2 * fy + 2 * (1 - q) * q * cy + q * q * ly
            s = 3.0 - 2.0 * q
            ang = ang_end + 26 * (1 - q)
            return x, y, s, ang
        dt = t - e["hit"]
        wob = 9 * math.exp(-dt * 4.2) * math.sin(dt * 34)
        return lx, ly, 1.0, ang_end + wob

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        cx, cy, R = e["x"], e["y"], self.radii()
        st = e.get("stagger", 0.32)
        rd = e.get("ring_dur", 0.55)
        ret = self.ret_at(t)
        hold = ret[3] if ret and ret[2] > 0 else -1
        held_band = e["aims"][hold][1] if hold >= 0 and t < e.get("throw", 1e9) - 0.25 else None
        flash = math.exp(-(t - e["hit"]) * 3) if "hit" in e and t >= e["hit"] else 0.0
        pad = 60
        box = (cx - R[0] - pad, cy - R[0] - pad, cx + R[0] + pad, cy + R[0] + pad)

        def fn(d, ox, oy, k):
            # faint halo rings (imagery)
            for j in range(1, 3):
                rr = R[0] + 26 * j
                d.ellipse([(cx - rr - ox) * k, (cy - rr - oy) * k, (cx + rr - ox) * k, (cy + rr - oy) * k],
                          outline=(255, 255, 255, 40 // j), width=3 * k)
            for i, (lab, col) in enumerate(self.rings):
                p = clamp((t - t0 - i * st) / rd)
                if p <= 0:
                    continue
                q = ease_out_cubic(p)
                r = R[i]
                bb = [(cx - r - ox) * k, (cy - r - oy) * k, (cx + r - ox) * k, (cy + r - oy) * k]
                c = rgb(col)[:3]
                if held_band == i:
                    c = tuple(min(255, int(v * 0.75 + 255 * 0.25)) for v in c)
                if flash and i == e.get("land"):
                    c = tuple(int(v + (rgb(C["gold"])[j] - v) * flash * 0.85) for j, v in enumerate(c))
                if q >= 0.999:
                    d.ellipse(bb, fill=c + (255,))
                else:
                    d.pieslice(bb, -90, -90 + 360 * q, fill=c + (255,))
                d.arc(bb, -90, -90 + 360 * q, fill=(255, 255, 255, 230), width=5 * k)
            # bullseye spark
            pb = clamp((t - t0 - self.n * st) / 0.4)
            if pb > 0:
                rr = 6 + 4 * math.sin(t * 6)
                d.ellipse([(cx - rr - ox) * k, (cy - rr - oy) * k, (cx + rr - ox) * k, (cy + rr - oy) * k],
                          fill=(255, 255, 255, int(200 * pb)))
            # ripple on the hit
            if flash:
                lx, ly = self.band_point(e["land"], e.get("land_ang", -60))
                qq = clamp((t - e["hit"]) / 0.9)
                rr = 16 + 170 * ease_out_cubic(qq)
                d.ellipse([(lx - rr - ox) * k, (ly - rr - oy) * k, (lx + rr - ox) * k, (ly + rr - oy) * k],
                          outline=(255, 255, 255, int(220 * (1 - qq))), width=6 * k)

        _overlay_draw(frame, box, fn)
        # band labels (top of each band; Q1 in the centre), pop in as the band closes
        for i, spr in enumerate(self.labs):
            p = clamp((t - t0 - i * st - rd * 0.8) / 0.3)
            if p <= 0:
                continue
            bx, by_ = self.band_point(i, -90)
            sc = (0.55 + 0.45 * ease_out_back(p)) * (1.22 if held_band == i else 1.0)
            place(frame, spr, bx, by_, clamp(p * 2), sc)
        # reticle
        if ret and t < e.get("throw", 1e9) - 0.05:
            rx, ry, held, _ = ret
            fade = clamp((e.get("throw", 1e9) - 0.05 - t) / 0.25)
            lock = 1 - 0.22 * (1 - math.exp(-held * 7)) if held > 0 else 1.0
            rr = 62 * lock
            spin = t * 40

            def fr(d, ox, oy, k):
                col = rgb(C["gold"])[:3] + (int(255 * fade),)
                bb = [(rx - rr - ox) * k, (ry - rr - oy) * k, (rx + rr - ox) * k, (ry + rr - oy) * k]
                for a0 in (0, 90, 180, 270):
                    d.arc(bb, a0 + spin + 12, a0 + spin + 78, fill=col, width=6 * k)
                for a in (0, 90, 180, 270):
                    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                    d.line([((rx + ca * (rr + 4) - ox) * k, (ry + sa * (rr + 4) - oy) * k),
                            ((rx + ca * (rr + 24) - ox) * k, (ry + sa * (rr + 24) - oy) * k)], fill=col, width=5 * k)

            _overlay_draw(frame, (rx - 100, ry - 100, rx + 100, ry + 100), fr)
        # the dart
        ds = self.dart_state(t)
        if ds:
            self._draw_dart(frame, *ds)

    @staticmethod
    def _draw_dart(frame, tx, ty, s, ang):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)          # direction tail -> tip
        nx, ny = -uy, ux
        L = 190 * s
        box = (tx - L - 120 * s, ty - L - 120 * s, tx + L + 120 * s, ty + L + 120 * s)

        def fn(d, ox, oy, k):
            def P(dist, off=0.0):
                return ((tx - ux * dist + nx * off - ox) * k, (ty - uy * dist + ny * off - oy) * k)
            # shadow on the board
            d.line([P(0, 10 * s), P(L, 22 * s)], fill=(20, 4, 30, 90), width=int(12 * s * k))
            # tip
            d.polygon([P(0), P(34 * s, 7 * s), P(34 * s, -7 * s)], fill=(222, 222, 230, 255))
            # barrel
            d.line([P(30 * s), P(86 * s)], fill=rgb(C["plum"]), width=int(18 * s * k))
            for g in range(4):
                d.line([P((38 + g * 12) * s, 9 * s), P((38 + g * 12) * s, -9 * s)], fill=rgb(C["gold"]), width=int(3 * s * k))
            # shaft
            d.line([P(84 * s), P(L - 10 * s)], fill=rgb(C["gold"]), width=int(8 * s * k))
            # flights
            d.polygon([P(L - 70 * s), P(L + 4 * s, 34 * s), P(L + 8 * s, 4 * s)], fill=rgb(C["pink"]))
            d.polygon([P(L - 70 * s), P(L + 4 * s, -34 * s), P(L + 8 * s, -4 * s)], fill=rgb(C["magenta"]))

        _overlay_draw(frame, box, fn)

# ------------------------------------------------------------------ batch-09: seam, glitch, board
def _jag(x, y0, y1, amp, step=38, seed=7):
    """A torn-paper edge: a vertical polyline at x with deterministic jitter."""
    rnd = np.random.default_rng(seed)
    n = int((y1 - y0) / step) + 2
    offs = rnd.uniform(-amp, amp, n)
    return [(x + offs[i], y0 + i * step) for i in range(n)]


class DynSeam:
    """batch-09 `seam`: a split screen that is torn open live. A jagged tear runs down the
    frame from top to bottom (draw-on), splitting it into two worlds with their own tint;
    a knob with two arrows sits on the tear. The tear's x is keyframed (`keys` [[t, x], ...]),
    so it can *push*: one world sweeps across and swallows the other. Elements tagged
    `"side": "L"` / `"R"` in the same scene are clipped live to their own half (the engine
    renders each side on its own layer and masks it at the tear), so content on the losing
    side is physically shoved out of frame rather than faded."""

    def __init__(self, e):
        self.e = e
        self.knob = None

    def x_at(self, t):
        keys = self.e.get("keys", [[0, RW / 2]])
        if t <= keys[0][0]:
            return keys[0][1]
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                u = (t - a[0]) / max(b[0] - a[0], 1e-6)
                u = u * u * u * (u * (u * 6 - 15) + 10)       # smootherstep: a heavy, confident push
                return a[1] + (b[1] - a[1]) * u
        return keys[-1][1]

    def times(self):
        e = self.e
        out = [(e.get("t", 0), "rip")]
        keys = e.get("keys", [])
        for a, b in zip(keys, keys[1:]):
            if a[1] != b[1]:
                out.append((a[0], "whoosh"))
                out.append((b[0] - 0.05, "hit"))
        return out

    def progress(self, t):
        return ease_out_cubic(clamp((t - self.e.get("t", 0)) / self.e.get("draw", 0.6)))

    def draw(self, frame, t):
        """Under-layer: the two tints (texture stays visible through them)."""
        e = self.e
        if t < e.get("t", 0):
            return
        p = self.progress(t)
        x = self.x_at(t)
        a = clamp(p * 1.5)
        lt, rt = rgb(e.get("left_tint", C["night"]))[:3], rgb(e.get("right_tint", C["purple"]))[:3]
        lay = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        xi = int(max(0, min(RW, x)))
        if xi > 0:
            d.rectangle([0, 0, xi, RH], fill=lt + (int(e.get("left_alpha", 120) * a),))
        if xi < RW:
            d.rectangle([xi, 0, RW, RH], fill=rt + (int(e.get("right_alpha", 70) * a),))
        frame.alpha_composite(lay)

    def draw_top(self, frame, t):
        """Over-layer: the tear itself (glow + bright core) and the knob."""
        e = self.e
        if t < e.get("t", 0):
            return
        p = self.progress(t)
        x = self.x_at(t)
        if x < -40 or x > RW + 40:
            return
        pts = _jag(x, -40, RH + 40, e.get("jag", 9), seed=e.get("seed", 9))
        pts, _ = _partial(pts, p)
        if len(pts) < 2:
            return

        def fn(d, ox, oy, k):
            P = [((px - ox) * k, (py - oy) * k) for px, py in pts]
            d.line(P, fill=(255, 255, 255, 40), width=46 * k, joint="curve")
            d.line(P, fill=rgb(e.get("glow", C["gold"]))[:3] + (110,), width=18 * k, joint="curve")
            d.line(P, fill=(255, 255, 255, 255), width=6 * k, joint="curve")

        _overlay_draw(frame, (x - 60, 0, x + 60, RH), fn)
        # knob, after the tear has run past it
        ky = e.get("knob_y", 760)
        kp = clamp((t - e.get("t", 0) - e.get("draw", 0.6) * 0.8) / 0.35)
        if kp > 0 and "knob" not in e.get("hide", []):
            r = 46 * (0.6 + 0.4 * ease_out_back(kp))
            spin = 6 * math.sin(t * 3)

            def fk(d, ox, oy, k):
                cx, cy = (x - ox) * k, (ky - oy) * k
                d.ellipse([cx - (r + 8) * k, cy - (r + 8) * k, cx + (r + 8) * k, cy + (r + 8) * k], fill=(255, 255, 255, 235))
                d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], fill=rgb(C["plum"]))
                for sgn in (-1, 1):
                    tx = cx + sgn * 20 * k + sgn * spin * 0.5 * k
                    d.polygon([(tx + sgn * 14 * k, cy), (tx - sgn * 4 * k, cy - 15 * k), (tx - sgn * 4 * k, cy + 15 * k)],
                              fill=rgb(C["gold"]))

            _overlay_draw(frame, (x - 70, ky - 70, x + 70, ky + 70), fk)


def glitch_place(frame, spr, x, y, t, e):
    """batch-09 `glitch` animation: the element arrives in a burst of digital interference —
    RGB channels split apart, horizontal slices tear sideways — then holds still, and
    re-glitches at each time in `bursts`. Used for the side of a split screen that went wrong."""
    t0 = e.get("t", 0)
    if t < t0:
        return
    hits = [t0] + list(e.get("bursts", []))
    burst = 0.0
    for b in hits:
        if b <= t < b + e.get("burst_dur", 0.32):
            burst = 1 - (t - b) / e.get("burst_dur", 0.32)
    al = clamp((t - t0) / 0.12)
    if burst <= 0:
        place(frame, spr, x, y, al)
        return
    rnd = np.random.default_rng(int(t * 30) * 7 + int(x))
    amp = e.get("amp", 26) * burst
    arr = np.asarray(spr)
    a = arr[..., 3]
    for ch, dx, col in ((0, amp, (255, 40, 90)), (2, -amp, (40, 230, 255))):
        ghost = np.zeros_like(arr)
        ghost[..., 0], ghost[..., 1], ghost[..., 2] = col
        ghost[..., 3] = (a * 0.55).astype("uint8")
        place(frame, Image.fromarray(ghost, "RGBA"), x + dx, y + rnd.uniform(-4, 4) * burst, al)
    # sliced, displaced copy of the sprite itself
    h = spr.height
    out = Image.new("RGBA", (spr.width + 80, h), (0, 0, 0, 0))
    cuts = sorted(rnd.integers(0, h, 5).tolist()) + [h]
    y_prev = 0
    for c_ in cuts:
        if c_ <= y_prev:
            continue
        band = spr.crop((0, y_prev, spr.width, c_))
        out.alpha_composite(band, (int(40 + rnd.uniform(-1, 1) * amp * 1.4), y_prev))
        y_prev = c_
    place(frame, out, x, y, al)


def _felt(seed=3):
    """Full-bleed pinboard felt in the brand's plum: woven noise + diagonal nap, strongest at
    the edges like every other background (no flat band, no frame)."""
    rnd = np.random.default_rng(seed)
    base = np.asarray(linear_gradient((RW, RH), [C["night"], "#3A1250", C["plum"]], 115).convert("RGB"),
                      dtype=np.float32)
    nz = rnd.normal(0, 1, (RH // 2 + 1, RW // 2 + 1)).astype(np.float32)
    nz = np.kron(nz, np.ones((2, 2), dtype=np.float32))[:RH, :RW]
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    weave = np.sin((xx + yy) * 0.9) * np.sin((xx - yy) * 0.9)
    tex = 9 * nz + 6 * weave
    out = base + tex[..., None]
    # fibres
    img = Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(900):
        x0, y0 = rnd.uniform(0, RW), rnd.uniform(0, RH)
        ang = rnd.uniform(0, math.pi)
        L = rnd.uniform(8, 26)
        d.line([(x0, y0), (x0 + L * math.cos(ang), y0 + L * math.sin(ang))],
               fill=(255, 255, 255, int(rnd.uniform(10, 34))), width=1)
    return img


def sprite_pincard(title, sub, band, w=236, h=150, gold=False):
    """An index card for the investigation board: coloured band, title, one line of detail,
    two ruled lines."""
    W2, H2, pad = w * SS, h * SS, 30 * SS
    img = Image.new("RGBA", (W2 + 2 * pad, H2 + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([pad + 6 * SS, pad + 12 * SS, pad + W2, pad + H2 + 10 * SS], 10 * SS, fill=150)
    img.paste((14, 2, 22, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(9 * SS)))
    d = ImageDraw.Draw(img)
    fill = rgb(C["gold"]) if gold else (253, 250, 244, 255)
    d.rounded_rectangle([pad, pad, pad + W2, pad + H2], 10 * SS, fill=fill)
    d.rounded_rectangle([pad, pad, pad + W2, pad + 26 * SS], 10 * SS, fill=rgb(band))
    d.rectangle([pad, pad + 14 * SS, pad + W2, pad + 26 * SS], fill=rgb(band))
    ink = rgb(C["plum"]) if not gold else rgb(C["night"])
    k = h / 150.0
    ft = font("kufi", (30 if not gold else 31) * k, 900)
    fs = font("almarai-xb", 22 * k)
    cx = pad + W2 / 2
    if title:
        d.text((cx, pad + 66 * k * SS), title, font=ft, fill=ink, anchor="mm", **_kw(title))
    if sub:
        d.text((cx, pad + 106 * k * SS), sub, font=fs, fill=ink if gold else rgb(C["muted"]), anchor="mm", **_kw(sub))
    rows = (1,) if title else (0.35, 0.55, 0.75, 0.92)
    for fr in rows:
        yy = pad + (130 * k * SS if title else H2 * fr)
        d.line([(pad + 24 * SS, yy), (pad + W2 - 24 * SS, yy)],
               fill=(200, 186, 210, 255) if not gold else (150, 100, 20, 255), width=2 * SS)
    return _finish(img)


class DynBoard:
    """batch-09 `board`: an investigation board. Index cards (one per previous study) are
    pinned onto full-bleed felt: each drops in from above and swings on its pin with a
    damped wobble before settling; cards then slide across the board between keyframes
    (`keys` [[t, x, y, rot], ...]) to regroup by theme. Red yarn is strung pin to pin — drawn
    on with a hanging catenary sag that *twangs* (a decaying vibration) the moment it is
    tied off. An empty, dashed slot with a throbbing '؟' waits on the board until the last
    card — the research gap — slams into it, and every string can be tied to it."""

    def __init__(self, e):
        self.e = e
        self.cards = {}
        for c in e["cards"]:
            self.cards[c["id"]] = dict(c, spr=sprite_pincard(c["title"], c["sub"], c.get("band", C["purple"]),
                                                            c.get("w", 236), c.get("h", 150), c.get("gold", False)))
        g = e.get("gap")
        if g:
            self.cards["gap"] = dict(id="gap", keys=[[g["fill"], g["x"], g["y"], g.get("rot", -2)]], slam=True,
                                     spr=sprite_pincard(g["title"], g["sub"], C["pink"], g.get("w", 262), g.get("h", 168), gold=True))
        self.felt = _felt(e.get("seed", 3)) if e.get("felt", True) else None
        self._rot = {}

    # -- geometry
    def card_state(self, cid, t):
        """(x, y, rot, alpha, scale) of a card at t, or None before it arrives."""
        c = self.cards[cid]
        keys = c["keys"]
        t0 = keys[0][0]
        if t < t0:
            return None
        if c.get("slam"):
            u = clamp((t - t0) / 0.3)
            q = u ** 2.2
            sc = 2.3 + (1 - 2.3) * q
            dt = t - t0 - 0.3
            rot = keys[0][3] + (6 * math.exp(-dt * 5) * math.sin(dt * 15) if dt > 0 else 0)
            return keys[0][1], keys[0][2], rot, clamp(u * 3), sc
        # drop in from above, swing on the pin
        if t < t0 + 0.38:
            u = (t - t0) / 0.38
            q = ease_out_back(u, 1.6)
            return keys[0][1], keys[0][2] - (1 - q) * 520, keys[0][3] + (1 - u) * 18, clamp(u * 3), 1.0
        # slide between keys (0.55 s ending at each key time)
        x, y, r = keys[0][1], keys[0][2], keys[0][3]
        land = t0 + 0.38
        for k in keys[1:]:
            mv0 = k[0] - c.get("move", 0.6)
            if t < mv0:
                break
            if t < k[0]:
                u = (t - mv0) / max(k[0] - mv0, 1e-6)
                u = u * u * (3 - 2 * u)
                return x + (k[1] - x) * u, y + (k[2] - y) * u - 40 * math.sin(math.pi * u), r + (k[3] - r) * u + \
                    4 * math.sin(math.pi * u), 1.0, 1.0 + 0.06 * math.sin(math.pi * u)
            x, y, r, land = k[1], k[2], k[3], k[0]
        dt = t - land
        return x, y, r + 9 * math.exp(-dt * 4.5) * math.sin(dt * 13), 1.0, 1.0

    def pin_xy(self, cid, t, anchor="pin"):
        s = self.card_state(cid, t)
        g = self.e.get("gap")
        if not s and cid == "gap" and g and t >= g["t"]:
            return g["x"], g["y"] - g.get("h", 168) / 2 + 16          # yarn can be tied to the empty slot
        if not s:
            return None
        c = self.cards[cid]
        h = c.get("h", 150) if cid != "gap" else self.e["gap"].get("h", 168)
        x, y, rot, _, sc = s
        a = math.radians(-rot)
        dy = -h / 2 + 16 if anchor == "pin" else h / 2 - 6     # "bottom": tied under the card's lower edge
        return x - dy * math.sin(a) * sc, y + dy * math.cos(a) * sc

    def times(self):
        out = []
        for cid, c in self.cards.items():
            if cid == "gap":
                continue
            out.append((c["keys"][0][0] + 0.3, "pin"))
            for k in c["keys"][1:]:
                out.append((k[0] - c.get("move", 0.6), "flick"))
        for s in self.e.get("strings", []):
            out.append((s["t"] + s.get("dur", 0.45), "twang"))
        g = self.e.get("gap")
        if g:
            out.append((g["t"], "aim"))
            out.append((g["fill"] + 0.28, "hit"))
        return out

    def _rot_spr(self, cid, rot, sc):
        key = (cid, round(rot * 2) / 2, round(sc, 2))
        if key not in self._rot:
            if len(self._rot) > 1500:
                self._rot.clear()
            spr = self.cards[cid]["spr"]
            if abs(sc - 1) > 0.005:
                spr = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.BILINEAR)
            self._rot[key] = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
        return self._rot[key]

    def _string_pts(self, a, b, t, s):
        dist = math.dist(a, b)
        sag = s.get("sag", 0.10) * dist + 14
        tie = s["t"] + s.get("dur", 0.45)
        if t > tie:
            dt = t - tie
            sag *= 1 + 0.55 * math.exp(-dt * 5.5) * math.sin(dt * 34)
        pts = []
        for i in range(25):
            u = i / 24
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)))
        return pts

    def draw(self, frame, t):
        e = self.e
        if t < e.get("t", 0):
            return
        if self.felt is not None:
            frame.alpha_composite(self.felt)
        # gap slot (dashed, throbbing question mark) until it is filled
        g = e.get("gap")
        if g and g["t"] <= t < g["fill"] + 0.3:
            p = clamp((t - g["t"]) / 0.4)
            thr = 0.5 + 0.5 * math.sin((t - g["t"]) * 7)
            w2, h2 = g.get("w", 262) / 2, g.get("h", 168) / 2

            def fg(d, ox, oy, k):
                x0, y0, x1, y1 = (g["x"] - w2 - ox) * k, (g["y"] - h2 - oy) * k, (g["x"] + w2 - ox) * k, (g["y"] + h2 - oy) * k
                d.rounded_rectangle([x0, y0, x1, y1], 14 * k, fill=(255, 194, 26, int((18 + 40 * thr) * p)))
                col = (255, 194, 26, int(255 * p))
                for side in range(4):
                    L = (x1 - x0) if side in (0, 2) else (y1 - y0)
                    n = int(L / (26 * k))
                    for i in range(n):
                        if i % 2:
                            continue
                        u0, u1 = i / n, (i + 1) / n
                        if side == 0:
                            seg = [(x0 + L * u0, y0), (x0 + L * u1, y0)]
                        elif side == 2:
                            seg = [(x0 + L * u0, y1), (x0 + L * u1, y1)]
                        elif side == 1:
                            seg = [(x1, y0 + L * u0), (x1, y0 + L * u1)]
                        else:
                            seg = [(x0, y0 + L * u0), (x0, y0 + L * u1)]
                        d.line(seg, fill=col, width=5 * k)

            _overlay_draw(frame, (g["x"] - w2 - 10, g["y"] - h2 - 10, g["x"] + w2 + 10, g["y"] + h2 + 10), fg)
            qs = getattr(self, "_q", None)
            if qs is None:
                qs = self._q = sprite_text("؟", "kufi", 96, 900, C["gold"], shadow=True)
            place(frame, qs, g["x"], g["y"] - 6, p, 0.9 + 0.18 * thr)
        # cards, in order (gap last)
        for cid in list(self.cards):
            st = self.card_state(cid, t)
            if not st:
                continue
            x, y, rot, al, sc = st
            place(frame, self._rot_spr(cid, rot, sc), x, y, al)
        # yarn runs over the cards, pin to pin
        for s in e.get("strings", []):
            if t < s["t"]:
                continue
            a, b = self.pin_xy(s["from"], t, s.get("from_anchor", "pin")), self.pin_xy(s["to"], t, s.get("to_anchor", "pin"))
            if not a or not b:
                continue
            pts = self._string_pts(a, b, t, s)
            p = ease_out_cubic(clamp((t - s["t"]) / s.get("dur", 0.45)))
            part, head = _partial(pts, p)
            if len(part) < 2:
                continue
            xs, ys = [q[0] for q in part], [q[1] for q in part]
            col = rgb(s.get("color", "#E0264E"))[:3]

            def fs(d, ox, oy, k, part=part, col=col):
                P = [((px - ox) * k, (py - oy) * k) for px, py in part]
                d.line([(x + 3 * k, y + 6 * k) for x, y in P], fill=(10, 0, 16, 90), width=8 * k, joint="curve")
                d.line(P, fill=col + (255,), width=7 * k, joint="curve")
                d.line(P, fill=(255, 255, 255, 70), width=2 * k, joint="curve")

            _overlay_draw(frame, (min(xs) - 20, min(ys) - 20, max(xs) + 20, max(ys) + 24), fs)
        # pins on top of strings and cards
        for cid in self.cards:
            pp = self.pin_xy(cid, t)
            if not pp:
                continue
            col = rgb(self.cards[cid].get("pin", C["pink"] if cid != "gap" else C["green"]))[:3]

            def fp(d, ox, oy, k, pp=pp, col=col):
                cx, cy = (pp[0] - ox) * k, (pp[1] - oy) * k
                d.ellipse([cx - 13 * k, cy - 9 * k, cx + 15 * k, cy + 17 * k], fill=(10, 0, 16, 110))
                d.ellipse([cx - 13 * k, cy - 13 * k, cx + 13 * k, cy + 13 * k], fill=col + (255,))
                d.ellipse([cx - 6 * k, cy - 8 * k, cx + 1 * k, cy - 1 * k], fill=(255, 255, 255, 190))

            _overlay_draw(frame, (pp[0] - 22, pp[1] - 22, pp[0] + 26, pp[1] + 30), fp)


def _smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def sprite_sheetpage(sh, w, h):
    """batch-10: one page of the `peel` stack, in three layers so its marks can animate after
    it is uncovered: paper (with tag, title, margin guides), the per-line boxes (highlight
    rectangles / tick and label positions) and the text on top."""
    paper = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(paper)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=rgb(sh.get("paper", "#FFFDF8")))
    # faint ruled lines (a real thesis page), quiet enough to sit behind text
    for yy in range(sh.get("y0", 236) + 34, h - 30, 92):
        d.line([(46, yy), (w - 46, yy)], fill=(232, 224, 238, 255), width=2)
    if sh.get("guides"):
        for gx in (54, w - 54):
            for yy in range(24, h - 24, 22):
                d.line([(gx, yy), (gx, yy + 11)], fill=rgb(C["pink"])[:3] + (200,), width=3)
        for gy in (30, h - 30):
            for xx in range(24, w - 24, 22):
                d.line([(xx, gy), (xx + 11, gy)], fill=rgb(C["pink"])[:3] + (200,), width=3)
    text = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lines = []
    if sh.get("tag"):
        tg = sprite_pill(sh["tag"], 26, bg=sh.get("tag_bg", C["purple"]), padx=26)
        paper.alpha_composite(tg, (w - 40 - tg.width + 6, 22))
    if sh.get("title"):
        ts = sprite_text(sh["title"], "kufi", sh.get("title_size", 40), 900, sh.get("title_color", C["plum"]), shadow=False)
        text.alpha_composite(ts, (w - 56 - ts.width + 40, sh.get("title_y", 128) - ts.height // 2))
    if sh.get("cta"):
        lg = sprite_logo(sh.get("logo_w", 150))
        text.alpha_composite(lg, ((w - lg.width) // 2, 40))
        yy = 40 + lg.height + 10
        for ln in sh.get("lines", []):
            s_ = sprite_text(ln["text"], ln.get("font", "kufi"), ln.get("size", 44), ln.get("wght", 900),
                             ln.get("color", C["plum"]), shadow=False)
            text.alpha_composite(s_, ((w - s_.width) // 2, yy - 40))
            yy += ln.get("gap", 70)
        if sh.get("chips"):
            sprs = [sprite_pill(c_, 28, bg=col, padx=28) for c_, col in zip(sh["chips"], [C["purple"], C["magenta"], C["orange"], C["pink"]])]
            tot = sum(s_.width for s_ in sprs) - 10 * (len(sprs) - 1)
            xx = (w + tot) // 2
            for s_ in sprs:
                xx -= s_.width
                text.alpha_composite(s_, (xx, yy - 18))
                xx += 10
            yy += 96
        wa = sprite_whatsapp(sh.get("wa_scale", 0.84))
        text.alpha_composite(wa, ((w - wa.width) // 2, yy - 6))
        return paper, text, lines
    y = sh.get("y0", 236)
    for ln in sh.get("lines", []):
        s_ = sprite_text(ln["text"], ln.get("font", "almarai-xb"), ln.get("size", 35), None,
                         ln.get("color", C["ink"]), shadow=False)
        right = w - 64 - (54 if ln.get("tick") else 0)
        x0 = right - (s_.width - 80)
        text.alpha_composite(s_, (int(x0 - 40), int(y - s_.height / 2)))
        info = dict(ln, box=(x0 - 12, y - 26, right + 12, y + 28), y=y, right=w - 64)
        if ln.get("label"):
            lb = sprite_pill(ln["label"], 25, bg=ln.get("hl_col", C["pink"]), padx=18)
            info["label_spr"] = lb
        if ln.get("src"):
            info["src_spr"] = sprite_pill(ln["src"], 22, fname="latin", bg=ln.get("hl_col", C["pink"]), padx=14)
        lines.append(info)
        y += ln.get("gap", 92)
    return paper, text, lines


class DynPeel:
    """batch-10 `peel`: a stack of pages whose top page is peeled back live, corner first, to
    uncover the layer beneath — a true page fold, not a fade: the corner travels across the
    sheet, the fold line is the perpendicular bisector of corner→fingertip, the folded flap
    is the page's own back (mirrored ghost of its print, creased dark at the fold) laid over
    the front, it throws a soft shadow onto the page below, and the uncovered page gets a
    contact shadow along the fold. `peels` [[t, dur, corner], ...] with corner bl/br/tl/tr;
    `teases` [[t, amount, dur]] lift a corner and let it drop back (the hook's "look
    underneath" beat). Once uncovered, each page's marks play in: highlighter strokes sweep
    across a line (RTL), source numbers pop, labels slide in, green ticks draw on."""

    def __init__(self, e):
        self.e = e
        self.w, self.h = int(e.get("w", 820)), int(e.get("h", 660))
        self.x0, self.y0 = int(e["x"] - self.w / 2), int(e["y"] - self.h / 2)
        self.pages = [sprite_sheetpage(sh, self.w, self.h) for sh in e["sheets"]]
        self.peels = e.get("peels", [])
        self.teases = e.get("teases", [])
        self._cache = {}
        yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
        self.xx, self.yy = xx, yy
        # shadow card under the stack
        sh = Image.new("RGBA", (self.w + 120, self.h + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([60, 74, self.w + 60, self.h + 74], 22, fill=(10, 0, 20, 150))
        self.shadow = sh.filter(ImageFilter.GaussianBlur(24))
        # peeled pages drop into a discard pile below the stack: the page's back only (its print
        # shows through mirrored and faint, never readable) -- imagery for the lower third
        self.pile = []
        if e.get("pile"):
            k = e.get("pile_scale", 0.5)
            pw, ph = int(self.w * k), int(self.h * k)
            for i, (pt0, pdur, *rest) in enumerate(self.peels):
                pg = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
                sdw = Image.new("L", pg.size, 0)
                ImageDraw.Draw(sdw).rounded_rectangle([24, 30, pw + 24, ph + 30], 12, fill=150)
                pg.paste((10, 0, 20, 255), (0, 0), sdw.filter(ImageFilter.GaussianBlur(10)))
                bk = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
                ImageDraw.Draw(bk).rounded_rectangle([0, 0, pw - 1, ph - 1], 12, fill=(244, 238, 249, 255))
                ghost = self.pages[i][0].copy()
                ghost.alpha_composite(self.pages[i][1])
                ghost = _mul_alpha(ghost.transpose(Image.FLIP_LEFT_RIGHT).resize((pw, ph), Image.BILINEAR), 0.09)
                bk.alpha_composite(ghost)
                pg.alpha_composite(bk, (20, 20))
                slot = e["pile"][i % len(e["pile"])]
                self.pile.append(dict(t=pt0 + pdur * 0.78, spr=pg, x=slot[0], y=slot[1], rot=slot[2]))

    def times(self):
        out = [(p[0] + 0.05, "peel") for p in self.peels]
        out += [(tz[0], "flick") for tz in self.teases]
        for i in range(1, len(self.pages)):
            r = self.reveal_t(i)
            for j, ln in enumerate(self.pages[i][2]):
                if ln.get("tick"):
                    out.append((r + 0.35 + j * 0.28 + 0.1, "tick"))
                elif ln.get("hl"):
                    out.append((r + 0.35 + j * 0.28, "pen"))
        return out

    def reveal_t(self, i):
        if i == 0:
            return self.e.get("t", 0)
        p = self.peels[i - 1]
        return p[0] + p[1] * 0.55

    def page_img(self, i, t):
        """Page i with its marks animated relative to the moment it was uncovered."""
        paper, text, lines = self.pages[i]
        lt = t - self.reveal_t(i) - 0.35
        done = lt > 0.28 * len(lines) + 0.8
        key = (i, "done" if done else round(lt, 3))
        if key in self._cache:
            return self._cache[key]
        img = paper.copy()
        d = ImageDraw.Draw(img)
        top = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for j, ln in enumerate(lines):
            q = clamp((lt - j * 0.28) / 0.4) if not done else 1.0
            if q <= 0:
                continue
            x0, y0, x1, y1 = ln["box"]
            if ln.get("hl"):
                xa = x1 - (x1 - x0) * ease_out_cubic(q)
                d.rounded_rectangle([xa, y0, x1, y1], 8, fill=rgb(ln["hl"]))
            if ln.get("tick"):
                cx, cy, r = ln["right"] - 18, ln["y"], 20
                qq = ease_out_back(q)
                rr = r * qq
                td = ImageDraw.Draw(top)
                td.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgb(C["green"]))
                if q > 0.4:
                    u = clamp((q - 0.4) / 0.6)
                    pts = [(cx - 9, cy + 1), (cx - 2, cy + 8), (cx + 10, cy - 7)]
                    seg = pts[:2] if u < 0.45 else pts
                    if u < 0.45:
                        k = u / 0.45
                        seg = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * k, pts[0][1] + (pts[1][1] - pts[0][1]) * k)]
                    else:
                        k = (u - 0.45) / 0.55
                        seg = [pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * k, pts[1][1] + (pts[2][1] - pts[1][1]) * k)]
                    td.line(seg, fill=(255, 255, 255, 255), width=5, joint="curve")
            if ln.get("wave"):
                xa = x1 - (x1 - x0) * ease_out_cubic(q)
                pts = [(xx, y1 + 2 + 4 * math.sin(xx * 0.45)) for xx in np.arange(x1, xa, -3)]
                if len(pts) > 1:
                    d.line(pts, fill=rgb(C["pink"]), width=3)
            if "src_spr" in ln:
                s_ = ln["src_spr"]
                sc = ease_out_back(clamp((q - 0.3) / 0.7))
                if sc > 0.05:
                    s2 = s_.resize((max(1, int(s_.width * sc)), max(1, int(s_.height * sc))), Image.BILINEAR)
                    top.alpha_composite(s2, (int(ln["box"][0] - 14 - s_.width / 2 - s2.width / 2),
                                             int(ln["y"] - s2.height / 2)))
            if "label_spr" in ln:
                s_ = ln["label_spr"]
                u = ease_out_cubic(clamp((q - 0.4) / 0.6))
                if u > 0.02:
                    lx = 40 + (1 - u) * 60
                    top.alpha_composite(_mul_alpha(s_, u), (int(lx), int(ln["y"] - s_.height / 2)))
        img.alpha_composite(text)
        img.alpha_composite(top)
        if len(self._cache) > 64:
            self._cache.clear()
        self._cache[key] = img
        return img

    def _peel_state(self, t):
        """(index of the page on top, fold progress 0..1 or None, corner)."""
        top = 0
        for i, (t0, dur, *rest) in enumerate(self.peels):
            if t >= t0 + dur:
                top = i + 1
            elif t >= t0:
                u = (t - t0) / dur
                u = u * u * (3 - 2 * u)
                return i, 0.02 + u * 0.98, rest[0] if rest else "bl"
        for t0, amt, dur in self.teases:
            if t0 <= t < t0 + dur:
                u = (t - t0) / dur
                return top, amt * math.sin(math.pi * u) ** 1.2, "bl"
        return top, None, None

    def draw(self, frame, t):
        e = self.e
        if t < e.get("t", 0):
            return
        a = clamp((t - e.get("t", 0)) / 0.25)
        for pl in self.pile:
            q = (t - pl["t"]) / 0.55
            if q <= 0:
                continue
            u = ease_out_back(clamp(q), 1.2)
            y = e["y"] + (pl["y"] - e["y"]) * u
            x = e["x"] + (pl["x"] - e["x"]) * u
            rot = pl["rot"] * u + (1 - clamp(q)) * 40 * (1 if pl["rot"] > 0 else -1)
            place(frame, pl["spr"].rotate(-rot, resample=Image.BICUBIC, expand=True), x, y, clamp(q * 3))
        top, p, corner = self._peel_state(t)
        n_left = len(self.pages) - top
        frame.alpha_composite(_mul_alpha(self.shadow, a), (self.x0 - 60, self.y0 - 60))
        # paper edges of the pages still waiting underneath (a real stack)
        for k in range(min(n_left - 1, 3), 0, -1):
            edge = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            ImageDraw.Draw(edge).rounded_rectangle([0, 0, self.w - 1, self.h - 1], 18,
                                                   fill=(236 - 14 * k, 228 - 14 * k, 240 - 12 * k, 255))
            frame.alpha_composite(_mul_alpha(edge, a), (self.x0 + 7 * k, self.y0 + 8 * k))
        if p is None:
            frame.alpha_composite(_mul_alpha(self.page_img(top, t), a), (self.x0, self.y0))
            return
        under = self.page_img(top + 1, t) if top + 1 < len(self.pages) else None
        front = self.page_img(top, t)
        x0, y0, w, h = self.x0, self.y0, self.w, self.h
        cs = {"bl": ((x0, y0 + h), (x0 + w, y0)), "br": ((x0 + w, y0 + h), (x0, y0)),
              "tl": ((x0, y0), (x0 + w, y0 + h)), "tr": ((x0 + w, y0), (x0, y0 + h))}[corner]
        c = np.array(cs[0], dtype=np.float32)
        far = np.array(cs[1], dtype=np.float32)
        diag = float(np.linalg.norm(far - c))
        n = (far - c) / diag
        dist_q = p * diag * 2.25
        m = c + n * dist_q / 2
        mdotn = float(m @ n)
        # signed distance of every pixel from the fold line (+ = side that stays put)
        sd = self.xx * n[0] + self.yy * n[1] - mdotn
        if under is not None:
            frame.alpha_composite(under, (x0, y0))
            # contact shadow on the uncovered page, just beyond the fold
            cs_a = (np.exp(-np.clip(-sd, 0, None) / 46.0) * (sd < 0) * 120).astype("uint8")
            sha = Image.new("RGBA", (RW, RH), (24, 4, 34, 0))
            ul = Image.new("L", (RW, RH), 0)
            ul.paste(under.getchannel("A"), (x0, y0))
            sha.putalpha(Image.fromarray(np.minimum(cs_a, np.asarray(ul))))
            frame.alpha_composite(sha)
        # front page, cut at the fold
        layer = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
        layer.paste(front, (x0, y0))
        keep = (sd >= 0)
        la = np.asarray(layer.getchannel("A"))
        layer.putalpha(Image.fromarray((la * keep).astype("uint8")))
        frame.alpha_composite(layer)
        # the flap: the page's back, reflected across the fold
        back = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
        bk = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(bk).rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=(246, 240, 250, 255))
        ghost = _mul_alpha(front, 0.10)
        bk.alpha_composite(ghost)
        back.paste(bk, (x0, y0))
        A = (1 - 2 * n[0] * n[0], -2 * n[0] * n[1], 2 * mdotn * n[0],
             -2 * n[0] * n[1], 1 - 2 * n[1] * n[1], 2 * mdotn * n[1])
        flap = back.transform((RW, RH), Image.AFFINE, A, resample=Image.BILINEAR)
        fa = np.asarray(flap.getchannel("A")).astype(np.float32) * (sd > 0)
        fade = 1.0 - clamp((p - 0.82) / 0.18)
        fa *= fade
        # soft shadow the lifted flap throws onto the page below it
        shm = Image.fromarray((fa * 0.45).astype("uint8")).filter(ImageFilter.GaussianBlur(16))
        shl = Image.new("RGBA", (RW, RH), (20, 2, 30, 0))
        shl.putalpha(shm)
        frame.alpha_composite(shl, (int(-n[0] * 10), int(-n[1] * 10 + 8)))
        # crease shading: darker right at the fold, brightening towards the flap's tip
        shade = 0.80 + 0.20 * np.clip(sd / 140.0, 0, 1)
        arr = np.asarray(flap).astype(np.float32)
        arr[..., :3] *= shade[..., None]
        arr[..., 3] = fa
        frame.alpha_composite(Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGBA"))


def sprite_block(text, w, h, col, num=None, bad=False):
    """batch-10: one slab of the `stack` tower — a brand-coloured block with a visible
    thickness (darker underside), a number disc and its label; a 'bad' block is grey-violet
    with a red cross badge."""
    dep = 16
    img = Image.new("RGBA", (w * SS, (h + dep) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = rgb("#8F7F9C") if bad else rgb(col)
    dark = tuple(int(v * 0.62) for v in base[:3]) + (255,)
    d.rounded_rectangle([0, dep * SS, w * SS - 1, (h + dep) * SS - 1], 18 * SS, fill=dark)
    face = Image.new("L", img.size, 0)
    ImageDraw.Draw(face).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], 18 * SS, fill=255)
    stops = ["#9C8CA8", "#7E6E8C"] if bad else [col, _shade(col, 0.82)]
    g = linear_gradient(img.size, stops, 0)
    img.paste(g, (0, 0), face)
    d = ImageDraw.Draw(img)
    d.line([(24 * SS, 7 * SS), (w * SS - 24 * SS, 7 * SS)], fill=(255, 255, 255, 90), width=3 * SS)
    cx, cy = (w - h / 2) * SS, h / 2 * SS
    r = (h / 2 - 14) * SS
    if bad:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb("#E0315B"))
        k = r * 0.45
        d.line([(cx - k, cy - k), (cx + k, cy + k)], fill="#FFFFFF", width=6 * SS)
        d.line([(cx - k, cy + k), (cx + k, cy - k)], fill="#FFFFFF", width=6 * SS)
    elif num:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
        d.text((cx, cy + 2 * SS), num, font=font("latin", 30), fill=rgb(col), anchor="mm")
    f, _ = _fit_font(text, "kufi", 42, (w - h - 50), 900)
    d.text((cx - r - 22 * SS, cy), text, font=f, fill="#FFFFFF", anchor="rm", **_kw(text))
    return _finish(img)


def _shade(col, k):
    r, g, b, _ = rgb(col)
    return "#%02X%02X%02X" % (int(r * k), int(g * k), int(b * k))


class DynStack:
    """batch-10 `stack`: a tower built under gravity. Each block falls in from above the frame
    (accelerating, y ~ t²), lands with a squash-and-stretch and a damped rebound while the
    blocks under it compress for a beat; widths taper so the tower reads as a pyramid. A
    `bad` block lands crooked and offset, wobbles with a growing rock, then tips over its
    edge and tumbles away under gravity (fading as it leaves the safe zone) while the tower
    shudders. A `crown` (the WhatsApp pill) can drop onto the top as the final piece.
    Blocks: {"text", "color", "num", "t", "bad", "side"}; `base` = y of the tower's foot."""

    def __init__(self, e):
        self.e = e
        self.bh = e.get("bh", 84)
        w0, dw = e.get("w0", 880), e.get("dw", 50)
        self.blocks = []
        k = 0
        for b in e["blocks"]:
            if b.get("crown"):
                spr = sprite_whatsapp(b.get("scale", 0.9))
                slot = k
                self.blocks.append(dict(b, spr=spr, slot=slot, w=spr.width))
                continue
            w = w0 - dw * k
            spr = sprite_block(b["text"], int(w if not b.get("bad") else e.get("bad_w", 560)), self.bh,
                               b.get("color", C["purple"]), b.get("num"), b.get("bad", False))
            self.blocks.append(dict(b, spr=spr, slot=k, w=w))
            if not b.get("bad"):
                k += 1
        self.fall = e.get("fall", 0.42)

    def times(self):
        out = []
        for b in self.blocks:
            out.append((b["t"] + self.fall - 0.02, "block"))
            if b.get("bad"):
                out.append((b["t"] + self.fall + 1.0, "topple"))
        return out

    def _rest_y(self, slot, crown=False, spr=None):
        y = self.e["base"] - slot * self.bh
        if crown:
            return y - spr.height / 2 + 14
        return y - self.bh / 2 - 8

    def _ground(self):
        """A stage floor in perspective under the tower: plum floor running to the bottom edge
        with converging grid lines and a ring-gradient lip — imagery, so it may bleed."""
        if getattr(self, "_g", None) is None:
            e = self.e
            x, by = e.get("x", 540), e["base"] + 6
            lay = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            hw = e.get("w0", 880) / 2 + 60
            d.polygon([(x - hw, by), (x + hw, by), (RW + 260, RH), (-260, RH)], fill=(36, 9, 47, 150))
            vx, vy = x, by - 900          # vanishing point above the tower
            for k in range(-9, 10):
                xb = x + k * 150
                xt = vx + (xb - vx) * (1 - 0) * (by - vy) / (RH - vy)
                d.line([(xt, by), (xb, RH)], fill=(255, 255, 255, 46), width=3)
            yy = by
            step = 26
            while yy < RH:
                d.line([(0, yy), (RW, yy)], fill=(255, 255, 255, 34), width=2)
                step *= 1.22
                yy += step
            lip = linear_gradient((int(2 * hw), 10), RING, 0)
            lay.alpha_composite(lip, (int(x - hw), int(by - 4)))
            self._g = lay
        return self._g

    def draw(self, frame, t):
        e = self.e
        x = e.get("x", 540)
        if e.get("ground"):
            frame.alpha_composite(_mul_alpha(self._ground(), clamp((t - e.get("t", 0)) / 0.3)))
        if e.get("ghost"):               # blueprint: dashed outlines of the slots still to be filled
            d = ImageDraw.Draw(frame)
            for b in self.blocks:
                if b.get("bad") or b.get("crown") or t >= b["t"] + self.fall:
                    continue
                w = b["w"]
                yc = self._rest_y(b["slot"])
                x0, x1, y0, y1 = x - w / 2, x + w / 2, yc - self.bh / 2, yc + self.bh / 2
                col = (255, 255, 255, 120)
                for xx in np.arange(x0, x1, 26):
                    d.line([(xx, y0), (min(xx + 13, x1), y0)], fill=col, width=3)
                for yy in np.arange(y0, y1, 22):
                    d.line([(x0, yy), (x0, min(yy + 11, y1))], fill=col, width=3)
                    d.line([(x1, yy), (x1, min(yy + 11, y1))], fill=col, width=3)
        # compression of the whole tower when something lands on it
        comp = 0.0
        for b in self.blocks:
            q = t - (b["t"] + self.fall)
            if 0 <= q < 0.5:
                comp += 7 * math.exp(-q * 9) * math.cos(q * 30)
        for b in self.blocks:
            t0 = b["t"]
            if t < t0:
                continue
            spr = b["spr"]
            crown = b.get("crown", False)
            ry = self._rest_y(b["slot"], crown, spr)
            q = t - t0
            sx, sy, rot, dx, al = 1.0, 1.0, 0.0, 0.0, 1.0
            if q < self.fall:
                u = q / self.fall
                y = -260 + (ry + 260) * u * u
                sy = 1.0 + 0.10 * u            # stretched while falling fast
                sx = 1.0 - 0.05 * u
            else:
                y = ry
                ql = q - self.fall
                if ql < 0.45:                    # squash then damped rebound
                    k = math.exp(-ql * 8) * math.cos(ql * 26)
                    sy = 1.0 - 0.16 * k
                    sx = 1.0 + 0.10 * k
                if b.get("bad"):
                    side = -1 if b.get("side", "left") == "left" else 1
                    dx = side * b.get("off", 110)
                    lean = b.get("lean", 7) * side
                    tw = ql - 0.35
                    if tw < 0:
                        rot = lean * ql / 0.35
                    elif tw < 0.65:              # rocking that grows
                        rot = lean + side * 7 * math.sin(tw * 22) * (tw / 0.65)
                    else:                        # tip over the edge and tumble away
                        tf = tw - 0.65
                        rot = lean + side * (110 * tf + 260 * tf * tf)
                        dx += side * (260 * tf + 220 * tf * tf)
                        y += 900 * tf * tf - 60 * tf
                        al = clamp(1 - (y - 1080) / 160) * clamp(1 - (abs(x + dx - 540) - 330) / 160)
                        if al <= 0:
                            continue
                    y += -comp * 0.3
            if not b.get("bad") and q >= self.fall:
                below = sum(1 for o in self.blocks if not o.get("bad") and not o.get("crown")
                            and o["slot"] <= b["slot"] and t >= o["t"] + self.fall)
                y += comp * (b["slot"] + 1) / max(below, 1) * 0.6
            s2 = spr
            if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
                s2 = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
            if abs(rot) > 0.05:
                s2 = s2.rotate(-rot, resample=Image.BICUBIC, expand=True)
            # anchor squash at the block's foot
            yy = y + (spr.height - spr.height * sy) / 2 if q >= self.fall else y
            place(frame, s2, x + dx, yy, al)


def _mul_rgb(img, f):
    arr = np.asarray(img, dtype=np.float32).copy()
    arr[..., :3] *= f
    return Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGBA")


DYNAMIC = {"path": DynPath, "chart": DynChart, "typewriter": DynTypewriter, "scatter": DynScatter, "burst": DynBurst,
           "likert": DynLikert, "mark": DynMark, "fly": DynFly,
           "split": DynSplit, "timer": DynTimer,
           "phone": DynPhone, "proof": DynProof, "snap": DynSnap, "orbit": DynOrbit,
           "hourglass": DynHourglass, "checklist": DynChecklist, "morph": DynMorph, "deck": DynDeck,
           "book": DynBook, "flap": DynFlap,
           "odometer": DynOdometer, "ledger": DynLedger, "flight": DynFlight, "formcard": DynFormCard,
           "bell": DynBell, "target": DynTarget,
           "seam": DynSeam, "board": DynBoard,
           "peel": DynPeel, "stack": DynStack}


# ------------------------------------------------------------------ animation
def place(frame, spr, cx, cy, alpha=1.0, scale=1.0, sx=1.0):
    if alpha <= 0.01:
        return
    s = spr
    if abs(scale - 1.0) > 0.005 or abs(sx - 1.0) > 0.005:
        s = spr.resize((max(1, int(spr.width * scale * sx)), max(1, int(spr.height * scale))),
                       Image.BILINEAR)
    if alpha < 0.999:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s = s.copy()
        s.putalpha(a)
    x, y = int(cx - s.width / 2), int(cy - s.height / 2)
    if x >= frame.width or y >= frame.height or x + s.width <= 0 or y + s.height <= 0:
        return                      # batch-07: wholly off-frame (a plane flying in from outside)
    frame.alpha_composite(s, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


def place_world(frame, spr, cx, cy, s, alpha=1.0):
    """Place a (hi-res) sprite scaled by s, cropping to the visible part *before* resizing,
    so a sprite blown up 6x by the dolly camera costs no more than one screen of pixels."""
    if alpha <= 0.01 or s <= 0:
        return
    W2, H2 = spr.width * s, spr.height * s
    x0, y0 = cx - W2 / 2, cy - H2 / 2
    vx0, vy0, vx1, vy1 = max(0.0, x0), max(0.0, y0), min(float(RW), x0 + W2), min(float(RH), y0 + H2)
    if vx1 - vx0 < 1 or vy1 - vy0 < 1:
        return
    box = ((vx0 - x0) / s, (vy0 - y0) / s, (vx1 - x0) / s, (vy1 - y0) / s)
    part = spr.resize((max(1, int(round(vx1 - vx0))), max(1, int(round(vy1 - vy0)))), Image.BILINEAR, box=box)
    if alpha < 0.999:
        part.putalpha(part.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(part, (int(vx0), int(vy0)))


def iris(spr, p):
    """Sprite revealed through a growing circle (p 0..1)."""
    w, h = spr.size
    r = ease_out_cubic(p) * math.hypot(w, h) / 2
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=255)
    out = spr.copy()
    out.putalpha(Image.fromarray((np.asarray(spr.getchannel("A"), dtype=np.uint16) * np.asarray(m, dtype=np.uint16) // 255).astype("uint8")))
    return out


RES_KEYS = ("size", "w", "h", "radius", "width", "padx", "scale")


def at_res(e, r):
    """Copy of a sprite spec with its pixel sizes multiplied by r (built hi-res for the dolly)."""
    if r == 1:
        return e
    e2 = dict(e)
    if e2["type"] == "pill":
        e2.setdefault("padx", 46)
    if e2["type"] == "logo":
        e2["width"] = e2.get("width", 300) * r
    for k in RES_KEYS:
        if k in e2 and isinstance(e2[k], (int, float)) and not isinstance(e2[k], bool):
            e2[k] = int(round(e2[k] * r)) if k != "scale" else e2[k] * r
    return e2


def dolly_at(keys, t):
    """World camera keyframes [[t, zoom, cx, cy], ...]: eased between keys, zoom in log space
    so a 6x pull-back feels like one steady move (powers-of-ten style)."""
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(b[0] - a[0], 1e-6)
            u = u * u * (3 - 2 * u)
            z = math.exp(math.log(a[1]) + (math.log(b[1]) - math.log(a[1])) * u)
            return z, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u
    return keys[-1][1:]


def animate(e, t):
    """Base entrance animation, then the batch-03 modifiers: a button `press` (squash and
    rebound at that time) and a generic `out` exit (fades and swells away)."""
    a = _animate_in(e, t)
    if a is None:
        return None
    dx, dy, al, sc = a[:4]
    sx = a[4] if len(a) > 4 else 1.0
    if "press" in e:
        q = (t - e["press"]) / 0.4
        if 0 <= q < 1:
            sc *= (1 - 0.18 * math.sin(math.pi * q * 2)) if q < 0.5 else (1 + 0.08 * math.sin(math.pi * (q - 0.5) * 2))
    if "out" in e and t >= e["out"]:
        q = clamp((t - e["out"]) / e.get("out_dur", 0.25))
        al *= 1 - q
        sc *= 1 + 0.25 * q
    return dx, dy, al, sc, sx


def _animate_in(e, t):
    """Return (dx, dy, alpha, scale) for element e at scene-local time t."""
    t0 = e.get("t", 0.0)
    dur = e.get("dur", 0.55)
    p = clamp((t - t0) / dur)
    anim = e.get("anim", "up")
    if p <= 0:
        return None
    if anim == "up":
        q = ease_out_cubic(p)
        return 0, (1 - q) * 70, q, 1.0
    if anim == "right":
        q = ease_out_cubic(p)
        return (1 - q) * 160, 0, q, 1.0
    if anim == "pop":
        q = ease_out_back(p)
        return 0, 0, clamp(p * 2), 0.55 + 0.45 * q
    if anim == "slam":   # lands hard from oversized — the kinetic-type accent
        q = ease_out_cubic(clamp(p * 1.6))
        return 0, 0, clamp(p * 3), 2.4 - 1.4 * q
    if anim == "zoom":   # grows in without pop's overshoot
        q = ease_out_cubic(p)
        return 0, 0, clamp(p * 2), 0.28 + 0.72 * q
    if anim == "fade":
        return 0, 0, p, 1.0
    if anim == "slam":
        # falls from a huge scale onto the page and lands hard (pair it with a scene shake)
        q = p ** 2.2
        return 0, 0, clamp(p * 3), e.get("from", 3.2) + (1 - e.get("from", 3.2)) * q
    if anim == "drop":
        # drops in from above and settles with a small bounce
        q = ease_out_back(p, 2.2)
        return 0, -(1 - q) * 420, clamp(p * 2.5), 1.0
    if anim == "blink":
        # caret-style on/off blinking after it appears
        on = int((t - t0) * 2.4) % 2 == 0
        return 0, 0, 1.0 if on else 0.0, 1.0
    if anim == "iris":
        # circular mask reveal from the centre; handled in scene_frame
        return 0, 0, 1.0, 1.0
    if anim == "wipe":
        # mask reveal from the right edge (RTL reading direction); handled in scene_frame
        return 0, 0, 1.0, 1.0
    if anim == "flip":   # turns over on its vertical axis, the way a page is turned
        q = ease_out_cubic(p)
        return 0, 0, 1.0, 1.0, max(abs(math.cos(q * math.pi)), 0.02)
    if anim == "pulse":
        q = ease_out_back(p)
        base = 0.55 + 0.45 * q
        if p >= 1:
            base = 1 + 0.045 * math.sin((t - t0 - dur) * 2 * math.pi * 1.1)
        return 0, 0, clamp(p * 2), base
    return 0, 0, 1, 1


class Reel:
    def __init__(self, spec):
        self.spec = spec
        self.scenes = []
        start = 0.0
        for i, sc in enumerate(spec["scenes"]):
            bg = background(sc.get("bg", "dark"), i, sc.get("tint"))
            glow = glow_sprite(sc.get("glow", C["purple"]), 380, 150 if sc.get("bg") != "light" else 60)
            els = []
            for e in sc["elements"]:
                if e["type"] == "grid":
                    base = build_sprite(e["item"])
                    for k in range(e["cols"] * e["rows"]):
                        r, c = divmod(k, e["cols"])
                        els.append(({"t": e["t"] + k * e.get("stagger", 0.07), "anim": "pop", "dur": 0.4},
                                    base, e["x0"] + c * e["dx"], e["y0"] + r * e["dy"]))
                elif e["type"] == "cycle":
                    sprs = [sprite_pill(v, e.get("size", 48), fname="latin", gradient=WARM[::-1]) for v in e["values"]]
                    els.append(({"t": e["t"], "anim": "pop", "cycle": sprs, "every": e.get("every", 0.28)},
                                None, e["x"], e["y"]))
                elif e["type"] in DYNAMIC:
                    els.append(({**e, "dyn": DYNAMIC[e["type"]](e)}, None, e.get("x", 0), e.get("y", 0)))
                elif "dolly" in sc and not e.get("hud"):
                    r = e.get("res", 1)
                    els.append(({**e, "_res": r}, build_sprite(at_res(e, r)), e["x"], e["y"]))
                else:
                    els.append((e, build_sprite(e), e["x"], e["y"]))
            dur = sc["dur"]
            self.scenes.append(dict(start=start, dur=dur, bg=bg, glow=glow, els=els, dolly=sc.get("dolly"),
                                    camera=sc.get("camera"), shake=sc.get("shake", [])))
            start += dur
        self.total = start
        self.sfx = []
        for sc, raw in zip(self.scenes, spec["scenes"]):
            for e in raw["elements"]:
                t0 = sc["start"] + e.get("t", 0)
                if e.get("anim") == "slam":
                    self.sfx.append((t0 + e.get("dur", 0.55) * 0.95, "hit"))
                elif e.get("anim") in ("wipe", "drop"):
                    self.sfx.append((t0, "whoosh"))
                elif e["type"] == "typewriter":
                    self.sfx += [(sc["start"] + tt, "click") for tt in DynTypewriter(e).times()]
                elif e["type"] in ("path", "chart"):
                    self.sfx.append((t0 + (0.75 if e["type"] == "chart" else 0), "rise"))
                elif e["type"] == "likert":
                    self.sfx += [(sc["start"] + pk[0], "tick") for pk in e.get("picks", [])]
                elif e["type"] == "mark":
                    self.sfx.append((t0, "pen"))
                elif e["type"] == "fly":
                    self.sfx += [(sc["start"] + e.get("go", 1.0) + i * e.get("stagger", 0.12), "flick")
                                 for i in range(len(e["items"]))]
                elif e.get("anim") == "iris":
                    self.sfx.append((t0, "whoosh"))
                elif e["type"] in ("phone", "proof", "snap", "hourglass", "checklist", "morph", "deck", "book", "flap",
                                   "odometer", "ledger", "flight", "formcard", "bell", "target", "seam", "board",
                                   "peel", "stack"):   # batch-04/05: scene-local (time, sfx) pairs
                    self.sfx += [(sc["start"] + tt, kd) for tt, kd in DYNAMIC[e["type"]](e).times()]
                if e.get("anim") == "glitch":     # batch-09
                    self.sfx += [(sc["start"] + b, "glitch") for b in [e.get("t", 0)] + list(e.get("bursts", []))]
                if "press" in e:
                    self.sfx.append((sc["start"] + e["press"], "tap"))
            if raw.get("dolly"):
                k = raw["dolly"]
                moves = [a[0] for a, b in zip(k, k[1:]) if a[1] != b[1]]
                if moves:
                    self.sfx.append((sc["start"] + moves[0], "swell"))
            for e in raw.get("sfx", []):
                self.sfx.append((sc["start"] + e["t"], e["kind"]))

    def scene_frame(self, sc, t):
        f = sc["bg"].copy()
        gx = 540 + 260 * math.sin(t * 0.7 + sc["start"])
        gy = 700 + 220 * math.cos(t * 0.5 + sc["start"])
        place(f, sc["glow"], gx, gy)
        hud = []
        seam = next((e["dyn"] for e, _, _, _ in sc["els"] if isinstance(e.get("dyn"), DynSeam)), None)
        sides = {}                      # batch-09: per-side layers clipped at the seam
        base = f
        for e, spr, x, y in sc["els"]:
            if e.get("hud"):
                hud.append((e, spr, x, y))
                continue
            f = base
            if seam is not None and e.get("side") in ("L", "R"):
                if e["side"] not in sides:
                    sides[e["side"]] = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
                f = sides[e["side"]]
            if e.get("anim") == "glitch" and "dyn" not in e:
                if "out" not in e or t < e["out"]:
                    glitch_place(f, spr, x, y, t, e)
                continue
            if "dyn" in e:
                if "out" not in e or t < e["out"]:
                    e["dyn"].draw(f, t)
                continue
            a = animate(e, t)
            if a is None:
                continue
            dx, dy, al, scale, sx = a
            if "cycle" in e:
                k = min(int(max(t - e["t"], 0) / e["every"]), len(e["cycle"]) - 1)
                spr = e["cycle"][k]
            if sc.get("dolly"):
                z, wx, wy = dolly_at(sc["dolly"], t)
                place_world(f, spr, RW / 2 + (x + dx - wx) * z, RH / 2 + (y + dy - wy) * z,
                            scale * z / e.get("_res", 1), al)
                continue
            if e.get("anim") == "iris":
                p = clamp((t - e.get("t", 0)) / e.get("dur", 0.55))
                place(f, iris(spr, p) if p < 1 else spr, x, y, al, scale)
                continue
            if e.get("anim") == "wipe":
                p = ease_out_cubic(clamp((t - e.get("t", 0)) / e.get("dur", 0.55)))
                keep = max(1, int(spr.width * p))
                part = spr.crop((spr.width - keep, 0, spr.width, spr.height))
                place(f, part, x + spr.width / 2 - keep / 2, y)
                continue
            place(f, spr, x + dx, y + dy, al, scale, sx)
        f = base
        if seam is not None:
            sxp = int(round(max(0, min(RW, seam.x_at(t)))))
            for sd, lay in sides.items():
                if sd == "L" and sxp > 0:
                    f.alpha_composite(lay.crop((0, 0, sxp, RH)), (0, 0))
                elif sd == "R" and sxp < RW:
                    f.alpha_composite(lay.crop((sxp, 0, RW, RH)), (sxp, 0))
            seam.draw_top(f, t)
        f = self.camera(sc, f, t)
        # HUD elements sit on top of the camera move (titles, brand bug)
        for e, spr, x, y in hud:
            if "dyn" in e:
                e["dyn"].draw(f, t)
                continue
            a = animate(e, t)
            if a is None:
                continue
            dx, dy, al, scale, sx = a
            place(f, spr, x + dx, y + dy, al, scale, sx)
        return f

    @staticmethod
    def camera(sc, f, t):
        """Scene camera: a slow push-in (zoom towards a point) and decaying shakes on impacts."""
        cam = sc.get("camera")
        zoom = 1.0
        cx, cy = RW / 2, RH / 2
        if cam and "follow" in cam:
            # follow camera: rides a path's travelling head zoomed in, then pulls back to reveal the whole map
            dyn = sc["els"][cam["follow"]][0]["dyn"]
            hx, hy = dyn.head_at(t)
            if cam.get("lock_x"):          # batch-07: ride the route vertically only, so labels on both sides stay framed
                hx = RW / 2
            z = cam.get("zoom", 1.8)
            rel, rd = cam.get("release", 1e9), cam.get("release_dur", 0.9)
            q = clamp((t - rel) / rd)
            q = q * q * (3 - 2 * q)
            zoom = z + (1.0 - z) * q
            cx = hx + (RW / 2 - hx) * q
            cy = hy + (RH / 2 - hy) * q
        elif cam:
            u = clamp(t / sc["dur"])
            zoom = cam.get("from", 1.0) + (cam.get("to", 1.08) - cam.get("from", 1.0)) * (u * u * (3 - 2 * u))
            cx, cy = cam.get("x", cx), cam.get("y", cy)
        sx = sy = 0.0
        for sh in sc.get("shake", []):
            q = (t - sh["t"]) / sh.get("dur", 0.45)
            if 0 <= q < 1:
                amp = sh.get("amp", 22) * (1 - q) ** 2
                sx += amp * math.sin(q * 47)
                sy += amp * math.cos(q * 39)
        if zoom == 1.0 and sx == 0 and sy == 0:
            return f
        z = max(zoom, 1.0) + (0.03 if (sx or sy) else 0)
        w, h = RW / z, RH / z
        left = clamp(cx - w / 2 - sx / z, 0, RW - w)
        top = clamp(cy - h / 2 - sy / z, 0, RH - h)
        return f.crop((int(left), int(top), int(left + w), int(top + h))).resize((RW, RH), Image.BILINEAR)

    def frame(self, gt):
        for i, sc in enumerate(self.scenes):
            if sc["start"] <= gt < sc["start"] + sc["dur"] or i == len(self.scenes) - 1:
                lt = gt - sc["start"]
                f = self.scene_frame(sc, lt)
                end = sc["start"] + sc["dur"]
                if i + 1 < len(self.scenes) and gt > end - XFADE and not self.spec["scenes"][i + 1].get("cut"):
                    nxt = self.scene_frame(self.scenes[i + 1], 0.0)
                    a = clamp((gt - (end - XFADE)) / XFADE)
                    f = Image.blend(f, nxt, a)
                # global fade-in at start
                fi = self.spec.get("fadein", 0.25)
                if gt < fi:
                    f = Image.blend(Image.new("RGBA", f.size, (0, 0, 0, 255)), f, gt / fi)
                return f
        return self.scenes[-1]["bg"].copy()


# ------------------------------------------------------------------ music
MOODS = {
    # A minor, calm and modern (batch-01)
    "calm": [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.62, 329.63, 392.0], [196.0, 246.94, 293.66]],
    # D minor, driving: Dm - Bb - F - C
    "drive": [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [174.61, 220.0, 261.63], [130.81, 164.81, 196.0]],
    # E minor, rising: Em - C - G - D (builds towards an impact)
    "rise": [[164.81, 196.0, 246.94], [130.81, 164.81, 196.0], [196.0, 246.94, 293.66], [146.83, 185.0, 220.0]],
    # batch-03 — B minor, focused/tense: Bm - G - D - A (a questionnaire under review)
    "focus": [[123.47, 146.83, 185.0], [98.0, 123.47, 146.83], [146.83, 185.0, 220.0], [110.0, 138.59, 164.81]],
    # batch-04 — F major, warm and settled: F - Dm - Bb - C (a page put right)
    "bloom": [[174.61, 220.0, 261.63], [146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [130.81, 164.81, 196.0]],
    # batch-04 — E major, bright and quick: E - A - C#m - B (a deadline met)
    "spark": [[164.81, 207.65, 246.94], [110.0, 138.59, 164.81], [138.59, 164.81, 207.65], [123.47, 155.56, 185.0]],
    # batch-04 — C major, steady and wide: C - Am - F - G (a long road walked end to end)
    "steady": [[130.81, 164.81, 196.0], [110.0, 130.81, 164.81], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]],
    # batch-04 — C# minor, glassy and exact: C#m - A - E - B (a page read under the loupe)
    "glass": [[138.59, 164.81, 207.65], [110.0, 138.59, 164.81], [164.81, 207.65, 246.94], [123.47, 155.56, 185.0]],
    # batch-04 — D major, light and chatty: D - Bm - G - A (a conversation that gets answered)
    "chat": [[146.83, 185.0, 220.0], [123.47, 146.83, 185.0], [196.0, 246.94, 293.66], [110.0, 138.59, 164.81]],
    # batch-05 — A minor with a raised 7th, ticking/urgent: Am - F - E - Am (a deadline closing in)
    "pressure": [[110.0, 130.81, 164.81], [87.31, 110.0, 130.81], [82.41, 103.83, 123.47], [110.0, 130.81, 164.81]],
    # batch-05 — Eb major, wide and bridging: Eb - Cm - Ab - Bb (one language crossing into another)
    "bridge": [[155.56, 196.0, 233.08], [130.81, 155.56, 196.0], [103.83, 130.81, 155.56], [116.54, 146.83, 174.61]],
    # batch-03 — G major, open/bright: G - D - Em - C (a library opening up)
    # batch-06 — Bb major, warm and bound: Bb - Gm - Eb - F (a thesis put together chapter by chapter)
    "bound": [[116.54, 146.83, 174.61], [98.0, 116.54, 146.83], [155.56, 196.0, 233.08], [87.31, 110.0, 130.81]],
    # batch-06 — G mixolydian, terminal/departures: G - F - C - G (a board counting down to take-off)
    "depart": [[196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [130.81, 164.81, 196.0], [196.0, 246.94, 293.66]],
    # batch-07 — F# minor, exact and mechanical: F#m - D - A - E (numbers keyed in and rolled into place)
    "ledger": [[185.0, 220.0, 277.18], [146.83, 185.0, 220.0], [220.0, 277.18, 329.63], [164.81, 207.65, 246.94]],
    # batch-07 — D lydian, airborne: D - E - Bm - G (a link flying out to the sample)
    "flight": [[146.83, 185.0, 220.0], [164.81, 207.65, 246.94], [123.47, 146.83, 185.0], [196.0, 246.94, 293.66]],
    # batch-08 — D minor -> F, suspense that resolves: Dm - Bb - Gm - A (a test statistic crossing the line)
    "verdict": [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [98.0, 116.54, 146.83], [110.0, 138.59, 164.81]],
    # batch-08 — E minor, poised and precise: Em - C - Am - B (taking aim at the right quartile)
    "target": [[164.81, 196.0, 246.94], [130.81, 164.81, 196.0], [110.0, 130.81, 164.81], [123.47, 155.56, 185.0]],
    # batch-09 — C minor, two-sided and tense: Cm - Ab - Eb - G (one questionnaire, two fates)
    "split": [[130.81, 155.56, 196.0], [103.83, 130.81, 155.56], [155.56, 196.0, 233.08], [98.0, 123.47, 146.83]],
    # batch-09 — Bb minor, investigative: Bbm - Gb - Db - F (clues pinned and connected)
    "board": [[116.54, 138.59, 174.61], [92.5, 116.54, 138.59], [138.59, 174.61, 207.65], [87.31, 110.0, 130.81]],
    # batch-10 — A major, layered and curious: A - F#m - D - E (pages lifted one by one)
    "layers": [[220.0, 277.18, 329.63], [185.0, 220.0, 277.18], [146.83, 185.0, 220.0], [164.81, 207.65, 246.94]],
    # batch-10 — G minor, building and determined: Gm - Eb - Bb - F (a tower rising block by block)
    "tower": [[98.0, 116.54, 146.83], [77.78, 98.0, 116.54], [116.54, 146.83, 174.61], [87.31, 110.0, 130.81]],
    "lift": [[196.0, 246.94, 293.66], [146.83, 185.0, 220.0], [164.81, 196.0, 246.94], [130.81, 164.81, 196.0]],
}


def _sfx(out, sr, kind, t0):
    """Synthesised sound effects mixed onto the track (all original, numpy only)."""
    n = len(out)
    p0 = int(t0 * sr)
    if p0 >= n or p0 < 0:
        return
    rng = np.random.default_rng(int(t0 * 1000))
    if kind == "hit":        # deep impact for stamps / slams
        ln = min(int(0.9 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.9 * np.exp(-pt * 6) * np.sin(2 * np.pi * (42 + 120 * np.exp(-pt * 22)) * pt)
        sig += 0.35 * np.exp(-pt * 30) * rng.standard_normal(ln)
    elif kind == "click":    # key press for the typewriter
        ln = min(int(0.04 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.18 * np.exp(-pt * 180) * (rng.standard_normal(ln) + np.sin(2 * np.pi * 2400 * pt))
    elif kind == "whoosh":   # filtered noise sweep for wipes / drops
        ln = min(int(0.45 * sr), n - p0)
        pt = np.arange(ln) / sr
        env = np.sin(np.pi * pt / 0.45) ** 2
        noise = np.convolve(rng.standard_normal(ln), np.ones(12) / 12, mode="same")
        sig = 0.22 * env * noise
    elif kind == "rise":     # short riser under a drawing chart / line
        ln = min(int(1.2 * sr), n - p0)
        pt = np.arange(ln) / sr
        f = 300 + 900 * (pt / 1.2) ** 2
        sig = 0.07 * np.minimum(1, pt / 0.2) * np.exp(-np.maximum(0, pt - 1.0) * 20) * np.sin(2 * np.pi * np.cumsum(f) / sr)
    elif kind == "ding":     # bright bell when the CTA lands
        ln = min(int(1.0 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.22 * np.exp(-pt * 5) * (np.sin(2 * np.pi * 1318.5 * pt) + 0.5 * np.sin(2 * np.pi * 1975.5 * pt))
    elif kind == "tick":     # soft wooden tick when a questionnaire answer is picked
        ln = min(int(0.08 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.25 * np.exp(-pt * 70) * np.sin(2 * np.pi * 1450 * pt) + 0.08 * np.exp(-pt * 200) * rng.standard_normal(ln)
    elif kind == "pen":      # felt-pen scratch while a mark is drawn on
        ln = min(int(0.45 * sr), n - p0)
        pt = np.arange(ln) / sr
        noise = rng.standard_normal(ln)
        noise = noise - np.convolve(noise, np.ones(6) / 6, mode="same")  # keep the hiss, drop the rumble
        sig = 0.16 * np.sin(np.pi * pt / 0.45) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * pt)) * noise
    elif kind == "flick":    # paper card flicked into place
        ln = min(int(0.12 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.14 * np.exp(-pt * 45) * np.convolve(rng.standard_normal(ln), np.ones(4) / 4, mode="same")
    elif kind == "tap":      # button press: low thump + click
        ln = min(int(0.3 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.6 * np.exp(-pt * 25) * np.sin(2 * np.pi * (70 + 60 * np.exp(-pt * 40)) * pt)
        sig += 0.2 * np.exp(-pt * 300) * np.sin(2 * np.pi * 3000 * pt)
    elif kind == "swell":    # airy downward sweep under a dolly pull-back
        ln = min(int(2.2 * sr), n - p0)
        pt = np.arange(ln) / sr
        env = np.sin(np.pi * np.minimum(pt / 2.2, 1)) ** 1.5
        f = 900 - 650 * (pt / 2.2)
        tone = np.sin(2 * np.pi * np.cumsum(f) / sr)
        air = np.convolve(rng.standard_normal(ln), np.ones(30) / 30, mode="same")
        sig = env * (0.05 * tone + 0.6 * air)
    elif kind == "send":     # batch-04: message sent — short upward chirp + air
        ln = min(int(0.22 * sr), n - p0)
        pt = np.arange(ln) / sr
        f = 700 + 1600 * (pt / 0.22)
        sig = 0.13 * np.sin(np.pi * pt / 0.22) * np.sin(2 * np.pi * np.cumsum(f) / sr)
        sig += 0.05 * np.sin(np.pi * pt / 0.22) * np.convolve(rng.standard_normal(ln), np.ones(8) / 8, mode="same")
    elif kind == "pop":      # batch-04: chat bubble arrives — round two-note blip
        ln = min(int(0.18 * sr), n - p0)
        pt = np.arange(ln) / sr
        f = np.where(pt < 0.06, 880, 1320)
        sig = 0.16 * np.exp(-pt * 22) * np.sin(2 * np.pi * np.cumsum(f) / sr)
    elif kind == "scan":     # batch-04: scanner beam — soft hum that glides up
        ln = min(int(2.4 * sr), n - p0)
        pt = np.arange(ln) / sr
        env = np.sin(np.pi * np.minimum(pt / 2.4, 1)) ** 2
        f = 180 + 120 * (pt / 2.4)
        sig = 0.06 * env * (np.sin(2 * np.pi * np.cumsum(f) / sr) + 0.5 * np.sin(2 * np.pi * np.cumsum(3 * f) / sr))
    elif kind == "fix":      # batch-04: a wrong word turns right — bright glassy chime
        ln = min(int(0.5 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.12 * np.exp(-pt * 9) * (np.sin(2 * np.pi * 1568 * pt) + 0.6 * np.sin(2 * np.pi * 2093 * pt))
    elif kind == "snap":     # batch-04: block snaps onto the guide — tight click + thump
        ln = min(int(0.16 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.3 * np.exp(-pt * 60) * np.sin(2 * np.pi * (140 + 200 * np.exp(-pt * 80)) * pt)
        sig += 0.12 * np.exp(-pt * 400) * rng.standard_normal(ln)
    elif kind == "sand":     # batch-05: hourglass running — fine grainy hiss that thins out
        ln = min(int(1.6 * sr), n - p0)
        pt = np.arange(ln) / sr
        grains = (rng.random(ln) > 0.985) * rng.standard_normal(ln)
        sig = 0.10 * np.minimum(1, pt / 0.15) * np.exp(-pt * 1.2) * np.convolve(grains, np.ones(3) / 3, mode="same")
    elif kind == "flip":     # batch-05: hourglass turned over — wooden knock + airy turn
        ln = min(int(0.5 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.35 * np.exp(-pt * 35) * np.sin(2 * np.pi * (180 + 90 * np.exp(-pt * 50)) * pt)
        sig += 0.08 * np.sin(np.pi * np.minimum(pt / 0.45, 1)) * np.convolve(rng.standard_normal(ln), np.ones(20) / 20, mode="same")
    elif kind == "morph":    # batch-05: letters dissolve — shimmering upward glissando of tiny bells
        ln = min(int(1.4 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = np.zeros(ln)
        for j in range(9):
            s0 = int(j * 0.11 * sr)
            if s0 >= ln:
                break
            qt = pt[: ln - s0]
            sig[s0:] += 0.045 * np.exp(-qt * 14) * np.sin(2 * np.pi * (1046.5 * 2 ** (j / 12 * 2)) * qt)
    elif kind == "clock":    # batch-05: clock tick under the time-pressure checklist
        ln = min(int(0.05 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.16 * np.exp(-pt * 160) * np.sin(2 * np.pi * 3200 * pt)
    elif kind == "flap":     # batch-06: one split-flap fold — dry plastic clack
        ln = min(int(0.035 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.07 * np.exp(-pt * 260) * (rng.standard_normal(ln) + 0.6 * np.sin(2 * np.pi * 1900 * pt))
    elif kind == "riffle":   # batch-06: a chapter's pages riffled into the book block
        ln = min(int(0.42 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = np.zeros(ln)
        for j in range(14):
            s0 = int(j * 0.026 * sr)
            if s0 >= ln:
                break
            seg = min(int(0.03 * sr), ln - s0)
            sig[s0:s0 + seg] += 0.09 * np.exp(-np.arange(seg) / sr * 120) * rng.standard_normal(seg)
        sig += 0.25 * np.exp(-pt * 30) * np.sin(2 * np.pi * (90 + 40 * np.exp(-pt * 40)) * pt) * (pt > 0.33)
    elif kind == "ratchet":  # batch-07: odometer drums spinning — a run of fine pawl clicks that slows down
        ln = int(0.9 * sr)
        sig = np.zeros(ln)
        tt, gap = 0.0, 0.018
        while tt < 0.85:
            s0 = int(tt * sr)
            seg = min(int(0.006 * sr), ln - s0)
            sig[s0:s0 + seg] += 0.10 * np.exp(-np.arange(seg) / sr * 900) * np.sin(2 * np.pi * 3200 * np.arange(seg) / sr)
            tt += gap
            gap *= 1.07
    elif kind == "latch":    # batch-07: one drum settles — a small metal latch
        ln = int(0.07 * sr)
        pt = np.arange(ln) / sr
        sig = 0.07 * np.exp(-pt * 70) * (np.sin(2 * np.pi * 1850 * pt) + 0.6 * np.sin(2 * np.pi * 2730 * pt))
    elif kind == "key":      # batch-07: a cell keyed in — soft keyboard tap
        ln = int(0.05 * sr)
        pt = np.arange(ln) / sr
        rng = np.random.default_rng(int(t0 * 1000) % 9973)
        sig = 0.07 * np.exp(-pt * 120) * rng.standard_normal(ln) + 0.06 * np.exp(-pt * 90) * np.sin(2 * np.pi * 420 * pt)
    elif kind == "plane":    # batch-07: paper plane launched — airy whoosh that glides away
        ln = int(1.1 * sr)
        pt = np.arange(ln) / sr
        rng = np.random.default_rng(11)
        nz = np.convolve(rng.standard_normal(ln), np.ones(12) / 12, mode="same")
        sig = 0.22 * nz * np.sin(np.pi * np.clip(pt / 1.1, 0, 1)) ** 2 * (1 + 0.5 * np.sin(2 * np.pi * 3 * pt))
    elif kind == "ping":     # batch-07: a waypoint reached — bright two-note ping
        ln = int(0.5 * sr)
        pt = np.arange(ln) / sr
        sig = 0.09 * np.exp(-pt * 7) * (np.sin(2 * np.pi * 1318.5 * pt) + 0.7 * np.sin(2 * np.pi * 1975.5 * pt) * (pt > 0.07))
    elif kind == "fold":     # batch-07: paper folded — crisp crease + rustle
        ln = int(0.35 * sr)
        pt = np.arange(ln) / sr
        rng = np.random.default_rng(5)
        sig = 0.16 * np.exp(-pt * 14) * rng.standard_normal(ln) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * pt))
    elif kind == "sweep":    # batch-08: needle sliding along the axis — slow rising sine glide with a tremolo
        ln = min(int(2.6 * sr), n - p0)
        pt = np.arange(ln) / sr
        f = 220 + 520 * (pt / 2.6) ** 1.6
        sig = 0.05 * np.minimum(1, pt / 0.3) * np.exp(-np.maximum(0, pt - 2.3) * 12) * \
            np.sin(2 * np.pi * np.cumsum(f) / sr) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * pt))
    elif kind == "thud":     # batch-08: needle / dart lands — wooden thunk plus a decaying spring wobble
        ln = min(int(0.8 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.6 * np.exp(-pt * 26) * np.sin(2 * np.pi * (95 + 60 * np.exp(-pt * 40)) * pt)
        sig += 0.12 * np.exp(-pt * 5) * np.sin(2 * np.pi * (310 + 18 * np.sin(2 * np.pi * 17 * pt)) * pt)
        sig += 0.2 * np.exp(-pt * 70) * rng.standard_normal(ln)
    elif kind == "aim":      # batch-08: reticle locks on — two quick electronic blips
        ln = min(int(0.22 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.09 * np.exp(-((pt - 0.0) * 40)) * np.sin(2 * np.pi * 1320 * pt)
        sig += 0.09 * np.exp(-np.maximum(0, pt - 0.08) * 40) * (pt > 0.08) * np.sin(2 * np.pi * 1760 * pt)
    elif kind == "throw":    # batch-08: dart thrown — short sharp air rip
        ln = min(int(0.4 * sr), n - p0)
        pt = np.arange(ln) / sr
        nz = np.convolve(rng.standard_normal(ln), np.ones(5) / 5, mode="same")
        sig = 0.28 * (pt / 0.4) ** 1.5 * np.exp(-np.maximum(0, pt - 0.33) * 60) * nz
    elif kind == "rip":      # batch-09: the screen torn in two — crackling paper tear
        ln = min(int(0.7 * sr), n - p0)
        pt = np.arange(ln) / sr
        crack = (rng.random(ln) < 0.012).astype(float) * rng.uniform(0.4, 1, ln)
        crack = np.convolve(crack, np.exp(-np.arange(60) / 8), mode="same")
        nz = np.convolve(rng.standard_normal(ln), np.ones(3) / 3, mode="same")
        env = np.minimum(1, pt / 0.05) * np.exp(-np.maximum(0, pt - 0.45) * 14)
        sig = env * (0.10 * nz + 0.12 * crack)
    elif kind == "glitch":   # batch-09: digital interference — bit-crushed buzz with stutter
        ln = min(int(0.3 * sr), n - p0)
        pt = np.arange(ln) / sr
        sq = np.sign(np.sin(2 * np.pi * 180 * pt)) * (np.sin(2 * np.pi * 37 * pt) > 0)
        sig = 0.09 * np.round((sq + 0.4 * rng.standard_normal(ln)) * 3) / 3 * np.exp(-pt * 6)
    elif kind == "pin":      # batch-09: a push pin pressed into felt — tick plus soft thump
        ln = min(int(0.12 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.10 * np.exp(-pt * 300) * np.sin(2 * np.pi * 2600 * pt) + 0.22 * np.exp(-pt * 45) * np.sin(2 * np.pi * 120 * pt)
    elif kind == "twang":    # batch-09: yarn tied off — a plucked string (Karplus-Strong)
        ln = min(int(0.7 * sr), n - p0)
        period = int(sr / 196.0)
        buf = rng.uniform(-1, 1, period)
        sig = np.zeros(ln)
        for i in range(ln):
            sig[i] = buf[i % period]
            buf[i % period] = 0.497 * (buf[i % period] + buf[(i + 1) % period])
        sig *= 0.16
    elif kind == "peel":     # batch-10: a page peeled back — a rising band of paper swish plus crinkle ticks
        ln = min(int(0.7 * sr), n - p0)
        pt = np.arange(ln) / sr
        nz = rng.standard_normal(ln)
        lo = np.convolve(nz, np.ones(6) / 6, mode="same")
        hi = nz - np.convolve(nz, np.ones(40) / 40, mode="same")
        env = np.sin(np.pi * np.minimum(pt / 0.62, 1)) ** 1.5
        sig = 0.10 * env * (lo * (1 - pt / 0.7) + hi * (pt / 0.7))
        for k in range(6):
            c0 = int(rng.uniform(0.05, 0.55) * sr)
            if c0 < ln - 200:
                sig[c0:c0 + 200] += 0.05 * np.exp(-np.arange(200) / 30) * rng.standard_normal(200)
    elif kind == "block":    # batch-10: a solid block lands on the tower — woody knock with a low body
        ln = min(int(0.35 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.30 * np.exp(-pt * 22) * np.sin(2 * np.pi * (95 + 60 * np.exp(-pt * 40)) * pt)
        sig += 0.12 * np.exp(-pt * 60) * np.sin(2 * np.pi * 820 * pt) + 0.05 * np.exp(-pt * 90) * rng.standard_normal(ln)
    elif kind == "topple":   # batch-10: a wrong block tips and tumbles away — a falling whistle and a far thud
        ln = min(int(0.9 * sr), n - p0)
        pt = np.arange(ln) / sr
        sig = 0.06 * np.exp(-pt * 3) * np.sin(2 * np.pi * (900 * np.exp(-pt * 2.2)) * pt)
        t2 = int(0.62 * sr)
        if t2 < ln:
            q = pt[: ln - t2]
            sig[t2:] += 0.22 * np.exp(-q * 14) * np.sin(2 * np.pi * (70 + 40 * np.exp(-q * 30)) * q)
    else:
        return
    ln = min(len(sig), n - p0)
    out[p0:p0 + ln] += sig[:ln]


def music(path, seconds, bpm=96, sr=44100, mood="calm", sfx=()):
    """Original, royalty-free background track: pad chords + plucks + beat, plus synthesised sfx."""
    n = int(seconds * sr)
    t = np.arange(n) / sr
    beat = 60 / bpm
    bar = beat * 4
    chords = MOODS.get(mood, MOODS["calm"])
    out = np.zeros(n)
    for b in range(int(seconds / bar) + 1):
        ch = chords[b % 4]
        s0 = int(b * bar * sr)
        s1 = min(n, int((b + 1) * bar * sr))
        if s0 >= n:
            break
        tt = t[s0:s1] - b * bar
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar - tt) / 0.5)
        for fr in ch:
            out[s0:s1] += 0.10 * env * (np.sin(2 * np.pi * fr * tt) + 0.35 * np.sin(2 * np.pi * fr * 2.003 * tt))
        # bass
        out[s0:s1] += 0.12 * env * np.sin(2 * np.pi * ch[0] / 2 * tt)
        # arpeggio plucks on eighths
        for k in range(8):
            p0 = s0 + int(k * beat / 2 * sr)
            if p0 >= s1:
                break
            ln = min(int(0.35 * sr), s1 - p0)
            pt = np.arange(ln) / sr
            fr = ch[k % 3] * 2
            out[p0:p0 + ln] += 0.06 * np.exp(-pt * 9) * np.sin(2 * np.pi * fr * pt)
    # kick + hat
    for k in range(int(seconds / beat)):
        p0 = int(k * beat * sr)
        ln = min(int(0.25 * sr), n - p0)
        pt = np.arange(ln) / sr
        if k % 2 == 0:
            out[p0:p0 + ln] += 0.35 * np.exp(-pt * 18) * np.sin(2 * np.pi * (55 + 90 * np.exp(-pt * 30)) * pt)
        h0 = p0 + int(beat / 2 * sr)
        hl = min(int(0.05 * sr), max(0, n - h0))
        if hl > 0:
            rng = np.random.default_rng(k)
            out[h0:h0 + hl] += 0.05 * np.exp(-np.arange(hl) / sr * 60) * rng.standard_normal(hl)
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (seconds - t) / 1.5)
    out *= fade
    out /= max(1e-6, np.abs(out).max()) / 0.55
    for t0, kind in sfx:
        _sfx(out, sr, kind, t0)
    out = 0.89 * np.tanh(out * 1.1) / np.tanh(1.1)  # soft limiter, peaks ~ -1 dB
    st = np.stack([out, out], axis=1)
    data = (st * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data)


# ------------------------------------------------------------------ main
def render(spec_path, out_path):
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    reel = Reel(spec)
    wav = out_path.replace(".mp4", ".wav")
    m = spec.get("music", {})
    music(wav, reel.total, bpm=m.get("bpm", 96), mood=m.get("mood", "calm"), sfx=reel.sfx)
    # Meta's published Reels requirements (checked 11 Nov 2026): H.264 High, progressive,
    # 4:2:0, fixed 30 fps, closed GOP of 2 s (Facebook's Reels API asks for 2-5 s), AAC-LC at
    # 48 kHz stereo and at least 128 kbps, VBR inside Instagram's recommended 8-12 Mbps and
    # under Facebook's 25 Mbps cap, bt709 tagged, moov up front.
    gop = int(round(FPS * spec.get("gop_seconds", 2)))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}",
           "-r", str(FPS), "-i", "-", "-i", wav,
           # Both sides of this merge implemented the same Meta spec; this keeps the other
           # session's `-use_editlist 0` (some ingests mishandle an edit list) and takes the
           # spec-overridable knobs. Bitrate mode by default, because CRF on this kind of
           # flat vector content lands around 3 Mbps -- well under Instagram's recommended
           # 8-12 -- and Meta re-encodes whatever it is handed. A spec that sets `crf`
           # explicitly still gets quality mode, capped by maxrate.
           "-c:v", "libx264", "-preset", spec.get("preset", "medium"),
           "-profile:v", "high", "-level", "4.0",
           *(["-crf", str(spec["crf"])] if spec.get("crf") is not None
             else ["-b:v", spec.get("vbitrate", "10M")]),
           "-maxrate", spec.get("maxrate", "12M"), "-bufsize", spec.get("bufsize", "20M"),
           "-g", str(gop), "-keyint_min", str(gop), "-sc_threshold", "0", "-flags", "+cgop",
           "-r", str(FPS), "-fps_mode", "cfr", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-profile:a", "aac_low", "-ar", "48000", "-ac", "2",
           "-b:a", spec.get("abitrate", "192k"),
           "-shortest", "-movflags", "+faststart", "-use_editlist", "0", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nframes = int(reel.total * FPS)
    for i in range(nframes):
        fr = reel.frame(i / FPS).convert("RGB")
        proc.stdin.write(fr.tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{nframes}", flush=True)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    # cover image (CTA scene, fully animated in)
    cv = spec.get("cover", {})
    sc = reel.scenes[cv.get("scene", len(reel.scenes) - 1)]
    reel.scene_frame(sc, cv.get("t", sc["dur"] - 0.01)).convert("RGB").save(out_path.replace(".mp4", "-cover.png"))
    print("done", out_path)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
