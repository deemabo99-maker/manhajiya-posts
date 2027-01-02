"""
Reel renderer for أكاديمية العلماء العرب (1080 x 1920, 30 fps, H.264 + original music).

    python3 engine/reel.py posts/batch-01/reel-1.json posts/batch-01/reel-1.mp4

A reel is a list of scenes; each scene has a background and animated elements.
Elements are pre-rendered sprites (2x supersampled) animated with slide / pop /
slam / fade / pulse. Text stays inside the Reels safe zone (y 250-1460).
Music: an original Hijaz-mode plucked melody over a frame-drum groove.

Output is Meta-Reels-compliant (see render(), 11 Nov 2026): closed 2 s GOP, 48 kHz stereo\nAAC-LC, ~10 Mbps VBR, bt709, faststart.\n\nAd-01 (Nov 2026) added: bookwall / chapter / hardcover / veil sprites, a counting-up
`counter`, a `shine` foil glint, a scene camera (pull-back / push) with HUD elements drawn
above it, impact booms on slams and counters, and spec-level fadein / cover_t.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filmic  # noqa: E402
import kit  # noqa: E402
from kit import C, GOLD, GOLD_SOFT, font, linear_gradient, rgb  # noqa: E402

RW, RH, FPS = 1080, 1920, 30
SS = 2
XFADE = 0.35
FOIL = ["#9C7A22", "#E9CF7A", "#F7E7B4", "#C8A02E", "#8C6A1F"]
FOIL_DK = ["#6E500F", "#B48A22", "#D9B54F", "#A27C1C", "#6E500F"]


def ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def ease_out_back(x, k=1.7):
    x -= 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def _kw(t):
    return {"direction": "rtl", "language": "ar"} if any("؀" <= ch <= "ۿ" for ch in t) else {}


def _finish(img2x):
    return img2x.resize((max(1, img2x.width // SS), max(1, img2x.height // SS)), Image.LANCZOS)


# ------------------------------------------------------------------ sprite helpers
def canvas(w, h, margin=30):
    m = margin * SS
    return Image.new("RGBA", (int(w * SS + 2 * m), int(h * SS + 2 * m)), (0, 0, 0, 0)), m


def fill_mask(img, mask, fill=None, gradient=None, angle=90):
    src = linear_gradient(img.size, gradient, angle) if gradient else Image.new("RGBA", img.size, rgb(fill))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(src, (0, 0), mask)
    img.alpha_composite(layer)


def drop_shadow(img, mask, alpha=0.4, blur=14, dy=10, color=(6, 23, 15)):
    sh = mask.filter(ImageFilter.GaussianBlur(blur * SS)).point(lambda v: int(v * alpha))
    layer = Image.new("RGBA", img.size, color + (0,))
    layer.putalpha(sh)
    img.alpha_composite(layer, (0, dy * SS))


def rrect(w, h, r, fill=None, gradient=None, angle=90, outline=None, ow=3, shadow=True):
    img, m = canvas(w, h)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=r * SS, fill=255)
    if shadow:
        drop_shadow(img, mask)
    if fill or gradient:
        fill_mask(img, mask, fill, gradient, angle)
    if outline:
        ol = Image.new("L", img.size, 0)
        ImageDraw.Draw(ol).rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=r * SS, outline=255,
                                             width=int(ow * SS))
        fill_mask(img, ol, None if isinstance(outline, list) else outline,
                  outline if isinstance(outline, list) else None, 30)
    return img, m


def draw_text(img, xy, text, f, fill=None, gradient=None, anchor="mm", angle=90):
    if gradient:
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).text(xy, text, font=f, fill=255, anchor=anchor, **_kw(text))
        box = mask.getbbox() or (0, 0, 1, 1)
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        g.paste(linear_gradient((box[2] - box[0], box[3] - box[1]), gradient, angle), box[:2])
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        layer.paste(g, (0, 0), mask)
        img.alpha_composite(layer)
    else:
        ImageDraw.Draw(img).text(xy, text, font=f, fill=rgb(fill), anchor=anchor, **_kw(text))


# ------------------------------------------------------------------ sprites
def sprite_text(e):
    f = font(e.get("font", "messiri"), e.get("size", 80), e.get("wght"))
    text = e["text"]
    l, t, r, b = f.getbbox(text, **_kw(text))
    pad = 40 * SS
    w, h = (r - l) + 2 * pad, (b - t) + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - l, pad - t), text, font=f, fill=255, **_kw(text))
    if e.get("shadow", True):
        drop_shadow(img, mask, alpha=0.5 if e.get("dark_bg", True) else 0.18, blur=9, dy=6)
    g = e.get("gradient")
    stops = FOIL if g == "gold" else (FOIL_DK if g == "gold_dk" else None)
    fill_mask(img, mask, e.get("color", "#FFFFFF"), stops, 90)
    return _finish(img)


def sprite_pill(e):
    f = font(e.get("font", "messiri"), e.get("size", 36), e.get("wght", 700))
    text = e["text"]
    l, t, r, b = f.getbbox(text, **_kw(text))
    tw = (r - l) / SS
    h = e.get("h", e.get("size", 36) * 1.9)
    w = tw + 2 * e.get("padx", 44)
    style = e.get("style", "gold")
    if style == "gold":
        img, m = rrect(w, h, h / 2, gradient=GOLD_SOFT, angle=0)
        fg = C["deep"]
    elif style == "red":
        img, m = rrect(w, h, h / 2, gradient=[C["red"], "#8E2B2B"], angle=0)
        fg = "#FFFFFF"
    elif style == "outline":
        img, m = rrect(w, h, h / 2, outline=C["gold"], ow=2.5, shadow=False)
        fg = C["gold_lt"]
    else:
        img, m = rrect(w, h, h / 2, fill=C["emerald"], outline=GOLD, ow=2.5)
        fg = C["ivory"]
    draw_text(img, (m + w * SS / 2, m + h * SS / 2), text, f, fill=e.get("fg", fg))
    return _finish(img)


def sprite_whatsapp(e):
    sc = e.get("scale", 1.0)
    num = kit.CONTACT["display"]
    fnum, flab = font("latin", 40 * sc), font("messiri", 38 * sc, 700)
    nw = (fnum.getbbox(num)[2] - fnum.getbbox(num)[0]) / SS
    lb = flab.getbbox("واتساب", **_kw("واتساب"))
    lw = (lb[2] - lb[0]) / SS
    h = 108 * sc
    w = nw + lw + 176 * sc
    img, m = rrect(w + 8, h + 8, (h + 8) / 2, gradient=GOLD, angle=0)
    inner = Image.new("L", img.size, 0)
    ImageDraw.Draw(inner).rounded_rectangle([m + 4 * SS, m + 4 * SS, m + (w + 4) * SS, m + (h + 4) * SS],
                                            radius=h / 2 * SS, fill=255)
    fill_mask(img, inner, C["wa"])
    d = ImageDraw.Draw(img)
    gx, gy, r = m + (w - 56 * sc) * SS, m + (h / 2 + 4) * SS, 31 * sc * SS
    d.polygon([(gx - 0.7 * r, gy + 0.55 * r), (gx - 1.15 * r, gy + 1.15 * r), (gx - 0.15 * r, gy + 0.95 * r)], fill="#FFFFFF")
    d.ellipse([gx - r, gy - r, gx + r, gy + r], fill="#FFFFFF")
    d.text((gx, gy + 2 * SS), "☎", font=font("latin", 34 * sc), fill=rgb(C["wa"]), anchor="mm")
    d.text((gx - 54 * sc * SS, gy), "واتساب", font=flab, fill="#FFFFFF", anchor="rm", **_kw("واتساب"))
    d.text((m + 38 * sc * SS, gy + 2 * SS), num, font=fnum, fill="#FFFFFF", anchor="lm")
    return _finish(img)


def sprite_emblem(e):
    w = e.get("width", 300)
    lg = Image.open(kit.LOGO).convert("RGBA")
    h = int(w * lg.height / lg.width)
    img, m = canvas(w, h, 40)
    lg2 = lg.resize((w * SS, h * SS), Image.LANCZOS)
    mask = Image.new("L", img.size, 0)
    mask.paste(lg2.getchannel("A"), (m, m))
    drop_shadow(img, mask, alpha=0.55, blur=18, dy=12)
    img.alpha_composite(lg2, (m, m))
    return _finish(img)


def sprite_doc(e):
    w, h = e.get("w", 520), e.get("h", 680)
    img, m = rrect(w, h, 18, gradient=[C["ivory"], "#F3ECDD"], angle=90)
    d = ImageDraw.Draw(img)
    # title bar
    d.rounded_rectangle([m + 60 * SS, m + 60 * SS, m + (w - 60) * SS, m + 92 * SS], radius=10 * SS,
                        fill=rgb(C["forest"]))
    for i in range(11):
        yy = m + (140 + i * 46) * SS
        ww = (w - 120) * (0.95 if i % 4 else 0.6)
        d.rounded_rectangle([m + (w - 60) * SS - ww * SS, yy, m + (w - 60) * SS, yy + 12 * SS], radius=6 * SS,
                            fill=rgb("#DDD3C0"))
        if e.get("marks") and i in (1, 3, 4, 7, 9):
            d.line([(m + (w - 60) * SS - ww * 0.9 * SS, yy + 20 * SS), (m + (w - 60) * SS - ww * 0.15 * SS, yy + 26 * SS)],
                   fill=rgb(C["red"]), width=5 * SS)
    if e.get("marks"):
        for (x, y) in ((70, 210), (80, 400), (65, 560)):
            d.ellipse([m + x * SS, m + y * SS, m + (x + 34) * SS, m + (y + 34) * SS], outline=rgb(C["red"]), width=4 * SS)
            d.text((m + (x + 17) * SS, m + (y + 17) * SS), "?", font=font("latin", 24), fill=rgb(C["red"]), anchor="mm")
    return _finish(img)


def sprite_stamp(e):
    text = e["text"]
    # "gold" added 2 Jan 2027: jade ink disappears on the night ground
    col = {"red": C["red"], "jade": C["jade"], "gold": C["gold_lt"]}.get(e.get("color", "red"), C["jade"])
    f = font("messiri", e.get("size", 56), 700)
    l, t, r, b = f.getbbox(text, **_kw(text))
    tw = (r - l) / SS
    w, h = tw + 90, e.get("size", 56) * 2.1
    img, m = canvas(w, h, 20)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=18 * SS, outline=rgb(col), width=8 * SS)
    d.rounded_rectangle([m + 14 * SS, m + 14 * SS, m + (w - 14) * SS, m + (h - 14) * SS], radius=10 * SS,
                        outline=rgb(col), width=3 * SS)
    d.text((m + w * SS / 2, m + h * SS / 2), text, font=f, fill=rgb(col), anchor="mm", **_kw(text))
    # ink texture: knock out speckles
    rng = np.random.default_rng(3)
    a = np.asarray(img).copy()
    holes = rng.random(a.shape[:2]) < 0.06
    a[..., 3] = np.where(holes, (a[..., 3] * 0.35).astype("uint8"), a[..., 3])
    img = Image.fromarray(a, "RGBA").rotate(e.get("rot", -12), resample=Image.BICUBIC, expand=True)
    return _finish(img)


def sprite_note(e):
    w, h = e.get("w", 820), 132
    img, m = rrect(w, h, 26, fill="#FFFFFF")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m + (w - 16) * SS, m, m + w * SS, m + h * SS], radius=8 * SS, fill=rgb(C["red"]))
    cx, cy = m + 72 * SS, m + h / 2 * SS
    d.ellipse([cx - 34 * SS, cy - 34 * SS, cx + 34 * SS, cy + 34 * SS], fill=rgb(C["red_lt"]))
    d.text((cx, cy + 2 * SS), "!", font=font("latin", 40), fill=rgb(C["red"]), anchor="mm")
    d.text((m + (w - 50) * SS, cy), e["text"], font=font("messiri", 42, 700), fill=rgb(C["ink"]), anchor="rm",
           **_kw(e["text"]))
    return _finish(img)


def sprite_check_row(e):
    """Set `light` on an ivory scene, where the translucent card and ivory label vanish."""
    w, h = e.get("w", 840), 120
    if e.get("light"):
        img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2, shadow=True)
        label, box = rgb(C["ink"]), rgb(C["gold"])
    else:
        img, m = rrect(w, h, 26, fill=(255, 255, 255, 30), outline=C["gold"], ow=2, shadow=False)
        label, box = rgb(C["ivory"]), rgb(C["gold_lt"])
    d = ImageDraw.Draw(img)
    bx, by = m + (w - 80) * SS, m + h / 2 * SS
    d.rounded_rectangle([bx - 30 * SS, by - 30 * SS, bx + 30 * SS, by + 30 * SS], radius=10 * SS,
                        outline=box, width=4 * SS)
    d.text((bx - 70 * SS, by), e["text"], font=font("cairo", e.get("size", 44), 700),
           fill=label, anchor="rm", **_kw(e["text"]))
    return _finish(img)


def sprite_tick(e):
    r = 34
    img, m = canvas(2 * r, 2 * r, 10)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse([m, m, m + 2 * r * SS, m + 2 * r * SS], fill=255)
    fill_mask(img, mask, None, GOLD_SOFT, 45)
    ImageDraw.Draw(img).text((m + r * SS, m + r * SS + 2 * SS), "✓", font=font("latin", 44),
                             fill=rgb(C["deep"]), anchor="mm")
    return _finish(img)


def sprite_step(e):
    w, h = e.get("w", 920), 138
    img, m = rrect(w, h, 30, fill="#FFFFFF")
    d = ImageDraw.Draw(img)
    cx, cy = m + (w - 70) * SS, m + h / 2 * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([cx - 46 * SS, cy - 46 * SS, cx + 46 * SS, cy + 46 * SS], fill=255)
    fill_mask(img, disc, None, [C["emerald"], C["deep"]], 90)
    ring = Image.new("L", img.size, 0)
    ImageDraw.Draw(ring).ellipse([cx - 46 * SS, cy - 46 * SS, cx + 46 * SS, cy + 46 * SS], outline=255, width=4 * SS)
    fill_mask(img, ring, None, GOLD, 45)
    d.text((cx, cy + 2 * SS), str(e["n"]), font=font("rakkas", 54), fill=rgb(C["gold_lt"]), anchor="mm")
    d.text((cx - 80 * SS, cy - 22 * SS), e["title"], font=font("messiri", 46, 700), fill=rgb(C["forest"]),
           anchor="rm", **_kw(e["title"]))
    d.text((cx - 80 * SS, cy + 34 * SS), e["desc"], font=font("almarai", 31), fill=rgb(C["muted"]), anchor="rm",
           **_kw(e["desc"]))
    return _finish(img)


def sprite_star(e):
    r = e.get("r", 60)
    img, m = canvas(2 * r, 2 * r, 10)
    pts = []
    for k in range(16):
        rr = r if k % 2 == 0 else r * 0.76
        a = math.radians(k * 22.5)
        pts.append((m + (r + rr * math.cos(a)) * SS, m + (r + rr * math.sin(a)) * SS))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    fill_mask(img, mask, None, GOLD_SOFT, 45)
    ImageDraw.Draw(img).ellipse([m + r * 0.62 * SS, m + r * 0.62 * SS, m + r * 1.38 * SS, m + r * 1.38 * SS],
                                fill=rgb(C["deep"]))
    return _finish(img)


def sprite_line(e):
    w = e.get("w", 600)
    img, m = canvas(w, 24, 6)
    d = ImageDraw.Draw(img)
    cy = m + 12 * SS
    d.rectangle([m, cy - 2 * SS, m + (w / 2 - 26) * SS, cy + 2 * SS], fill=rgb(C["gold"]))
    d.rectangle([m + (w / 2 + 26) * SS, cy - 2 * SS, m + w * SS, cy + 2 * SS], fill=rgb(C["gold"]))
    cx = m + w / 2 * SS
    d.polygon([(cx, cy - 12 * SS), (cx + 12 * SS, cy), (cx, cy + 12 * SS), (cx - 12 * SS, cy)], fill=rgb(C["gold"]))
    return _finish(img)


def sprite_photo(e):
    """Cut-out person from brand/people, trimmed and scaled to `height`, with a soft shadow."""
    path = os.path.join(kit.PEOPLE, e["name"] + ".png")
    im = kit.trim_alpha(Image.open(path).convert("RGBA"))
    h = e.get("height", 900)
    w = int(im.width * h / im.height)
    im = im.resize((w * SS, h * SS), Image.LANCZOS)
    img, m = canvas(w, h, 40)
    mask = Image.new("L", img.size, 0)
    mask.paste(im.getchannel("A"), (m, m))
    drop_shadow(img, mask, alpha=0.45, blur=22, dy=14)
    img.alpha_composite(im, (m, m))
    return _finish(img)


def sprite_weekstrip(e):
    """A single week of the plan: seven day cells read right-to-left, the day that carries
    the week's one deliverable filled with gold foil, the rest quiet ivory. `title` sits on a
    gold rail above the cells and `out` names the deliverable under the gold day.
    Written for the daily reel of 23 Dec 2026 (the weekly-outcome plan)."""
    w = e.get("w", 900)
    rail, cellh = 74, 128
    h = rail + cellh + 70
    img, m = rrect(w, h, 26, fill="#FFFFFF" if e.get("light", True) else (255, 255, 255, 30),
                   outline=C["gold"], ow=2)
    d = ImageDraw.Draw(img)
    bar = Image.new("L", img.size, 0)
    bd = ImageDraw.Draw(bar)
    bd.rounded_rectangle([m, m, m + w * SS, m + rail * SS], radius=26 * SS, fill=255)
    bd.rectangle([m, m + (rail - 28) * SS, m + w * SS, m + rail * SS], fill=255)
    fill_mask(img, bar, None, GOLD, 0)
    d.text((m + w / 2 * SS, m + rail / 2 * SS), e["title"], font=font("cairo", e.get("tsize", 32), 900),
           fill=rgb(C["deep"]), anchor="mm", **_kw(e["title"]))

    days = e.get("days", ["الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"])
    mark = e.get("mark", 3)
    pad = 16
    cw = (w - 2 * pad) / len(days)
    top = m + (rail + 14) * SS
    for i, nm in enumerate(days):
        x0 = m + (w - pad - (i + 1) * cw) * SS          # right-to-left
        xc = x0 + cw / 2 * SS
        box = Image.new("L", img.size, 0)
        ImageDraw.Draw(box).rounded_rectangle(
            [x0 + 5 * SS, top, x0 + (cw - 5) * SS, top + cellh * SS], radius=16 * SS, fill=255)
        if i == mark:
            fill_mask(img, box, None, GOLD_SOFT, 45)
            dayc, numc = rgb(C["deep"]), rgb(C["forest"])
        else:
            fill_mask(img, box, C["cream"])
            dayc, numc = rgb(C["muted"]), rgb("#AFB9B2")
        d.text((xc, top + 42 * SS), nm, font=font("cairo", 24, 900 if i == mark else 700),
               fill=dayc, anchor="mm", **_kw(nm))
        d.text((xc, top + 90 * SS), e.get("ticks", ["٣٠٠", "٣٠٠", "٣٠٠", "مخرج", "٣٠٠", "—", "مراجعة"])[i],
               font=font("cairo", 22, 800 if i == mark else 700), fill=numc, anchor="mm",
               **_kw(e.get("ticks", ["—"] * 7)[i]))
    if e.get("out"):
        d.text((m + w / 2 * SS, m + (rail + cellh + 42) * SS), e["out"], font=font("cairo", 27, 800),
               fill=rgb(C["forest"]), anchor="mm", **_kw(e["out"]))
    return _finish(img)


def sprite_arch(e):
    """Mihrab arch: gold rim, emerald fill with a faint star lattice, glowing top."""
    w, h = e.get("w", 760), e.get("h", 1100)
    img, m = canvas(w, h, 30)
    cx = m + w * SS / 2
    spring = m + w * 0.55 * SS

    def path(inset):
        x0, x1, y0 = m + inset * SS, m + (w - inset) * SS, m + inset * SS
        pts = [(x0, m + h * SS + 40 * SS), (x0, spring)]
        for i in range(1, 49):
            q = i / 48
            pts.append((x0 + (cx - x0) * q, spring - (spring - y0) * math.sin(q * math.pi / 2) ** 0.85))
        for i in range(1, 49):
            q = i / 48
            pts.append((cx + (x1 - cx) * q, y0 + (spring - y0) * (1 - math.cos(q * math.pi / 2)) ** 0.85))
        pts += [(x1, spring), (x1, m + h * SS + 40 * SS)]
        return pts

    outer = Image.new("L", img.size, 0)
    ImageDraw.Draw(outer).polygon(path(0), fill=255)
    drop_shadow(img, outer, alpha=0.5, blur=24, dy=10)
    fill_mask(img, outer, None, GOLD, 30)
    inner = Image.new("L", img.size, 0)
    ImageDraw.Draw(inner).polygon(path(14), fill=255)
    fill_mask(img, inner, None, [C["emerald"], C["forest"], C["deep"]], 90)
    lat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lat)
    cell, rr = 130 * SS, 130 * SS * 0.42
    y, row = 0, 0
    while y < img.height + cell:
        x = cell / 2 if row % 2 else 0
        while x < img.width + cell:
            pts = [(x + (rr if k % 2 == 0 else rr * 0.76) * math.cos(math.radians(k * 22.5)),
                    y + (rr if k % 2 == 0 else rr * 0.76) * math.sin(math.radians(k * 22.5))) for k in range(16)]
            d.line(pts + [pts[0]], fill=rgb(C["gold"])[:3] + (60,), width=2 * SS)
            x += cell
        y += cell * 0.866
        row += 1
    lat.putalpha(Image.fromarray(np.minimum(np.asarray(lat.getchannel("A")), np.asarray(inner)), "L"))
    img.alpha_composite(lat)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - w * 0.38 * SS, m + 80 * SS, cx + w * 0.38 * SS, m + 80 * SS + w * 0.76 * SS],
                                 fill=rgb(C["gold_lt"])[:3] + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(60 * SS))
    glow.putalpha(Image.fromarray(np.minimum(np.asarray(glow.getchannel("A")), np.asarray(inner)), "L"))
    img.alpha_composite(glow)
    return _finish(img)


def sprite_badge(e):
    """Round gold badge with a big number and a small label."""
    r = e.get("r", 110)
    img, m = canvas(2 * r, 2 * r, 30)
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([m, m, m + 2 * r * SS, m + 2 * r * SS], fill=255)
    drop_shadow(img, disc, alpha=0.5, blur=16, dy=10)
    fill_mask(img, disc, None, GOLD_SOFT, 45)
    d = ImageDraw.Draw(img)
    d.ellipse([m + 10 * SS, m + 10 * SS, m + (2 * r - 10) * SS, m + (2 * r - 10) * SS], outline=rgb(C["deep"]),
              width=3 * SS)
    cx, cy = m + r * SS, m + r * SS
    d.text((cx, cy - r * 0.16 * SS), e["big"], font=font("cairo", r * 0.56, 900), fill=rgb(C["deep"]), anchor="mm")
    d.text((cx, cy + r * 0.36 * SS), e["small"], font=font("cairo", r * 0.2, 800), fill=rgb(C["deep"]), anchor="mm",
           **_kw(e["small"]))
    return _finish(img)


# ------------------------------------------------------------------ week-2 sprites
def sprite_seal(e):
    """Gold certification seal -- the motion twin of the seal on this week's designs."""
    r = e.get("r", 130)
    img, m = canvas(2 * r, 2 * r, 36)
    cx, cy = m + r * SS, m + r * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([m, m, m + 2 * r * SS, m + 2 * r * SS], fill=255)
    drop_shadow(img, disc, alpha=0.55, blur=20, dy=12)
    fill_mask(img, disc, None, GOLD, 40)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - (r - 17) * SS, cy - (r - 17) * SS, cx + (r - 17) * SS, cy + (r - 17) * SS],
              outline=rgb(C["deep"]), width=3 * SS)
    for k in range(16):
        a = math.radians(k * 22.5)
        px, py = cx + (r - 8) * SS * math.cos(a), cy + (r - 8) * SS * math.sin(a)
        d.polygon([(px, py - 5 * SS), (px + 5 * SS, py), (px, py + 5 * SS), (px - 5 * SS, py)],
                  fill=rgb(C["gold_dk"]))
    d.text((cx, cy - r * 0.20 * SS), e["big"], font=font("cairo", r * 0.36, 900), fill=rgb(C["deep"]),
           anchor="mm", **_kw(e["big"]))
    d.text((cx, cy + r * 0.30 * SS), e["small"], font=font("cairo", r * 0.19, 800), fill=rgb(C["deep"]),
           anchor="mm", **_kw(e["small"]))
    return _finish(img)


def sprite_scale5(e):
    """A five-point rating row; one option is already ticked in gold."""
    w, h = e.get("w", 860), 152
    img, m = rrect(w, h, 26, fill="#FFFFFF")
    d = ImageDraw.Draw(img)
    d.text((m + (w - 40) * SS, m + 46 * SS), e["text"], font=font("cairo", 38, 700),
           fill=rgb(C["ink"]), anchor="rm", **_kw(e["text"]))
    for k in range(5):
        px, py = m + (w - 70 - k * 86) * SS, m + 108 * SS
        if k == e.get("mark", 0):
            disc = Image.new("L", img.size, 0)
            ImageDraw.Draw(disc).ellipse([px - 26 * SS, py - 26 * SS, px + 26 * SS, py + 26 * SS], fill=255)
            fill_mask(img, disc, None, GOLD_SOFT, 45)
            d.text((px, py + 2 * SS), "\u2713", font=font("latin", 26), fill=rgb(C["deep"]), anchor="mm")
        else:
            d.ellipse([px - 26 * SS, py - 26 * SS, px + 26 * SS, py + 26 * SS], outline=rgb("#E0D7C2"),
                      width=4 * SS)
    return _finish(img)


def sprite_bar(e):
    """Labelled meter. Pair it with the `wipe` animation and the gold track fills RTL.
    Set `light` on an ivory scene: the translucent-white card and ivory label vanish there."""
    w, h = e.get("w", 820), 120
    if e.get("light"):
        img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2, shadow=True)
        label, track_bg = rgb(C["ink"]), rgb("#E4DAC2")
    else:
        img, m = rrect(w, h, 26, fill=(255, 255, 255, 30), outline=C["gold"], ow=2, shadow=False)
        label, track_bg = rgb(C["ivory"]), rgb("#06170F")
    d = ImageDraw.Draw(img)
    d.text((m + (w - 36) * SS, m + 40 * SS), e["text"], font=font("cairo", 36, 700),
           fill=label, anchor="rm", **_kw(e["text"]))
    tx0, tx1, ty = m + 36 * SS, m + (w - 36) * SS, m + 80 * SS
    d.rounded_rectangle([tx0, ty, tx1, ty + 22 * SS], radius=11 * SS, fill=track_bg)
    track = Image.new("L", img.size, 0)
    ImageDraw.Draw(track).rounded_rectangle([tx0, ty, tx1, ty + 22 * SS], radius=11 * SS, fill=255)
    fill_mask(img, track, None, GOLD, 0)
    return _finish(img)


def sprite_quote(e):
    """A committee question on a white card with a gold spine."""
    f = font("cairo", e.get("size", 40), 700)
    t = e["text"]
    l, tt, r, b = f.getbbox(t, **_kw(t))
    w, h = (r - l) / SS + 150, 126
    img, m = rrect(w, h, 24, fill="#FFFFFF")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m + (w - 15) * SS, m + 10 * SS, m + (w - 4) * SS, m + (h - 10) * SS],
                        radius=5 * SS, fill=rgb(C["gold"]))
    d.text((m + 48 * SS, m + h / 2 * SS), "?", font=font("latin", 46), fill=rgb(C["sand"]), anchor="mm")
    d.text((m + (w - 42) * SS, m + h / 2 * SS), t, font=f, fill=rgb(C["ink"]), anchor="rm", **_kw(t))
    return _finish(img)


def sprite_slide_card(e):
    """A miniature defence slide: emerald title bar, text lines and a small gold chart."""
    w, h = e.get("w", 620), 376
    img, m = rrect(w, h, 20, gradient=[C["ivory"], "#F1EADB"], angle=90)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m + 40 * SS, m + 38 * SS, m + (w - 40) * SS, m + 86 * SS], radius=10 * SS,
                        fill=rgb(C["forest"]))
    for i in range(3):
        yy = m + (126 + i * 40) * SS
        ww = (w - 96) * (0.62 if i % 2 == 0 else 0.42)
        d.rounded_rectangle([m + (w - 40) * SS - ww * SS, yy, m + (w - 40) * SS, yy + 16 * SS],
                            radius=8 * SS, fill=rgb("#DDD3C0"))
    for i, bh in enumerate((70, 112, 152)):
        bx = m + (56 + i * 62) * SS
        disc = Image.new("L", img.size, 0)
        ImageDraw.Draw(disc).rounded_rectangle(
            [bx, m + (h - 54) * SS - bh * SS, bx + 44 * SS, m + (h - 54) * SS], radius=8 * SS, fill=255)
        fill_mask(img, disc, None, GOLD_SOFT, 90)
    return _finish(img)


# ------------------------------------------------------------------ ad-01 sprites (Nov 2026)
def sprite_fullbleed(e):
    """A photograph filling the whole frame, with a wash over it so type stays legible.
    Use this instead of a cut-out when the picture should BE the scene, not sit on it."""
    src = os.path.join(kit.PEOPLE, e["name"])
    img = Image.open(src).convert("RGBA")
    if img.mode == "RGBA" and e.get("flatten", True):
        bed = Image.new("RGBA", img.size, rgb(e.get("behind", C["deep"])))
        img = Image.alpha_composite(bed, img)
    img = filmic.cover(img, (RW, RH))
    if e.get("saturate", 1.0) != 1.0:
        img = ImageEnhance.Color(img).enhance(e["saturate"])
    if e.get("tint"):
        wash = Image.new("RGBA", img.size, rgb(e["tint"])[:3] + (int(255 * e.get("tint_a", 0.3)),))
        img = Image.alpha_composite(img, wash)
    img = Image.alpha_composite(img, filmic.scrim(img.size, e.get("scrim_top", 0.15),
                                                  e.get("scrim", 0.8),
                                                  rgb(e.get("scrim_color", C["night"]))[:3]))
    return img


def sprite_bookwall(e):
    """A full library wall of thesis spines on emerald shelves; one hero spine in the middle
    carries a gold-foil title, so a camera can start tight on it and pull back to the wall."""
    W, H = e.get("w", 1080), e.get("h", 1500)
    hx, hy = e.get("hero_x", 540), e.get("hero_y", 860)
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(e.get("seed", 4))
    shelf_h, board = 250, 26
    cols = [C["emerald"], C["forest"], C["deep"], C["red"], "#7A2C2C", C["sand"], "#2F6B4A", C["gold_dk"]]
    top = 0
    while top < H:
        base = top + shelf_h
        x = -20
        placed = False
        while x < W + 20:
            bw = int(rng.integers(44, 84))
            bh = int(rng.integers(170, 228))
            hero = (top <= hy < base) and not placed and x + bw > hx - 60
            if hero:   # the hero spine sits exactly centred on hero_x
                x, bw, bh = hx - 60, 120, 232
                placed = True
            col = C["emerald"] if hero else cols[int(rng.integers(0, len(cols)))]
            x0, x1, y0 = x, x + bw, base - bh
            d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, base * SS], radius=6 * SS, fill=rgb(col))
            # spine shading + gold bands
            d.rectangle([x0 * SS, y0 * SS, (x0 + 6) * SS, base * SS], fill=(0, 0, 0, 40))
            band = rgb(C["gold"])
            for by in (y0 + 18, base - 30):
                d.rectangle([(x0 + 6) * SS, by * SS, (x1 - 6) * SS, (by + 5) * SS], fill=band)
            if hero:
                f = font("cairo", 25, 900)
                txt = e.get("hero_text", "رسالة ماجستير")
                tl = Image.new("RGBA", (300 * SS, 70 * SS), (0, 0, 0, 0))
                m = Image.new("L", tl.size, 0)
                ImageDraw.Draw(m).text((tl.width / 2, tl.height / 2), txt, font=f, fill=255, anchor="mm", **_kw(txt))
                fill_mask(tl, m, None, FOIL, 0)
                tl = tl.rotate(90, expand=True)
                img.alpha_composite(tl, (int((x0 + bw / 2) * SS - tl.width / 2), int((y0 + bh / 2) * SS - tl.height / 2)))
            else:
                d.rounded_rectangle([(x0 + bw * 0.3) * SS, (y0 + 50) * SS, (x1 - bw * 0.3) * SS, (base - 50) * SS],
                                    radius=4 * SS, fill=rgb(C["gold_lt"])[:3] + (70,))
            x += bw + int(rng.integers(2, 6))
        # shelf board
        d.rectangle([0, base * SS, W * SS, (base + board) * SS], fill=rgb("#3B2A16"))
        d.rectangle([0, base * SS, W * SS, (base + 5) * SS], fill=rgb(C["gold"]))
        top = base + board
    return _finish(img)


def sprite_chapter(e):
    """A chapter page card: gold spine, chapter tag on the right, title."""
    w, h = e.get("w", 760), 112
    img, m = rrect(w, h, 18, gradient=[C["ivory"], "#F1E8D6"], angle=90)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m + (w - 14) * SS, m, m + w * SS, m + h * SS], radius=6 * SS, fill=rgb(C["gold"]))
    tag = e.get("tag", "")
    ft = font("cairo", 28, 800)
    tb = ft.getbbox(tag, **_kw(tag))
    tw = (tb[2] - tb[0]) / SS + 40
    d.rounded_rectangle([m + (w - 40 - tw) * SS, m + (h / 2 - 26) * SS, m + (w - 40) * SS, m + (h / 2 + 26) * SS],
                        radius=26 * SS, fill=rgb(C["forest"]))
    d.text((m + (w - 40 - tw / 2) * SS, m + h / 2 * SS), tag, font=ft, fill=rgb(C["gold_lt"]), anchor="mm", **_kw(tag))
    d.text((m + (w - 64 - tw) * SS, m + h / 2 * SS), e["text"], font=font("cairo", 38, 800), fill=rgb(C["ink"]),
           anchor="rm", **_kw(e["text"]))
    return _finish(img)


def sprite_hardcover(e):
    """Bound thesis: emerald hardcover, gold double frame, star, gold-foil title."""
    w, h = e.get("w", 640), e.get("h", 700)
    img, m = rrect(w, h, 22, gradient=[C["emerald"], C["forest"], C["deep"]], angle=90)
    d = ImageDraw.Draw(img)
    d.rectangle([m, m, m + 26 * SS, m + h * SS], fill=(0, 0, 0, 60))
    for inset, wd in ((34, 4), (48, 2)):
        fr = Image.new("L", img.size, 0)
        ImageDraw.Draw(fr).rounded_rectangle([m + inset * SS, m + inset * SS, m + (w - inset) * SS, m + (h - inset) * SS],
                                             radius=14 * SS, outline=255, width=wd * SS)
        fill_mask(img, fr, None, GOLD, 30)
    cx = m + w / 2 * SS
    r = 58
    pts = []
    for k in range(16):
        rr = r if k % 2 == 0 else r * 0.76
        a = math.radians(k * 22.5)
        pts.append((cx + rr * SS * math.cos(a), m + (h * 0.3) * SS + rr * SS * math.sin(a)))
    st = Image.new("L", img.size, 0)
    ImageDraw.Draw(st).polygon(pts, fill=255)
    fill_mask(img, st, None, GOLD_SOFT, 45)
    for txt, yy, sz in ((e.get("title", "رسالة ماجستير"), 0.55, 66), (e.get("sub", ""), 0.7, 34)):
        if not txt:
            continue
        mk = Image.new("L", img.size, 0)
        ImageDraw.Draw(mk).text((cx, m + h * yy * SS), txt, font=font("cairo", sz, 900), fill=255, anchor="mm", **_kw(txt))
        fill_mask(img, mk, None, FOIL, 90)
    return _finish(img)


def sprite_veil(e):
    """Translucent deep panel / top veil that keeps HUD text readable over busy footage."""
    w, h = e.get("w", 1080), e.get("h", 400)
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    a = e.get("alpha", 215)
    if e.get("fade") == "down":   # solid at the top, fading out downwards
        col = np.array(rgb(C["night"])[:3], dtype=np.uint8)
        arr = np.zeros((h * SS, w * SS, 4), dtype=np.uint8)
        arr[..., :3] = col
        arr[..., 3] = (a * np.clip(1 - np.linspace(0, 1, h * SS) ** 1.6, 0, 1))[:, None].astype(np.uint8)
        return _finish(Image.fromarray(arr, "RGBA"))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=e.get("radius", 36) * SS,
                                          fill=rgb(C["night"])[:3] + (a,), outline=rgb(C["gold"])[:3] + (160,),
                                          width=2 * SS)
    return _finish(img)


def add_shine(spr, p):
    """Diagonal light sweep across a sprite (gold-foil glint), p = 0..1."""
    w, h = spr.size
    band = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(band)
    cx = -0.3 * w + p * 1.6 * w
    bw = w * 0.12
    d.polygon([(cx - bw, 0), (cx + bw, 0), (cx + bw - h * 0.5, h), (cx - bw - h * 0.5, h)], fill=150)
    band = band.filter(ImageFilter.GaussianBlur(max(2, bw * 0.35)))
    band = Image.fromarray(np.minimum(np.asarray(band), np.asarray(spr.getchannel("A"))), "L")
    out = spr.copy()
    white = Image.new("RGBA", (w, h), (255, 248, 225, 255))
    out.paste(white, (0, 0), band)
    out.putalpha(spr.getchannel("A"))
    return out


class Counter:
    """`counter`: a number that counts up (e.g. the approved +5000), gold foil, eased."""

    def __init__(self, e):
        self.e = e
        self.cache = {}

    def sprite(self, n):
        if n not in self.cache:
            e = self.e
            txt = f'{e.get("prefix", "+")}{n}{e.get("suffix", "")}'
            self.cache[n] = sprite_text({"text": txt, "font": "cairo", "size": e.get("size", 180), "wght": 900,
                                         "gradient": e.get("gradient", "gold"), "color": e.get("color", "#FFFFFF"),
                                         "dark_bg": e.get("dark_bg", True), "shadow": e.get("shadow", True)})
        return self.cache[n]

    def draw(self, f, t):
        e = self.e
        t0, dur = e.get("t", 0), e.get("dur", 1.2)
        if t < t0:
            return
        p = clamp((t - t0) / dur)
        q = 1 - (1 - p) ** 3
        n = int(round(e["value"] * q / e.get("step", 1))) * e.get("step", 1)
        sc = 1.0 + (0.08 * math.sin(clamp((t - t0 - dur) / 0.3) * math.pi) if t > t0 + dur else 0)
        place(f, self.sprite(n), e["x"], e["y"], clamp((t - t0) / 0.2), sc)


# ------------------------------------------------------------------ week-3 sprites (Nov 2026)
def sprite_lensview(e):
    """A reading lens with the one sharp line inside it -- the motion twin of this week's lens
    design. Foil rim, emerald glass, and the sentence already in focus."""
    r = e.get("r", 300)
    img, m = canvas(2 * r, 2 * r, 44)
    cx = cy = m + r * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS], fill=255)
    drop_shadow(img, disc, alpha=0.5, blur=22, dy=14)
    fill_mask(img, disc, None, [C["emerald"], C["deep"]], 100)
    d = ImageDraw.Draw(img)
    if e.get("label"):
        d.text((cx, cy - r * 0.54 * SS), e["label"], font=font("cairo", r * 0.11, 800),
               fill=rgb(C["gold_lt"]), anchor="mm", **_kw(e["label"]))
    lines = e.get("lines", [])
    fs = e.get("size", r * 0.155)
    for i, ln in enumerate(lines):
        yy = cy + (i - (len(lines) - 1) / 2) * fs * 1.5 * SS
        d.text((cx, yy), ln, font=font("cairo", fs, 900), fill=rgb(C["ivory"]), anchor="mm", **_kw(ln))
    ring = Image.new("L", img.size, 0)
    ImageDraw.Draw(ring).ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS],
                                 outline=255, width=int(r * 0.09 * SS))
    fill_mask(img, ring, None, GOLD, 35)
    return _finish(img)


def sprite_fancard(e):
    """One card of a fanned hand: foil head bar, bullet lines, and its own tilt."""
    w, h = e.get("w", 300), e.get("h", 400)
    img, m = rrect(w, h, 24, gradient=["#FFFFFF", "#F1E9D9"], angle=90)
    d = ImageDraw.Draw(img)
    bar = Image.new("L", img.size, 0)
    ImageDraw.Draw(bar).rounded_rectangle([m + 18 * SS, m + 18 * SS, m + (w - 18) * SS,
                                           m + 92 * SS], radius=16 * SS, fill=255)
    fill_mask(img, bar, None, GOLD_SOFT, 0)
    d.text((m + w / 2 * SS, m + 55 * SS), e["name"], font=font("cairo", e.get("size", 32), 900),
           fill=rgb(C["deep"]), anchor="mm", **_kw(e["name"]))
    for i, ln in enumerate(e.get("lines", [])):
        yy = m + (152 + i * 66) * SS
        dx = m + (w - 40) * SS
        d.polygon([(dx, yy - 10 * SS), (dx + 10 * SS, yy), (dx, yy + 10 * SS),
                   (dx - 10 * SS, yy)], fill=rgb(C["gold"]))
        d.text((dx - 28 * SS, yy), ln, font=font("cairo", 25, 700), fill=rgb(C["ink"]), anchor="rm",
               **_kw(ln))
    if e.get("rot"):
        img = img.rotate(e["rot"], resample=Image.BICUBIC, expand=True)
    return _finish(img)


def sprite_ticket(e):
    """A perforated voucher with the notches really torn out of its edges."""
    w, h, perf = e.get("w", 700), e.get("h", 700), e.get("perf", 214)
    img, m = rrect(w, h, 30, gradient=["#FFFFFF", "#FBF6EA"], angle=90)
    d = ImageDraw.Draw(img)
    stub = Image.new("L", img.size, 0)
    sd = ImageDraw.Draw(stub)
    sd.rounded_rectangle([m, m, m + w * SS, m + perf * SS], radius=30 * SS, fill=255)
    sd.rectangle([m, m + (perf - 34) * SS, m + w * SS, m + perf * SS], fill=255)
    fill_mask(img, stub, None, [C["forest"], C["emerald"]], 110)
    d.text((m + w / 2 * SS, m + 74 * SS), e["stub1"], font=font("cairo", 32, 800),
           fill=rgb(C["gold_lt"]), anchor="mm", **_kw(e["stub1"]))
    d.text((m + w / 2 * SS, m + 150 * SS), e["stub2"], font=font("cairo", 62, 900),
           fill=rgb(C["ivory"]), anchor="mm", **_kw(e["stub2"]))
    for i, st in enumerate(e.get("steps", [])):
        yy = m + (perf + 110 + i * 124) * SS
        cxd = m + (w - 86) * SS
        disc = Image.new("L", img.size, 0)
        ImageDraw.Draw(disc).ellipse([cxd - 42 * SS, yy - 42 * SS, cxd + 42 * SS, yy + 42 * SS],
                                     fill=255)
        fill_mask(img, disc, None, GOLD_SOFT, 45)
        d.text((cxd, yy + 2 * SS), st["n"], font=font("cairo", 38, 900), fill=rgb(C["deep"]),
               anchor="mm", **_kw(st["n"]))
        d.text((cxd - 70 * SS, yy - 22 * SS), st["t"], font=font("cairo", 33, 900),
               fill=rgb(C["forest"]), anchor="rm", **_kw(st["t"]))
        d.text((cxd - 70 * SS, yy + 30 * SS), st["d"], font=font("cairo", 24, 700),
               fill=rgb(C["muted"]), anchor="rm", **_kw(st["d"]))
    for k in range(18):
        dx = m + (40 + k * 36) * SS
        d.rounded_rectangle([dx, m + (perf + 26) * SS, dx + 20 * SS, m + (perf + 30) * SS],
                            radius=2 * SS, fill=rgb("#D9CFB6"))
    for ex in (m, m + w * SS):
        d.ellipse([ex - 30 * SS, m + (perf - 4) * SS, ex + 30 * SS, m + (perf + 56) * SS],
                  fill=(0, 0, 0, 0))
    return _finish(img)


def sprite_monthcard(e):
    """A month on the wall with the agreed milestones ringed in gold."""
    w = e.get("w", 700)
    head, wk, rowh = 92, 56, 72
    h = head + wk + 5 * rowh + 22
    img, m = rrect(w, h, 26, fill="#FFFFFF")
    d = ImageDraw.Draw(img)
    bar = Image.new("L", img.size, 0)
    bd = ImageDraw.Draw(bar)
    bd.rounded_rectangle([m, m, m + w * SS, m + head * SS], radius=26 * SS, fill=255)
    bd.rectangle([m, m + (head - 30) * SS, m + w * SS, m + head * SS], fill=255)
    fill_mask(img, bar, None, [C["forest"], C["emerald"]], 0)
    d.text((m + w / 2 * SS, m + head / 2 * SS), e["month"], font=font("cairo", 34, 900),
           fill=rgb(C["ivory"]), anchor="mm", **_kw(e["month"]))
    cw = (w - 40) / 7
    cx0 = m + (w - 20 - cw / 2) * SS
    for i, nm in enumerate(e.get("weekdays", [])):
        d.text((cx0 - i * cw * SS, m + (head + wk / 2) * SS), nm, font=font("cairo", 22, 800),
               fill=rgb(C["muted"]), anchor="mm", **_kw(nm))
    marks = set(e.get("marks", []))
    day = 1 - e.get("start_col", 0)
    for r in range(5):
        for i in range(7):
            n = day + r * 7 + i
            if n < 1 or n > e.get("days", 30):
                continue
            x = cx0 - i * cw * SS
            y = m + (head + wk + r * rowh + rowh / 2) * SS
            if n in marks:
                disc = Image.new("L", img.size, 0)
                ImageDraw.Draw(disc).ellipse([x - 29 * SS, y - 29 * SS, x + 29 * SS, y + 29 * SS],
                                             fill=255)
                fill_mask(img, disc, None, GOLD_SOFT, 45)
                d.text((x, y + 2 * SS), str(n), font=font("cairo", 27, 900), fill=rgb(C["deep"]),
                       anchor="mm")
            else:
                d.text((x, y + 2 * SS), str(n), font=font("cairo", 25, 700), fill=rgb("#AFB9B2"),
                       anchor="mm")
    return _finish(img)


def sprite_crowd(e):
    """A field of respondents: the ones that count are gold, the rest hollow outlines."""
    cols, rows, step = e.get("cols", 8), e.get("rows", 4), e.get("step", 104)
    w, h = (cols - 1) * step + 70, (rows - 1) * step + 90
    img, m = canvas(w, h, 24)
    d = ImageDraw.Draw(img)
    out = set(e.get("excluded", []))
    for j in range(rows):
        for i in range(cols):
            x = m + (35 + i * step) * SS
            y = m + (36 + j * step) * SS
            if (j * cols + i) in out:
                d.ellipse([x - 17 * SS, y - 33 * SS, x + 17 * SS, y + 1 * SS],
                          outline=rgb("#4E6A5B"), width=3 * SS)
                d.rounded_rectangle([x - 28 * SS, y + 9 * SS, x + 28 * SS, y + 43 * SS],
                                    radius=16 * SS, outline=rgb("#4E6A5B"), width=3 * SS)
            else:
                hm = Image.new("L", img.size, 0)
                hd = ImageDraw.Draw(hm)
                hd.ellipse([x - 17 * SS, y - 33 * SS, x + 17 * SS, y + 1 * SS], fill=255)
                hd.rounded_rectangle([x - 28 * SS, y + 9 * SS, x + 28 * SS, y + 43 * SS],
                                     radius=16 * SS, fill=255)
                fill_mask(img, hm, None, GOLD_SOFT, 45)
    return _finish(img)


def sprite_scrollsheet(e):
    """An unrolled scroll: two foil rollers with the last chapter between them. Pair it with
    the `unroll` animation and it opens downward the way a scroll actually does."""
    w, h = e.get("w", 760), e.get("h", 520)
    img, m = canvas(w, h, 40)
    d = ImageDraw.Draw(img)
    body = Image.new("L", img.size, 0)
    ImageDraw.Draw(body).rectangle([m, m + 34 * SS, m + w * SS, m + (h - 34) * SS], fill=255)
    drop_shadow(img, body, alpha=0.45, blur=18, dy=12)
    fill_mask(img, body, None, ["#FFFDF6", "#F4EBD7"], 0)
    d.text((m + (w - 54) * SS, m + 112 * SS), e["title"], font=font("cairo", 38, 900),
           fill=rgb(C["forest"]), anchor="rm", **_kw(e["title"]))
    for i, ln in enumerate(e.get("items", [])):
        yy = m + (190 + i * 80) * SS
        dx = m + (w - 60) * SS
        disc = Image.new("L", img.size, 0)
        ImageDraw.Draw(disc).ellipse([dx - 26 * SS, yy - 26 * SS, dx + 26 * SS, yy + 26 * SS],
                                     fill=255)
        fill_mask(img, disc, None, GOLD_SOFT, 45)
        d.text((dx, yy + 2 * SS), str(i + 1), font=font("cairo", 26, 900), fill=rgb(C["deep"]),
               anchor="mm")
        d.text((dx - 48 * SS, yy), ln, font=font("cairo", 29, 800), fill=rgb(C["ink"]), anchor="rm",
               **_kw(ln))
    for yy in (m + 34 * SS, m + (h - 34) * SS):
        roll = Image.new("L", img.size, 0)
        ImageDraw.Draw(roll).rounded_rectangle([m - 20 * SS, yy - 34 * SS, m + (w + 20) * SS,
                                                yy + 34 * SS], radius=34 * SS, fill=255)
        fill_mask(img, roll, None, GOLD, 90)
        inner = Image.new("L", img.size, 0)
        ImageDraw.Draw(inner).rounded_rectangle([m - 6 * SS, yy - 15 * SS, m + (w + 6) * SS,
                                                 yy + 15 * SS], radius=15 * SS, fill=255)
        fill_mask(img, inner, None, GOLD_SOFT, 90)
    return _finish(img)


# ------------------------------------------------------------------ bank sprites (Nov 2026)
def sprite_hypocard(e):
    """A hypothesis card that carries its own verdict: the claim, a rule, and a gold or red
    chip reading مقبولة / مرفوضة. Pair with `flip` and it turns over to show the result."""
    w, h = e.get("w", 820), e.get("h", 230)
    img, m = rrect(w, h, 26, gradient=["#FFFFFF", "#F2EADA"], angle=90)
    d = ImageDraw.Draw(img)
    d.text((m + (w - 44) * SS, m + 68 * SS), e["label"], font=font("cairo", 26, 800),
           fill=rgb(C["muted"]), anchor="rm", **_kw(e["label"]))
    d.text((m + (w - 44) * SS, m + 138 * SS), e["text"], font=font("cairo", e.get("size", 38), 900),
           fill=rgb(C["ink"]), anchor="rm", **_kw(e["text"]))
    verdict = e.get("verdict")
    if verdict:
        ok = e.get("ok", True)
        f = font("cairo", 28, 900)
        l, t, r, b = f.getbbox(verdict, **_kw(verdict))
        cw = (r - l) / SS + 64
        chip = Image.new("L", img.size, 0)
        ImageDraw.Draw(chip).rounded_rectangle([m + 40 * SS, m + (h - 86) * SS,
                                                m + (40 + cw) * SS, m + (h - 28) * SS],
                                               radius=29 * SS, fill=255)
        if ok:
            fill_mask(img, chip, None, GOLD_SOFT, 0)
            fg = C["deep"]
        else:
            fill_mask(img, chip, C["red_lt"])
            fg = C["red"]
        d.text((m + (40 + cw / 2) * SS, m + (h - 57) * SS), verdict, font=f, fill=rgb(fg),
               anchor="mm", **_kw(verdict))
    return _finish(img)


def sprite_paperstack(e):
    """A real pile of papers: each sheet is built on its own, tilted about its own centre and
    laid down with a small offset, so the stack leans the way a read-through pile actually
    does. (The first version rotated every sheet about the image centre, which fanned them
    out like a comb instead of stacking them.)"""
    n = e.get("n", 7)
    w, h = e.get("w", 560), e.get("h", 700)
    pad = 120
    img, m = canvas(w + pad, h + pad, 30)
    cx, cy = img.width / 2, img.height / 2
    rng = np.random.default_rng(5)
    for k in range(n - 1, -1, -1):          # back sheet first
        sheet = Image.new("RGBA", (int(w * SS) + 40, int(h * SS) + 40), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sheet)
        box = [20, 20, 20 + w * SS, 20 + h * SS]
        sd.rounded_rectangle([box[0] + 6, box[1] + 10, box[2] + 6, box[3] + 10],
                             radius=14 * SS, fill=(90, 74, 40, 70))
        sd.rounded_rectangle(box, radius=14 * SS, fill=(255, 255, 255, 255),
                             outline=rgb("#DED4BD"), width=2 * SS)
        sd.rounded_rectangle([box[2] - 180 * SS, box[1] + 44 * SS, box[2] - 44 * SS,
                              box[1] + 76 * SS], radius=8 * SS, fill=rgb("#C9BD9C"))
        for j in range(11):
            yy = box[1] + (118 + j * 50) * SS
            ww = (w - 100) * (0.92 if j % 3 else 0.54)
            sd.rounded_rectangle([box[2] - 50 * SS - ww * SS, yy, box[2] - 50 * SS, yy + 12 * SS],
                                 radius=6 * SS, fill=rgb("#E7DFCE"))
        ang = -7 + 14 * (k / max(n - 1, 1)) + float(rng.normal(0, 1.1))
        sheet = sheet.rotate(ang, resample=Image.BICUBIC, expand=True)
        ox = int(cx - sheet.width / 2 + (k - (n - 1) / 2) * 9 * SS)
        oy = int(cy - sheet.height / 2 - (k - (n - 1) / 2) * 7 * SS)
        img.alpha_composite(sheet, (max(ox, 0), max(oy, 0)),
                            (max(-ox, 0), max(-oy, 0)))
    if e.get("label"):
        f = font("cairo", 34, 900)
        l, t, r, b = f.getbbox(e["label"], **_kw(e["label"]))
        cw = (r - l) / SS + 86
        chip = Image.new("L", img.size, 0)
        ImageDraw.Draw(chip).rounded_rectangle(
            [cx - cw / 2 * SS, cy + (h / 2 - 18) * SS, cx + cw / 2 * SS, cy + (h / 2 + 62) * SS],
            radius=40 * SS, fill=255)
        drop_shadow(img, chip, alpha=0.45, blur=14, dy=8)
        fill_mask(img, chip, None, GOLD, 0)
        ImageDraw.Draw(img).text((cx, cy + (h / 2 + 22) * SS), e["label"], font=f,
                                 fill=rgb(C["deep"]), anchor="mm", **_kw(e["label"]))
    return _finish(img)


def sprite_quartile(e):
    """The Scopus quartile ladder: four rungs, the named one lit in foil."""
    w = e.get("w", 760)
    rung, gap = 104, 20
    h = 4 * rung + 3 * gap
    img, m = canvas(w, h, 36)
    d = ImageDraw.Draw(img)
    on = e.get("on", "Q1")
    for i, q in enumerate(("Q4", "Q3", "Q2", "Q1")):
        yy = m + (h - (i + 1) * rung - i * gap) * SS
        ww = (0.62 + 0.125 * i) * w
        box = [m + (w - ww) * SS, yy, m + w * SS, yy + rung * SS]
        if q == on:
            mk = Image.new("L", img.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle(box, radius=18 * SS, fill=255)
            drop_shadow(img, mk, alpha=0.5, blur=16, dy=10)
            fill_mask(img, mk, None, GOLD, 0)
            fg, sub = C["deep"], C["deep"]
        else:
            d.rounded_rectangle(box, radius=18 * SS, fill=(255, 255, 255, 26),
                                outline=rgb(C["gold"]), width=2 * SS)
            fg, sub = C["ivory"], C["gold_lt"]
        d.text((box[0] + 40 * SS, (box[1] + box[3]) / 2), q, font=font("latin", 40),
               fill=rgb(fg), anchor="lm")
        lab = e.get("labels", {}).get(q)
        if lab:
            d.text((box[2] - 40 * SS, (box[1] + box[3]) / 2), lab, font=font("cairo", 26, 800),
                   fill=rgb(sub), anchor="rm", **_kw(lab))
    return _finish(img)


def sprite_player(e):
    """A course window: title bar, a foil play disc, and the module chips under it."""
    w, h = e.get("w", 820), e.get("h", 470)
    img, m = rrect(w, h, 26, fill="#FFFFFF")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m, m, m + w * SS, m + 70 * SS], radius=26 * SS, fill=rgb("#E7E0D0"))
    d.rectangle([m, m + 44 * SS, m + w * SS, m + 70 * SS], fill=rgb("#E7E0D0"))
    for i, col in enumerate((C["red"], C["gold"], C["jade"])):
        d.ellipse([m + (22 + i * 28) * SS, m + 24 * SS, m + (40 + i * 28) * SS, m + 42 * SS],
                  fill=rgb(col))
    if e.get("url"):
        d.rounded_rectangle([m + 130 * SS, m + 14 * SS, m + (w - 22) * SS, m + 56 * SS],
                            radius=21 * SS, fill=rgb("#FFFFFF"))
        d.text((m + (w - 42) * SS, m + 35 * SS), e["url"], font=font("cairo", 20, 700),
               fill=rgb(C["muted"]), anchor="rm", **_kw(e["url"]))
    vx0, vy0, vx1, vy1 = m + 24 * SS, m + 92 * SS, m + (w - 24) * SS, m + (h - 24) * SS
    scr = Image.new("L", img.size, 0)
    ImageDraw.Draw(scr).rounded_rectangle([vx0, vy0, vx1, vy1], radius=18 * SS, fill=255)
    fill_mask(img, scr, None, [C["emerald"], C["deep"]], 90)
    pcx, pcy = (vx0 + vx1) / 2, (vy0 + vy1) / 2
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([pcx - 82 * SS, pcy - 82 * SS, pcx + 82 * SS, pcy + 82 * SS], fill=255)
    drop_shadow(img, disc, alpha=0.5, blur=18, dy=10)
    fill_mask(img, disc, None, GOLD_SOFT, 45)
    d.polygon([(pcx - 26 * SS, pcy - 42 * SS), (pcx - 26 * SS, pcy + 42 * SS),
               (pcx + 46 * SS, pcy)], fill=rgb(C["deep"]))
    if e.get("caption"):
        d.text((pcx, vy1 - 44 * SS), e["caption"], font=font("cairo", 26, 800),
               fill=rgb(C["gold_lt"]), anchor="mm", **_kw(e["caption"]))
    return _finish(img)


# ------------------------------------------------------------------ week-4 sprites (Nov 2026)
def sprite_varnode(e):
    """A variable in the study's model: role on top, what it means underneath.
    style: emerald (independent) | gold (mediator/moderator) | night (dependent)."""
    w, h = e.get("w", 620), e.get("h", 150)
    style = e.get("style", "emerald")
    if style == "gold":
        img, m = rrect(w, h, 24, gradient=GOLD, angle=120)
        fg, sub = rgb(C["deep"]), rgb("#5C4714")
    elif style == "night":
        img, m = rrect(w, h, 24, gradient=[C["night"], C["forest"]], angle=120, outline=GOLD, ow=2.2)
        fg, sub = rgb(C["ivory"]), rgb(C["mint"])
    elif style == "paper":
        img, m = rrect(w, h, 24, fill="#FFFFFF", outline=C["gold"], ow=2.4)
        fg, sub = rgb(C["forest"]), rgb(C["muted"])
    else:
        img, m = rrect(w, h, 24, gradient=[C["emerald"], C["deep"]], angle=120, outline=GOLD, ow=2.2)
        fg, sub = rgb(C["ivory"]), rgb(C["mint"])
    d = ImageDraw.Draw(img)
    note = e.get("note")
    cy = m + h / 2 * SS
    if note:
        d.text((m + w / 2 * SS, cy - 26 * SS), e["text"], font=font("cairo", e.get("size", 46), 900),
               fill=fg, anchor="mm", **_kw(e["text"]))
        d.text((m + w / 2 * SS, cy + 34 * SS), note, font=font("cairo", e.get("nsize", 30), 700),
               fill=sub, anchor="mm", **_kw(note))
    else:
        d.text((m + w / 2 * SS, cy), e["text"], font=font("cairo", e.get("size", 46), 900),
               fill=fg, anchor="mm", **_kw(e["text"]))
    return _finish(img)


def sprite_arrowdn(e):
    """A gold arrow running down the model, from one variable to the next. Pair it with
    `unroll` and it draws itself from the box above."""
    w, h = e.get("w", 58), e.get("h", 110)
    img, m = canvas(w, h, 14)
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    stem = e.get("stem", 11)
    d.rounded_rectangle([m + (w / 2 - stem / 2) * SS, m, m + (w / 2 + stem / 2) * SS, m + (h - 34) * SS],
                        radius=stem / 2 * SS, fill=255)
    d.polygon([(m + w / 2 * SS, m + h * SS), (m, m + (h - 40) * SS), (m + w * SS, m + (h - 40) * SS)], fill=255)
    drop_shadow(img, mask, alpha=0.35, blur=10, dy=6)
    fill_mask(img, mask, None, GOLD, 90)
    return _finish(img)


def sprite_column(e):
    """One column of a chart. With the `sprout` animation it grows out of its own base."""
    w, h = e.get("w", 86), e.get("h", 240)
    hot = e.get("hot")
    if hot:
        img, m = rrect(w, h, 12, gradient=GOLD, angle=110)
    else:
        img, m = rrect(w, h, 12, gradient=[C["jade"], C["emerald"], C["forest"]], angle=110,
                       outline=C["gold"], ow=2)
    cap = Image.new("L", img.size, 0)
    ImageDraw.Draw(cap).rounded_rectangle([m + 10 * SS, m + 10 * SS, m + (w - 10) * SS, m + 24 * SS],
                                          radius=7 * SS, fill=255)
    fill_mask(img, cap, None, GOLD_SOFT if not hot else ["#FFF4D2", "#F7E7B4"], 90)
    return _finish(img)


def sprite_datasheet(e):
    """The table the columns were computed from: a header band and rows of ruled cells."""
    w, h = e.get("w", 820), e.get("h", 180)
    img, m = rrect(w, h, 18, fill=C["ivory"])
    d = ImageDraw.Draw(img)
    cols, rows = e.get("cols", 4), e.get("rows", 3)
    d.rounded_rectangle([m, m, m + w * SS, m + 46 * SS], radius=18 * SS, fill=rgb(C["sand"]))
    d.rectangle([m, m + 30 * SS, m + w * SS, m + 46 * SS], fill=rgb(C["sand"]))
    cw = w / cols
    for k in range(1, cols):
        d.rectangle([m + (k * cw - 1) * SS, m, m + (k * cw + 1) * SS, m + h * SS], fill=rgb("#E3DAC6"))
    for k in range(cols):
        d.rounded_rectangle([m + (w - (k + 1) * cw + 20) * SS, m + 14 * SS,
                             m + (w - k * cw - 20) * SS, m + 32 * SS], radius=9 * SS, fill=rgb(C["gold_dk"]))
    for r in range(rows):
        yy = m + (66 + r * 36) * SS
        for k in range(cols):
            wd = (cw - 48) * (0.9 if (r + k) % 3 else 0.52)
            d.rounded_rectangle([m + (w - k * cw - 24) * SS - wd * SS, yy,
                                 m + (w - k * cw - 24) * SS, yy + 16 * SS], radius=8 * SS, fill=rgb("#CFC6B2"))
    return _finish(img)


def sprite_steprow(e):
    """A numbered stage of the work: gold index disc, label, and a thin progress rule.
    Pair it with `wipe` so the row writes itself right-to-left."""
    w, h = e.get("w", 820), e.get("h", 130)
    if e.get("light"):
        img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2)
        label, note = rgb(C["forest"]), rgb(C["muted"])
    else:
        img, m = rrect(w, h, 26, fill=(255, 255, 255, 34), outline=C["gold"], ow=2, shadow=False)
        label, note = rgb(C["ivory"]), rgb(C["mint"])
    d = ImageDraw.Draw(img)
    cx, cy = m + (w - 68) * SS, m + h / 2 * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([cx - 40 * SS, cy - 40 * SS, cx + 40 * SS, cy + 40 * SS], fill=255)
    fill_mask(img, disc, None, GOLD, 45)
    d.text((cx, cy + 2 * SS), str(e["n"]), font=font("cairo", 44, 900), fill=rgb(C["deep"]), anchor="mm")
    d.text((cx - 74 * SS, cy - 20 * SS), e["text"], font=font("cairo", e.get("size", 42), 900),
           fill=label, anchor="rm", **_kw(e["text"]))
    if e.get("note"):
        d.text((cx - 74 * SS, cy + 30 * SS), e["note"], font=font("cairo", 28, 700), fill=note,
               anchor="rm", **_kw(e["note"]))
    return _finish(img)


def sprite_modelmini(e):
    """The finished model on one card: three variables, two arrows and the moderator
    hanging off the path it changes -- the payoff frame of the model reel."""
    w, h = e.get("w", 860), e.get("h", 520)
    img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2.6)
    d = ImageDraw.Draw(img)
    for gx in range(1, int(w // 34)):
        for gy in range(1, int(h // 34)):
            d.ellipse([m + (gx * 34 - 2) * SS, m + (gy * 34 - 2) * SS,
                       m + (gx * 34 + 2) * SS, m + (gy * 34 + 2) * SS], fill=rgb("#E7DFCC"))
    bw, bh, by = 212, 112, 118
    xs = [(w - 28 - bw, w - 28), ((w - bw) / 2, (w + bw) / 2), (28, 28 + bw)]
    styles = [([C["emerald"], C["deep"]], C["ivory"]), (GOLD, C["deep"]), ([C["night"], C["forest"]], C["ivory"])]
    for (x0, x1), (grad, fg), label in zip(xs, styles, e["nodes"]):
        box = Image.new("L", img.size, 0)
        ImageDraw.Draw(box).rounded_rectangle([m + x0 * SS, m + by * SS, m + x1 * SS, m + (by + bh) * SS],
                                              radius=16 * SS, fill=255)
        fill_mask(img, box, None, grad, 120)
        d.text((m + (x0 + x1) / 2 * SS, m + (by + bh / 2) * SS), label, font=font("cairo", 34, 900),
               fill=rgb(fg), anchor="mm", **_kw(label))
    for xa, xb in ((xs[0][0] - 6, xs[1][1] + 6), (xs[1][0] - 6, xs[2][1] + 6)):
        ar = Image.new("L", img.size, 0)
        da = ImageDraw.Draw(ar)
        yy = m + (by + bh / 2) * SS
        da.rectangle([m + (xb + 20) * SS, yy - 4 * SS, m + xa * SS, yy + 4 * SS], fill=255)
        da.polygon([(m + xb * SS, yy), (m + (xb + 22) * SS, yy - 15 * SS),
                    (m + (xb + 22) * SS, yy + 15 * SS)], fill=255)
        fill_mask(img, ar, None, GOLD, 0)
    mx0, mx1, my = (w - 250) / 2 + 70, (w + 250) / 2 + 70, by + bh + 128
    d.rounded_rectangle([m + mx0 * SS, m + my * SS, m + mx1 * SS, m + (my + 96) * SS], radius=16 * SS,
                        fill=rgb(C["cream"]), outline=rgb(C["gold"]), width=2 * SS)
    d.text((m + (mx0 + mx1) / 2 * SS, m + (my + 48) * SS), e["mod"], font=font("cairo", 30, 900),
           fill=rgb(C["forest"]), anchor="mm", **_kw(e["mod"]))
    dx = m + (mx0 + mx1) / 2 * SS
    yy = m + (by + bh / 2) * SS
    for k in range(7):
        y0 = m + (my - 8) * SS - k * 22 * SS
        if y0 < yy + 20 * SS:
            break
        d.rectangle([dx - 3 * SS, y0 - 12 * SS, dx + 3 * SS, y0], fill=rgb(C["gold"]))
    return _finish(img)


# ------------------------------------------------------------------ week-5 sprites
def _arch_pts(x0, y0, x1, y1, steps=44):
    """Pointed (mihrab) arch outline, in sprite-local 2x coordinates."""
    cx = (x0 + x1) / 2
    spring = y0 + (x1 - x0) * 0.55
    pts = [(x0, y1), (x0, spring)]
    for i in range(1, steps + 1):
        t = i / steps
        pts.append((x0 + (cx - x0) * t, spring - (spring - y0) * math.sin(t * math.pi / 2) ** 0.85))
    for i in range(1, steps + 1):
        t = i / steps
        pts.append((cx + (x1 - cx) * t, y0 + (spring - y0) * (1 - math.cos(t * math.pi / 2)) ** 0.85))
    pts += [(x1, spring), (x1, y1)]
    return pts


def sprite_msgcard(e):
    """The message as it actually arrives: sender bar, two lines, and a button that wants
    money. Pair it with `settle` so it drops into the inbox."""
    w, h = e.get("w", 860), e.get("h", 340)
    img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2.4)
    d = ImageDraw.Draw(img)
    bar = Image.new("L", img.size, 0)
    db = ImageDraw.Draw(bar)
    db.rounded_rectangle([m, m, m + w * SS, m + 92 * SS], radius=26 * SS, fill=255)
    db.rectangle([m, m + 62 * SS, m + w * SS, m + 92 * SS], fill=255)
    fill_mask(img, bar, None, [C["forest"], C["emerald"]], 0)
    sender = e.get("from", "")
    d.text((m + (w - 30) * SS, m + 47 * SS), sender, font=font("cairo", 30, 800),
           fill=rgb(C["gold_lt"]), anchor="rm", **_kw(sender))
    d.ellipse([m + 26 * SS, m + 20 * SS, m + 78 * SS, m + 72 * SS], fill=rgb(C["gold"]))
    d.text((m + 52 * SS, m + 47 * SS), "@", font=font("latin", 26), fill=rgb(C["deep"]), anchor="mm")
    yy = m + 150 * SS
    for line in e["lines"]:
        d.text((m + (w - 36) * SS, yy), line, font=font("cairo", e.get("size", 40), 800),
               fill=rgb(C["ink"]), anchor="rm", **_kw(line))
        yy += 62 * SS
    btn = e.get("button")
    if btn:
        bw, bh = 250, 70
        bx0, by0 = m + 40 * SS, m + (h - 36 - bh) * SS
        d.rounded_rectangle([bx0, by0, bx0 + bw * SS, by0 + bh * SS], radius=bh / 2 * SS, fill=rgb(C["red"]))
        d.text((bx0 + bw / 2 * SS, by0 + bh / 2 * SS), btn, font=font("cairo", 30, 900),
               fill="#FFFFFF", anchor="mm", **_kw(btn))
    return _finish(img)


def sprite_flagrow(e):
    """One line of evidence on its own row: a marker disc then the text. tone red warns,
    tone gold confirms. Pair it with `peel` so the rows write themselves."""
    w, h = e.get("w", 820), e.get("h", 112)
    tone = e.get("tone", "red")
    col = C["red"] if tone == "red" else C["gold"]
    glyph = e.get("glyph", "!" if tone == "red" else "\u2713")
    if e.get("light"):
        img, m = rrect(w, h, 22, fill="#FFFFFF", outline=col, ow=2.2)
        fg = rgb(C["ink"])
    else:
        img, m = rrect(w, h, 22, fill=(255, 255, 255, 30), outline=col, ow=2.2, shadow=False)
        fg = rgb(C["ivory"])
    d = ImageDraw.Draw(img)
    cx, cy = m + (w - 62) * SS, m + h / 2 * SS
    if tone == "red":
        d.ellipse([cx - 32 * SS, cy - 32 * SS, cx + 32 * SS, cy + 32 * SS], fill=rgb(col))
        d.text((cx, cy + 1 * SS), glyph, font=font("latin", 32), fill="#FFFFFF", anchor="mm")
    else:
        disc = Image.new("L", img.size, 0)
        ImageDraw.Draw(disc).ellipse([cx - 32 * SS, cy - 32 * SS, cx + 32 * SS, cy + 32 * SS], fill=255)
        fill_mask(img, disc, None, GOLD, 45)
        d.text((cx, cy + 1 * SS), glyph, font=font("latin", 30), fill=rgb(C["deep"]), anchor="mm")
    d.text((cx - 62 * SS, cy), e["text"], font=font("cairo", e.get("size", 38), 800), fill=fg,
           anchor="rm", **_kw(e["text"]))
    return _finish(img)


def sprite_gatecard(e):
    """The indexed journal drawn as a gold mihrab gate with the four quartiles set inside
    it -- the payoff frame of the publishing reel."""
    w, h = e.get("w", 560), e.get("h", 660)
    img, m = canvas(w, h, 34)
    outer = Image.new("L", img.size, 0)
    ImageDraw.Draw(outer).polygon([(m + x * SS, m + y * SS) for x, y in
                                   _arch_pts(-13, -13, w + 13, h)], fill=255)
    drop_shadow(img, outer, alpha=0.5, blur=22, dy=14)
    fill_mask(img, outer, None, GOLD, 20)
    inner = Image.new("L", img.size, 0)
    ImageDraw.Draw(inner).polygon([(m + x * SS, m + y * SS) for x, y in _arch_pts(0, 0, w, h)], fill=255)
    fill_mask(img, inner, None, [C["forest"], C["deep"]], 112)
    rim = Image.new("L", img.size, 0)
    ImageDraw.Draw(rim).line([(m + x * SS, m + y * SS) for x, y in
                              _arch_pts(15, 16, w - 15, h - 14)] + [(m + 15 * SS, m + h * SS)],
                             fill=255, width=int(2 * SS))
    fill_mask(img, rim, C["gold_lt"])
    d = ImageDraw.Draw(img)
    cx = m + w / 2 * SS
    star = Image.new("L", img.size, 0)
    pts = []
    for k in range(16):
        rr = 34 if k % 2 == 0 else 34 * 0.76
        a = math.radians(k * 22.5)
        pts.append((cx + rr * SS * math.cos(a), m + 108 * SS + rr * SS * math.sin(a)))
    ImageDraw.Draw(star).polygon(pts, fill=255)
    fill_mask(img, star, None, GOLD_SOFT, 45)
    lab = e.get("label", "Scopus \u00b7 Arcif")
    d.text((cx, m + 196 * SS), lab, font=font("latin", 34), fill=rgb(C["gold_lt"]), anchor="mm")
    for i, q in enumerate(e.get("quartiles", ["Q1", "Q2", "Q3", "Q4"])):
        qx = cx + (104 if i % 2 == 0 else -104) * SS
        qy = m + (320 + (i // 2) * 136) * SS
        badge = Image.new("L", img.size, 0)
        ImageDraw.Draw(badge).rounded_rectangle([qx - 66 * SS, qy - 50 * SS, qx + 66 * SS, qy + 50 * SS],
                                                radius=16 * SS, fill=255)
        fill_mask(img, badge, None, GOLD_SOFT, 40)
        d.text((qx, qy + 2 * SS), q, font=font("latin", 42), fill=rgb(C["deep"]), anchor="mm")
    note = e.get("note")
    if note:
        d.text((cx, m + (h - 64) * SS), note, font=font("cairo", 26, 800), fill=rgb(C["mint"]),
               anchor="mm", **_kw(note))
    return _finish(img)


def sprite_indexcard(e):
    """A table of contents with dot leaders running to the page numbers. Pair it with
    `unroll` and the index writes itself down the page."""
    w, h = e.get("w", 840), e.get("h", 560)
    img, m = rrect(w, h, 24, fill=C["ivory"], outline=C["gold"], ow=2.4)
    d = ImageDraw.Draw(img)
    title = e.get("title", "\u0627\u0644\u0645\u062d\u062a\u0648\u064a\u0627\u062a")
    d.text((m + (w - 44) * SS, m + 54 * SS), title, font=font("cairo", 40, 900),
           fill=rgb(C["forest"]), anchor="rm", **_kw(title))
    d.rectangle([m + 44 * SS, m + 96 * SS, m + (w - 44) * SS, m + 99 * SS], fill=rgb(C["sand"]))
    fe = font("cairo", e.get("size", 32), 800)
    fn = font("latin", 28)
    rows = e["rows"]
    step = (h - 150) / max(len(rows), 1)
    for i, row in enumerate(rows):
        ry = m + (140 + step * (i + 0.4)) * SS
        d.text((m + (w - 46) * SS, ry), row["t"], font=fe, fill=rgb(C["ink"]), anchor="rm", **_kw(row["t"]))
        tw = fe.getbbox(row["t"], **_kw(row["t"]))[2]
        d.text((m + 48 * SS, ry), row["p"], font=fn, fill=rgb(C["gold_dk"]), anchor="lm")
        nw = fn.getbbox(row["p"])[2]
        x = m + 62 * SS + nw
        while x < m + (w - 56) * SS - tw:
            d.ellipse([x - 3 * SS, ry - 3 * SS, x + 3 * SS, ry + 3 * SS], fill=rgb(C["sand"]))
            x += 20 * SS
    return _finish(img)


# ------------------------------------------------------------------ week-6 sprites
# Week 6 is the examined thesis, so the cards are instruments of inspection: a line of
# text with the matched stretch lit up, a fingerprint under a scan bar, a properly
# attributed quotation, the committee's question, and the slide behind the lectern.

def sprite_matchline(e):
    """One line of the draft with the stretch that triggered the similarity report lit in
    red behind it, and a small tag naming why. `frac` is how much of the line matched."""
    w, h = e.get("w", 840), e.get("h", 124)
    img, m = rrect(w, h, 20, fill="#FFFFFF", outline=C["sand"], ow=2)
    d = ImageDraw.Draw(img)
    f = font("cairo", e.get("size", 32), 800)
    text = e["text"]
    l, t, r, b = f.getbbox(text, **_kw(text))
    tw = r - l
    xr = m + (w - 34) * SS
    ty = m + 48 * SS
    frac = clamp(e.get("frac", 0.55), 0.0, 1.0)
    if frac > 0:
        d.rounded_rectangle([xr - tw * frac, ty - 24 * SS, xr + 6 * SS, ty + 26 * SS],
                            radius=7 * SS, fill=(178, 58, 58, 58))
        d.rectangle([xr - tw * frac, ty + 24 * SS, xr + 6 * SS, ty + 27 * SS], fill=rgb(C["red"]))
    d.text((xr, ty), text, font=f, fill=rgb(C["ink"]), anchor="rm", **_kw(text))
    tag = e.get("tag")
    if tag:
        ft = font("cairo", e.get("tagsize", 22), 900)
        lt_, tt, rt, bt = ft.getbbox(tag, **_kw(tag))
        pw = (rt - lt_) + 36 * SS
        d.rounded_rectangle([m + 26 * SS, m + (h - 44) * SS, m + 26 * SS + pw, m + (h - 10) * SS],
                            radius=17 * SS, fill=rgb(C["red"]))
        d.text((m + 26 * SS + pw / 2, m + (h - 27) * SS), tag, font=ft, fill="#FFFFFF",
               anchor="mm", **_kw(tag))
    return _finish(img)


def sprite_printdisk(e):
    """The researcher's own print: gold ridges on a dark disc, crossed by the scan bar.
    The hero of the originality scene -- pair it with `zoom` and a `shine`."""
    w = h = e.get("w", e.get("h", 600))
    img, m = canvas(w, h)
    cx, cy = m + w / 2 * SS, m + h / 2 * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([m, m, m + w * SS, m + h * SS], fill=255)
    drop_shadow(img, disc, alpha=0.5, blur=18, dy=12)
    fill_mask(img, disc, None, ["#0C2A1B", "#071C13"], 110)
    ring = Image.new("L", img.size, 0)
    ImageDraw.Draw(ring).ellipse([m, m, m + w * SS, m + h * SS], outline=255, width=int(4 * SS))
    fill_mask(img, ring, None, GOLD, 40)

    d = ImageDraw.Draw(img)
    rings = e.get("rings", 12)
    rx, ry = w * 0.33 * SS, w * 0.40 * SS
    for i in range(rings):
        q = (i + 1) / rings
        ex, ey = rx * q, ry * q
        off = math.sin(i * 1.7 + 3) * 7 * SS
        box = [cx - ex, cy - ey + off, cx + ex, cy + ey + off]
        a0 = -250 + (i * 43 + 51) % 55
        a1 = a0 + 300 - (i * 29 + 33) % 85
        col = rgb(C["gold_lt"] if i % 3 == 1 else C["gold"])[:3] + (255 if i % 3 else 215,)
        d.arc(box, a0, a1, fill=col, width=int(4 * SS))
        if i > 3 and i % 2 == 0:
            d.arc(box, a1 + 18, a1 + 62, fill=rgb(C["gold"])[:3] + (190,), width=int(3 * SS))
    d.ellipse([cx - 12 * SS, cy - 19 * SS, cx + 12 * SS, cy + 19 * SS],
              outline=rgb(C["gold_lt"]), width=int(4 * SS))

    sy = cy + e.get("scan", 0.06) * h * SS
    bar = Image.new("L", img.size, 0)
    db = ImageDraw.Draw(bar)
    db.rectangle([m + 10 * SS, sy - 2.5 * SS, m + (w - 10) * SS, sy + 2.5 * SS], fill=255)
    for side, xx in ((-1, m + 10 * SS), (1, m + (w - 10) * SS)):
        db.polygon([(xx, sy - 15 * SS), (xx + side * 20 * SS, sy), (xx, sy + 15 * SS)], fill=255)
    fill_mask(img, bar, None, ["#C8A02E", "#F7E7B4", "#C8A02E"], 0)
    lab = e.get("label")
    if lab:
        d.text((cx, m + (h - 46) * SS), lab, font=font("cairo", e.get("size", 26), 900),
               fill=rgb(C["gold_lt"]), anchor="mm", **_kw(lab))
    return _finish(img)


def sprite_quotecard(e):
    """A quotation done properly: the sentence between gold marks, the source on a chip,
    and a tick to say this one costs nothing in the similarity report."""
    w, h = e.get("w", 860), e.get("h", 420)
    img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2.4)
    d = ImageDraw.Draw(img)
    fq = font("latin", 86)
    d.text((m + (w - 40) * SS, m + 34 * SS), "\u201D", font=fq, fill=rgb(C["gold"]), anchor="ra")
    d.text((m + 40 * SS, m + (h - 150) * SS), "\u201C", font=fq, fill=rgb(C["gold"]), anchor="la")
    yy = m + 150 * SS
    for line in e["lines"]:
        d.text((m + (w - 92) * SS, yy), line, font=font("cairo", e.get("size", 36), 800),
               fill=rgb(C["ink"]), anchor="rm", **_kw(line))
        yy += 58 * SS
    src_ = e.get("source")
    if src_:
        fs = font("cairo", 26, 900)
        l, t, r, b = fs.getbbox(src_, **_kw(src_))
        pw = (r - l) + 48 * SS
        x0 = m + (w - 40) * SS - pw
        y0 = m + (h - 86) * SS
        d.rounded_rectangle([x0, y0, x0 + pw, y0 + 54 * SS], radius=27 * SS, fill=rgb(C["forest"]))
        d.text((x0 + pw / 2, y0 + 27 * SS), src_, font=fs, fill=rgb(C["gold_lt"]), anchor="mm",
               **_kw(src_))
    tick = Image.new("L", img.size, 0)
    tcx, tcy = m + 86 * SS, m + (h - 60) * SS
    ImageDraw.Draw(tick).ellipse([tcx - 34 * SS, tcy - 34 * SS, tcx + 34 * SS, tcy + 34 * SS], fill=255)
    fill_mask(img, tick, None, GOLD, 45)
    d.text((tcx, tcy + 1 * SS), "\u2713", font=font("latin", 32), fill=rgb(C["deep"]), anchor="mm")
    return _finish(img)


def sprite_qbubble(e):
    """The committee's question as it lands: a tag, the question, and a tail pointing down
    at whoever has to answer it."""
    w, h = e.get("w", 820), e.get("h", 190)
    tail = 30
    img, m = canvas(w, h + tail)
    mask = Image.new("L", img.size, 0)
    dm = ImageDraw.Draw(mask)
    dm.rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=26 * SS, fill=255)
    tx = m + (w - 130) * SS
    dm.polygon([(tx, m + (h - 4) * SS), (tx + 56 * SS, m + (h - 4) * SS),
                (tx + 10 * SS, m + (h + tail) * SS)], fill=255)
    drop_shadow(img, mask, alpha=0.45, blur=16, dy=10)
    fill_mask(img, mask, C["ivory"] if not e.get("dark") else "#0C2A1B")
    d = ImageDraw.Draw(img)
    fg = C["ink"] if not e.get("dark") else C["ivory"]
    tag = e.get("tag")
    yy = m + 46 * SS
    if tag:
        d.text((m + (w - 38) * SS, yy), tag, font=font("cairo", 24, 900), fill=rgb(C["red"]),
               anchor="rm", **_kw(tag))
        yy += 52 * SS
    for line in e["lines"]:
        d.text((m + (w - 38) * SS, yy), line, font=font("cairo", e.get("size", 38), 900),
               fill=rgb(fg), anchor="rm", **_kw(line))
        yy += 52 * SS
    return _finish(img)


def sprite_deckframe(e):
    """The slide as it is projected behind the lectern: gold frame, a heading, the points,
    a small bar figure and the slide number."""
    w, h = e.get("w", 820), e.get("h", 500)
    img, m = rrect(w, h, 18, fill=None, gradient=["#0B2E1E", "#071C13"], angle=110,
                   outline=GOLD, ow=5)
    d = ImageDraw.Draw(img)
    title = e.get("title", "")
    d.text((m + (w - 40) * SS, m + 54 * SS), title, font=font("cairo", 34, 900),
           fill=rgb(C["gold_lt"]), anchor="rm", **_kw(title))
    d.rectangle([m + 40 * SS, m + 88 * SS, m + (w - 40) * SS, m + 91 * SS], fill=rgb(C["gold_dk"]))
    yy = m + 146 * SS
    for line in e["lines"]:
        d.polygon([(m + (w - 48) * SS, yy - 10 * SS), (m + (w - 38) * SS, yy),
                   (m + (w - 48) * SS, yy + 10 * SS), (m + (w - 58) * SS, yy)],
                  fill=rgb(C["gold"]))
        d.text((m + (w - 76) * SS, yy), line, font=font("cairo", e.get("size", 30), 700),
               fill=rgb(C["mint"]), anchor="rm", **_kw(line))
        yy += 60 * SS
    for i, hh in enumerate(e.get("bars", (34, 58, 44, 72, 56))):
        bx = m + (56 + i * 46) * SS
        bars = Image.new("L", img.size, 0)
        ImageDraw.Draw(bars).rounded_rectangle(
            [bx, m + (h - 56 - hh) * SS, bx + 28 * SS, m + (h - 56) * SS], radius=5 * SS, fill=255)
        fill_mask(img, bars, None, GOLD_SOFT, 90)
    no = e.get("no")
    if no:
        d.text((m + (w - 40) * SS, m + (h - 40) * SS), no, font=font("latin", 22),
               fill=rgb(C["gold_dk"]), anchor="rm")
    return _finish(img)



# ---------------------------------------------------------------- batch-07 sprites (week 7)
# Week 7's reels are about decisions settled by a criterion: which statistical test the
# data allow, and which paper a finished thesis already contains. Both need objects that
# *select* rather than merely state -- a junction, a locked criterion row, a verdict
# plate, a shelf with one spine pulled out, a cut map and a journal slot.

def rfit(text, maxw, size, wght=800, lo=14):
    """The largest Cairo size that keeps `text` inside `maxw` design units."""
    fs = size
    while fs > lo:
        f = font("cairo", fs, wght)
        l, t, r, b = f.getbbox(text, **_kw(text))
        if (r - l) <= maxw * SS:
            return f
        fs -= 1
    return font("cairo", lo, wght)


def sprite_critrow(e):
    """One criterion locked on one value: the name on the right, the chosen value in a
    gold chip beside it, and the track it was chosen from running left with its knob."""
    w, h = e.get("w", 820), e.get("h", 96)
    img, m = rrect(w, h, 18, fill="#FFFFFF", outline=C["sand"], ow=2)
    d = ImageDraw.Draw(img)
    cy = m + h / 2 * SS
    name = e["name"]
    d.text((m + (w - 26) * SS, cy), name, font=rfit(name, 215, 26, 900), fill=rgb(C["forest"]),
           anchor="rm", **_kw(name))
    val = e["value"]
    fv = rfit(val, 155, 23, 900)
    l, t, r, b = fv.getbbox(val, **_kw(val))
    pw = (r - l) + 40 * SS
    chip_r = m + (w - 252) * SS            # the chip's right edge, clear of the name
    cx = chip_r - pw / 2
    chip_m = Image.new("L", img.size, 0)
    ImageDraw.Draw(chip_m).rounded_rectangle([cx - pw / 2, cy - 25 * SS, cx + pw / 2, cy + 25 * SS],
                                             radius=25 * SS, fill=255)
    fill_mask(img, chip_m, None, GOLD, 40)
    d.text((cx, cy), val, font=fv, fill=rgb(C["deep"]), anchor="mm", **_kw(val))
    # the track, and the ticks not taken
    x0, x1 = m + 34 * SS, cx - pw / 2 - 26 * SS
    d.rounded_rectangle([x0, cy - 5 * SS, x1, cy + 5 * SS], radius=5 * SS, fill=rgb(C["sand"]))
    n = max(e.get("ticks", 2), 1)
    for i in range(n):
        tx = x1 - (i + 1) * (x1 - x0) / n
        d.ellipse([tx - 7 * SS, cy - 7 * SS, tx + 7 * SS, cy + 7 * SS], fill=rgb(C["cream"]),
                  outline=rgb(C["sand"]), width=int(2 * SS))
    knob = Image.new("L", img.size, 0)
    ImageDraw.Draw(knob).ellipse([x1 - 17 * SS, cy - 17 * SS, x1 + 17 * SS, cy + 17 * SS], fill=255)
    fill_mask(img, knob, None, GOLD, 60)
    d.ellipse([x1 - 7 * SS, cy - 7 * SS, x1 + 7 * SS, cy + 7 * SS], fill=rgb(C["deep"]))
    return _finish(img)


def sprite_forkboard(e):
    """The junction: one inlet on the right, three branches to the left, and only the one
    the data allow is lit. Pair it with `hinge` so it opens like a switch."""
    w, h = e.get("w", 880), e.get("h", 420)
    img, m = rrect(w, h, 22, fill="#0A2619", outline=C["gold_dk"], ow=2)
    d = ImageDraw.Draw(img)
    inlet = e.get("inlet", "")
    ix, iy = m + (w - 96) * SS, m + h / 2 * SS
    fi = rfit(inlet, 150, 25, 900)
    l, t, r, b = fi.getbbox(inlet, **_kw(inlet))
    pw = (r - l) + 40 * SS
    im_ = Image.new("L", img.size, 0)
    ImageDraw.Draw(im_).rounded_rectangle([ix - pw / 2, iy - 30 * SS, ix + pw / 2, iy + 30 * SS],
                                          radius=30 * SS, fill=255)
    fill_mask(img, im_, None, GOLD, 40)
    d.text((ix, iy), inlet, font=fi, fill=rgb(C["deep"]), anchor="mm", **_kw(inlet))

    br = e["branches"]
    n = len(br)
    cellw, cellh = 470, 92
    cx1 = m + (w - 230) * SS                 # right edge of every branch cell
    gap = (h - 60 - n * cellh) / max(n - 1, 1)
    for i, bnode in enumerate(br):
        top = m + (30 + i * (cellh + gap)) * SS
        mid = top + cellh / 2 * SS
        lit = bool(bnode.get("lit"))
        # the branch line from the inlet
        d.line([(ix - pw / 2, iy), (cx1 + 44 * SS, iy), (cx1 + 44 * SS, mid), (cx1, mid)],
               fill=rgb(C["gold"] if lit else C["gold_dk"]), width=int((5 if lit else 3) * SS),
               joint="curve")
        cell = Image.new("L", img.size, 0)
        ImageDraw.Draw(cell).rounded_rectangle(
            [cx1 - cellw * SS, top, cx1, top + cellh * SS], radius=14 * SS, fill=255)
        if lit:
            fill_mask(img, cell, None, GOLD_SOFT, 100)
        else:
            fill_mask(img, cell, "#0E3A26")
            d.rounded_rectangle([cx1 - cellw * SS, top, cx1, top + cellh * SS], radius=14 * SS,
                                outline=rgb(C["gold_dk"]), width=int(1.6 * SS))
        txt = bnode["t"]
        d.text((cx1 - 26 * SS, mid), txt, font=rfit(txt, cellw - 150, 27, 900),
               fill=rgb(C["deep"] if lit else C["mint"]), anchor="rm", **_kw(txt))
        tag = bnode.get("tag", "")
        if tag:
            d.text((cx1 - cellw * SS + 26 * SS, mid), tag, font=font("latin", 22),
                   fill=rgb(C["deep"] if lit else C["gold_dk"]), anchor="lm")
    return _finish(img)


def sprite_testplate(e):
    """The verdict plate: one test, named once in each language, rimmed in gold."""
    w, h = e.get("w", 820), e.get("h", 200)
    img, m = canvas(w, h)
    rim = Image.new("L", img.size, 0)
    ImageDraw.Draw(rim).rounded_rectangle([m, m, m + w * SS, m + h * SS], radius=24 * SS, fill=255)
    drop_shadow(img, rim, alpha=0.5, blur=18, dy=12)
    fill_mask(img, rim, None, GOLD, 30)
    inner = Image.new("L", img.size, 0)
    ImageDraw.Draw(inner).rounded_rectangle(
        [m + 9 * SS, m + 9 * SS, m + (w - 9) * SS, m + (h - 9) * SS], radius=18 * SS, fill=255)
    fill_mask(img, inner, None, [C["forest"], C["emerald"], C["deep"]], 112)
    d = ImageDraw.Draw(img)
    d.text((m + w / 2 * SS, m + 74 * SS), e["latin"], font=font("latin", e.get("size", 38)),
           fill=rgb(C["gold_lt"]), anchor="mm")
    ar = e["ar"]
    d.text((m + w / 2 * SS, m + 142 * SS), ar, font=rfit(ar, w - 90, 28, 800), fill=rgb(C["mint"]),
           anchor="mm", **_kw(ar))
    return _finish(img)


def sprite_shelfrow(e):
    """A library shelf of bound theses with one spine pulled proud of the row and lit --
    the one that was finished, filed, and never read again."""
    w, h = e.get("w", 900), e.get("h", 300)
    img, m = canvas(w, h)
    d = ImageDraw.Draw(img)
    board = Image.new("L", img.size, 0)
    ImageDraw.Draw(board).rounded_rectangle(
        [m, m + (h - 30) * SS, m + w * SS, m + h * SS], radius=8 * SS, fill=255)
    drop_shadow(img, board, alpha=0.45, blur=16, dy=10)
    fill_mask(img, board, None, GOLD_SOFT, 90)
    n = e.get("n", 9)
    lit = e.get("lit", 3)
    sw = (w - 60) / n
    for i in range(n):
        x0 = m + (30 + i * sw) * SS
        hh = (h - 70) if i != lit else (h - 46)
        top = m + (h - 30) * SS - hh * SS
        tone = ["#124430", "#0C3020", "#17503A", "#0E3A26"][i % 4]
        body = Image.new("L", img.size, 0)
        ImageDraw.Draw(body).rounded_rectangle(
            [x0 + 4 * SS, top, x0 + (sw - 8) * SS, m + (h - 30) * SS], radius=5 * SS, fill=255)
        if i == lit:
            fill_mask(img, body, None, GOLD, 100)
        else:
            fill_mask(img, body, tone)
            d.rounded_rectangle([x0 + 4 * SS, top, x0 + (sw - 8) * SS, m + (h - 30) * SS],
                                radius=5 * SS, outline=rgb(C["gold_dk"]), width=int(1.4 * SS))
        for k in range(3):                       # the embossed bands every binding has
            by = top + (26 + k * 24) * SS
            d.line([(x0 + 12 * SS, by), (x0 + (sw - 16) * SS, by)],
                   fill=rgb(C["deep"] if i == lit else C["gold_dk"]), width=int(2 * SS))
    tag = e.get("tag")
    if tag:
        ft = rfit(tag, 220, 24, 900)
        l, t, r, b = ft.getbbox(tag, **_kw(tag))
        pw = (r - l) + 40 * SS
        tx = m + (30 + lit * sw + sw / 2) * SS
        ty = m + 24 * SS
        d.rounded_rectangle([tx - pw / 2, ty - 22 * SS, tx + pw / 2, ty + 22 * SS],
                            radius=22 * SS, fill=rgb(C["red"]))
        d.text((tx, ty), tag, font=ft, fill="#FFFFFF", anchor="mm", **_kw(tag))
    return _finish(img)


def sprite_cutmap(e):
    """Where the paper is cut from the thesis: the chapters on the right, the article's
    sections on the left, and the gold cut-line between them."""
    w, h = e.get("w", 860), e.get("h", 420)
    img, m = rrect(w, h, 22, fill="#FBF8F1", outline=C["gold"], ow=2.2)
    d = ImageDraw.Draw(img)
    rows = e["rows"]
    n = len(rows)
    rh = (h - 44) / n
    cutx = m + w * 0.46 * SS
    for i, row in enumerate(rows):
        cy = m + (22 + i * rh + rh / 2) * SS
        # the chapter, right
        cell = Image.new("L", img.size, 0)
        ImageDraw.Draw(cell).rounded_rectangle(
            [cutx + 44 * SS, cy - (rh / 2 - 7) * SS, m + (w - 22) * SS, cy + (rh / 2 - 7) * SS],
            radius=10 * SS, fill=255)
        fill_mask(img, cell, None, [C["forest"], C["emerald"]], 100)
        ch = row["ch"]
        d.text((m + (w - 44) * SS, cy), ch, font=rfit(ch, w * 0.40 - 70, 26, 900),
               fill=rgb(C["gold_lt"]), anchor="rm", **_kw(ch))
        # the section, left
        d.text((m + 30 * SS, cy - 13 * SS), row["en"], font=font("latin", 23),
               fill=rgb(C["forest"]), anchor="lm")
        ar = row["ar"]
        d.text((cutx - 26 * SS, cy + 17 * SS), ar, font=rfit(ar, w * 0.46 - 80, 21, 700),
               fill=rgb(C["muted"]), anchor="rm", **_kw(ar))
        # the chevron that carries it across
        d.polygon([(cutx - 6 * SS, cy), (cutx + 20 * SS, cy - 14 * SS),
                   (cutx + 20 * SS, cy + 14 * SS)], fill=rgb(C["gold"]))
    # the cut itself
    yy = m + 26 * SS
    while yy < m + (h - 26) * SS:
        d.line([(cutx + 8 * SS, yy), (cutx + 8 * SS, min(yy + 13 * SS, m + (h - 26) * SS))],
               fill=rgb(C["gold_dk"]), width=int(2 * SS))
        yy += 23 * SS
    return _finish(img)


def sprite_journalslot(e):
    """The journal the paper is aimed at: a cover, its quartile on a gold badge, and the
    Arabic index line under it -- the position, not the claim."""
    w, h = e.get("w", 560), e.get("h", 420)
    img, m = rrect(w, h, 18, fill="#FBF8F1", outline=C["gold"], ow=2.4)
    d = ImageDraw.Draw(img)
    head = Image.new("L", img.size, 0)
    ImageDraw.Draw(head).rounded_rectangle([m, m, m + w * SS, m + 86 * SS], radius=18 * SS, fill=255)
    ImageDraw.Draw(head).rectangle([m, m + 60 * SS, m + w * SS, m + 86 * SS], fill=255)
    fill_mask(img, head, None, [C["forest"], C["emerald"]], 0)
    name = e.get("journal", "")
    d.text((m + w / 2 * SS, m + 44 * SS), name, font=font("latin", 26), fill=rgb(C["gold_lt"]),
           anchor="mm")
    for k, frac in enumerate(e.get("lines", [0.92, 0.78, 0.86, 0.6])):
        ln = (w - 80) * frac * SS
        yy = m + (124 + k * 30) * SS
        d.rounded_rectangle([m + 40 * SS, yy, m + 40 * SS + ln, yy + 11 * SS], radius=5 * SS,
                            fill=rgb(C["sand"]))
    bx, by = m + w / 2 * SS, m + (h - 118) * SS
    badge = Image.new("L", img.size, 0)
    ImageDraw.Draw(badge).ellipse([bx - 56 * SS, by - 56 * SS, bx + 56 * SS, by + 56 * SS], fill=255)
    fill_mask(img, badge, None, GOLD, 45)
    d.text((bx, by + 2 * SS), e.get("q", "Q2"), font=font("latin", 40), fill=rgb(C["deep"]),
           anchor="mm")
    note = e.get("note", "")
    if note:
        d.text((m + w / 2 * SS, m + (h - 38) * SS), note, font=rfit(note, w - 70, 23, 800),
               fill=rgb(C["forest"]), anchor="mm", **_kw(note))
    return _finish(img)



# ------------------------------------------------------------------ batch-08 sprites (week 8)
# The scattered-reading ball, the criterion sieve it is pulled through, the single question
# that comes out, the three ways a finding meets the literature, and the card that asks why.

def sprite_knotball(e):
    """A ball of scribbled thread: twenty scattered notes before any of them is a question."""
    import random
    r = e.get("r", 200)
    w = h = r * 2
    img, m = canvas(w, h)
    d = ImageDraw.Draw(img)
    g = random.Random(e.get("seed", 7))
    cx = cy = m + r * SS
    col = rgb(e.get("color", C["muted"]))[:3] + (int(e.get("alpha", 185)),)
    for _ in range(e.get("loops", 21)):
        a = g.uniform(0, math.pi)
        ra, rb = g.uniform(0.42, 0.97) * r, g.uniform(0.14, 0.52) * r
        ox, oy = g.uniform(-0.11, 0.11) * r, g.uniform(-0.11, 0.11) * r
        pts = []
        for k in range(49):
            th = k / 48 * 2 * math.pi
            px, py = ra * math.cos(th), rb * math.sin(th)
            pts.append((cx + (ox + px * math.cos(a) - py * math.sin(a)) * SS,
                        cy + (oy + px * math.sin(a) + py * math.cos(a)) * SS))
        d.line(pts, fill=col, width=int(2.4 * SS), joint="curve")
    for _ in range(5):
        a = g.uniform(0, 2 * math.pi)
        x0, y0 = cx + r * 0.86 * math.cos(a) * SS, cy + r * 0.86 * math.sin(a) * SS
        x1, y1 = cx + r * 1.0 * math.cos(a) * SS, cy + r * 1.0 * math.sin(a) * SS
        d.line([(x0, y0), (x1, y1)], fill=col, width=int(2.4 * SS))
    return _finish(img)


def sprite_sieve(e):
    """The criterion a research topic is pulled through: a heavy gold ring with three
    diamonds set in its rim, and one cord running through it from top to bottom."""
    r = e.get("r", 170)
    w = h = r * 2 + 40
    img, m = canvas(w, h)
    d = ImageDraw.Draw(img)
    cx = cy = m + (r + 20) * SS
    cord = rgb(e.get("cord", C["gold_dk"]))
    d.line([(cx, m), (cx, cy - r * SS)], fill=cord, width=int(9 * SS))
    d.line([(cx, cy + r * SS), (cx, m + h * SS)], fill=rgb(C["gold"]), width=int(13 * SS))
    ring = Image.new("L", img.size, 0)
    dr = ImageDraw.Draw(ring)
    dr.ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS], fill=255)
    dr.ellipse([cx - (r - 26) * SS, cy - (r - 26) * SS, cx + (r - 26) * SS, cy + (r - 26) * SS], fill=0)
    drop_shadow(img, ring, alpha=0.45, blur=16, dy=10)
    fill_mask(img, ring, None, GOLD, 40)
    for k in range(3):
        a = math.radians(-90 + k * 120)
        dx, dy_ = cx + (r - 13) * math.cos(a) * SS, cy + (r - 13) * math.sin(a) * SS
        q = 14 * SS
        d.polygon([(dx, dy_ - q), (dx + q, dy_), (dx, dy_ + q), (dx - q, dy_)], fill=rgb(C["deep"]))
    return _finish(img)


def sprite_qplate(e):
    """The one question that survives the sieve: a label, the question, a gold spine."""
    w, h = e.get("w", 860), e.get("h", 180)
    img, m = rrect(w, h, 22, gradient=[C["forest"], C["emerald"], C["deep"]], angle=20,
                   outline=GOLD, ow=2.4)
    d = ImageDraw.Draw(img)
    spine = Image.new("L", img.size, 0)
    ImageDraw.Draw(spine).rounded_rectangle(
        [m + (w - 16) * SS, m + 18 * SS, m + (w - 6) * SS, m + (h - 18) * SS], radius=5 * SS, fill=255)
    fill_mask(img, spine, None, GOLD, 90)
    lab = e.get("label", "")
    xr = m + (w - 44) * SS
    d.text((xr, m + 54 * SS), lab, font=rfit(lab, w - 110, 25, 800), fill=rgb(C["gold_lt"]),
           anchor="rm", **_kw(lab))
    q = e["q"]
    d.text((xr, m + 118 * SS), q, font=rfit(q, w - 110, e.get("size", 36), 900),
           fill=rgb(C["ivory"]), anchor="rm", **_kw(q))
    return _finish(img)


def sprite_casecard(e):
    """One way a finding can meet the literature: a tag, what happened, and the job it sets."""
    w, h = e.get("w", 860), e.get("h", 168)
    lit = bool(e.get("lit"))
    if lit:
        img, m = rrect(w, h, 18, gradient=GOLD_SOFT, angle=35, outline=C["gold_dk"], ow=2)
        head, body, tag_bg, tag_fg = C["deep"], C["forest"], C["deep"], C["gold_lt"]
    else:
        img, m = rrect(w, h, 18, fill="#FFFFFF", outline=C["sand"], ow=2)
        head, body, tag_bg, tag_fg = C["forest"], C["muted"], C["forest"], C["gold_lt"]
    d = ImageDraw.Draw(img)
    tag = e.get("tag", "")
    ft = rfit(tag, 190, 24, 900)
    l, t, r, b = ft.getbbox(tag, **_kw(tag))
    pw = (r - l) + 44 * SS
    tx = m + (w - 30) * SS - pw / 2
    tm = Image.new("L", img.size, 0)
    ImageDraw.Draw(tm).rounded_rectangle([tx - pw / 2, m + 26 * SS, tx + pw / 2, m + 80 * SS],
                                         radius=27 * SS, fill=255)
    fill_mask(img, tm, tag_bg)
    d.text((tx, m + 53 * SS), tag, font=ft, fill=rgb(tag_fg), anchor="mm", **_kw(tag))
    xr = tx - pw / 2 - 26 * SS
    ttl = e["title"]
    d.text((xr, m + 56 * SS), ttl, font=rfit(ttl, w - 300, 30, 900), fill=rgb(head),
           anchor="rm", **_kw(ttl))
    job = e.get("job", "")
    d.text((m + (w - 30) * SS, m + (h - 44) * SS), job, font=rfit(job, w - 70, 25, 700),
           fill=rgb(body), anchor="rm", **_kw(job))
    return _finish(img)


def sprite_whycard(e):
    """The card that asks why: a gold disc carrying the question, and under it the four
    places an unexpected result usually comes from."""
    w, h = e.get("w", 860), e.get("h", 520)
    img, m = rrect(w, h, 22, fill="#0A2619", outline=C["gold_dk"], ow=2)
    d = ImageDraw.Draw(img)
    rr = 62
    dx, dy_ = m + (w - 30 - rr) * SS, m + (30 + rr) * SS
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([dx - rr * SS, dy_ - rr * SS, dx + rr * SS, dy_ + rr * SS], fill=255)
    fill_mask(img, disc, None, GOLD, 45)
    why = e.get("why", "لماذا؟")
    d.text((dx, dy_), why, font=rfit(why, rr * 1.6, 34, 900), fill=rgb(C["deep"]),
           anchor="mm", **_kw(why))
    lead = e.get("lead", "")
    if lead:
        d.text((m + (w - 30 - rr * 2 - 26) * SS, dy_), lead,
               font=rfit(lead, w - rr * 2 - 110, 28, 800), fill=rgb(C["gold_lt"]),
               anchor="rm", **_kw(lead))
    rows = e.get("rows", [])
    top = m + (30 + rr * 2 + 26) * SS
    rowh = (h - 30 - rr * 2 - 26 - 30) / max(len(rows), 1)
    for i, t in enumerate(rows):
        yy = top + (i + 0.5) * rowh * SS
        q = 11 * SS
        qx = m + (w - 42) * SS
        d.polygon([(qx, yy - q), (qx + q, yy), (qx, yy + q), (qx - q, yy)], fill=rgb(C["gold"]))
        d.text((qx - 32 * SS, yy), t, font=rfit(t, w - 120, 28, 800), fill=rgb(C["mint"]),
               anchor="rm", **_kw(t))
    return _finish(img)


# ------------------------------------------------------------------ batch-09 sprites (week 9)
# The invitation that arrives by itself, the marks that give it away, one strand of the
# method, and the cord the four strands are braided into.

def sprite_baitmail(e):
    """The predatory invitation as it lands: a red sender bar, a subject that promises a
    date, two lines of flattery and a button in a hurry. Pair it with `dangle`."""
    w, h = e.get("w", 860), e.get("h", 420)
    img, m = rrect(w, h, 24, fill=C["cream"], outline=C["gold_dk"], ow=2)
    d = ImageDraw.Draw(img)
    bar = Image.new("L", img.size, 0)
    db = ImageDraw.Draw(bar)
    db.rounded_rectangle([m, m, m + w * SS, m + 84 * SS], radius=24 * SS, fill=255)
    db.rectangle([m, m + 54 * SS, m + w * SS, m + 84 * SS], fill=255)
    fill_mask(img, bar, None, [C["red"], "#8E2B2B"], 0)
    frm = e.get("from", "")
    d.text((m + (w - 28) * SS, m + 43 * SS), frm, font=rfit(frm, w - 140, 28, 800),
           fill="#FFEFEF", anchor="rm", **_kw(frm))
    d.ellipse([m + 24 * SS, m + 16 * SS, m + 72 * SS, m + 64 * SS], fill="#FFEFEF")
    d.text((m + 48 * SS, m + 40 * SS), "@", font=font("latin", 26), fill=rgb(C["red"]), anchor="mm")
    sub = e.get("subject", "")
    d.text((m + (w - 32) * SS, m + 136 * SS), sub, font=rfit(sub, w - 80, e.get("size", 40), 900),
           fill=rgb(C["ink"]), anchor="rm", **_kw(sub))
    d.line([(m + 32 * SS, m + 176 * SS), (m + (w - 32) * SS, m + 176 * SS)],
           fill=rgb(C["sand"]), width=int(2 * SS))
    yy = m + 214 * SS
    for line in e.get("lines", []):
        d.text((m + (w - 32) * SS, yy), line, font=rfit(line, w - 80, 30, 700),
               fill=rgb(C["muted"]), anchor="rm", **_kw(line))
        yy += 52 * SS
    btn = e.get("button")
    if btn:
        fb = rfit(btn, 300, 30, 900)
        l, t, r, b = fb.getbbox(btn, **_kw(btn))
        bw = (r - l) + 56 * SS
        bx, by = m + w / 2 * SS, m + (h - 54) * SS
        d.rounded_rectangle([bx - bw / 2, by - 30 * SS, bx + bw / 2, by + 30 * SS],
                            radius=30 * SS, fill=rgb(C["red"]))
        d.text((bx, by), btn, font=fb, fill="#FFFFFF", anchor="mm", **_kw(btn))
    return _finish(img)


def sprite_redflag(e):
    """One mark that gives the journal away: a red arrow-head pointing at the line it
    accuses. Pair it with `glide` so the marks arrive one after another."""
    w, h = e.get("w", 840), e.get("h", 110)
    light = bool(e.get("light"))
    if light:
        img, m = rrect(w, h, 20, fill="#FFFFFF", outline=C["red"], ow=2.2)
        fg = C["ink"]
    else:
        img, m = rrect(w, h, 20, fill=(255, 255, 255, 26), outline=C["red"], ow=2.2, shadow=False)
        fg = C["ivory"]
    d = ImageDraw.Draw(img)
    ax, ay = m + (w - 30) * SS, m + h / 2 * SS
    d.polygon([(ax, ay - 24 * SS), (ax, ay + 24 * SS), (ax - 44 * SS, ay)], fill=rgb(C["red"]))
    t = e["text"]
    d.text((ax - 62 * SS, ay), t, font=rfit(t, w - 130, e.get("size", 36), 800), fill=rgb(fg),
           anchor="rm", **_kw(t))
    return _finish(img)


def sprite_strandcol(e):
    """One strand of the method as a gold ribbon: its name, what it is, and the rule that
    ties it to the next strand. Pair it with `converge`."""
    w, h = e.get("w", 210), e.get("h", 420)
    img, m = rrect(w, h, 18, gradient=[C["gold_lt"], C["gold"], C["gold_dk"]], angle=100,
                   outline=C["gold_dk"], ow=1.6)
    d = ImageDraw.Draw(img)
    cap = Image.new("L", img.size, 0)
    ImageDraw.Draw(cap).rounded_rectangle(
        [m + 12 * SS, m + 12 * SS, m + (w - 12) * SS, m + 80 * SS], radius=12 * SS, fill=255)
    fill_mask(img, cap, C["deep"])
    hd = e.get("head", "")          # "t" is the element's start time, so the cap says "head"
    d.text((m + w / 2 * SS, m + 46 * SS), hd, font=rfit(hd, w - 44, 28, 900),
           fill=rgb(C["gold_lt"]), anchor="mm", **_kw(hd))
    yy = m + 118 * SS
    for ln in e.get("lines", []):
        d.text((m + w / 2 * SS, yy), ln, font=rfit(ln, w - 36, 24, 800), fill=rgb(C["deep"]),
               anchor="mm", **_kw(ln))
        yy += 44 * SS
    key = e.get("key", "")
    if key:
        kb = Image.new("L", img.size, 0)
        ImageDraw.Draw(kb).rounded_rectangle(
            [m + 14 * SS, m + (h - 86) * SS, m + (w - 14) * SS, m + (h - 24) * SS],
            radius=11 * SS, fill=255)
        fill_mask(img, kb, C["deep"])
        d.text((m + w / 2 * SS, m + (h - 55) * SS), key, font=rfit(key, w - 44, 23, 800),
               fill=rgb(C["gold_lt"]), anchor="mm", **_kw(key))
    return _finish(img)


def sprite_cordpill(e):
    """The cord the four strands are braided into: one gold bar, two set diamonds, one word."""
    w, h = e.get("w", 700), e.get("h", 120)
    img, m = rrect(w, h, h / 2, gradient=GOLD, angle=20, outline=C["gold_dk"], ow=2)
    d = ImageDraw.Draw(img)
    t = e.get("text", "")
    d.text((m + w / 2 * SS, m + h / 2 * SS), t, font=rfit(t, w - 180, e.get("size", 40), 900),
           fill=rgb(C["deep"]), anchor="mm", **_kw(t))
    for dx in (-(w / 2 - 44), (w / 2 - 44)):
        cx, cy = m + (w / 2 + dx) * SS, m + h / 2 * SS
        q = 14 * SS
        d.polygon([(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)], fill=rgb(C["deep"]))
    return _finish(img)


# ------------------------------------------------------------------ 24 Dec 2026
def sprite_titlesplit(e):
    """The thesis title read the way a committee reads it: the title itself on a ruled
    plate, and beneath it the questions it has to answer, each in its own column with the
    part of the title that answers it. Pair it with `unroll`, `hinge` or `glide`."""
    w, h = e.get("w", 900), e.get("h", 520)
    img, m = rrect(w, h, 26, fill=C["ivory"], outline=C["gold"], ow=2.4)
    d = ImageDraw.Draw(img)
    pad = 34

    cap = e.get("cap")
    ty = m + 96 * SS
    if cap:
        fc = font("cairo", 24, 900)
        lt, tt, rt, bt = fc.getbbox(cap, **_kw(cap))
        pw = (rt - lt) + 40 * SS
        d.rounded_rectangle([m + (w - pad) * SS - pw, m + 26 * SS,
                             m + (w - pad) * SS, m + 74 * SS], radius=24 * SS,
                            fill=rgb(C["emerald"]))
        d.text((m + (w - pad) * SS - pw / 2, m + 51 * SS), cap, font=fc,
               fill=rgb(C["gold_lt"]), anchor="mm", **_kw(cap))
    else:
        ty = m + 60 * SS

    lines = e.get("lines", [])
    step = e.get("step", 56)
    for ln in lines:
        d.text((m + w / 2 * SS, ty), ln, font=rfit(ln, w - 2 * pad - 24, e.get("size", 40), 900),
               fill=rgb(C["deep"]), anchor="mm", **_kw(ln))
        ty += step * SS
    ty += 6 * SS
    d.rectangle([m + (pad + 14) * SS, ty, m + (w - pad - 14) * SS, ty + 3 * SS],
                fill=rgb(C["gold"]))

    cols = e.get("cols", [])
    if cols:
        top = ty + 30 * SS
        bot = m + (h - 26) * SS
        colw = (w - 2 * pad) / max(len(cols), 1)
        for i, col in enumerate(cols):
            cx = m + (w - pad) * SS - (i + 0.5) * colw * SS
            if i:
                sx = m + (w - pad) * SS - i * colw * SS
                d.rectangle([sx - 1 * SS, top + 10 * SS, sx + 1 * SS, bot - 10 * SS],
                            fill=rgb(C["sand"]))
            lab = col.get("q", "")
            d.text((cx, top + 20 * SS), lab, font=rfit(lab, colw - 40, 25, 900),
                   fill=rgb(C["gold_dk"]), anchor="mm", **_kw(lab))
            d.rectangle([cx - (colw - 96) / 2 * SS, top + 44 * SS,
                         cx + (colw - 96) / 2 * SS, top + 46 * SS], fill=rgb(C["gold"]))
            vy = top + 78 * SS
            for vl in col.get("v", []):
                d.text((cx, vy), vl, font=rfit(vl, colw - 30, e.get("vsize", 27), 800),
                       fill=rgb(C["ink"]), anchor="mm", **_kw(vl))
                vy += 38 * SS
    return _finish(img)


# ------------------------------------------------------------------ 25 Dec 2026
def sprite_searchbar(e):
    """How a paper is actually found: a search field on a white plate with the query
    typed into it, and under it the line of results it returned. `hits` is the count
    shown; tone "red" means the search came back empty, "ok" means it found the work."""
    w, h = e.get("w", 880), e.get("h", 300)
    img, m = rrect(w, h, 26, fill=C["ivory"], outline=C["sand"], ow=2.4)
    d = ImageDraw.Draw(img)
    # the field
    fx0, fx1 = m + 40 * SS, m + (w - 40) * SS
    fy0, fy1 = m + 46 * SS, m + 146 * SS
    d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=50 * SS, fill="#FFFFFF",
                        outline=rgb(C["gold"]), width=int(2.4 * SS))
    q = e.get("query", "")
    fq = rfit(q, w - 230, e.get("size", 32), 800)
    d.text((fx1 - 34 * SS, (fy0 + fy1) / 2), q, font=fq, fill=rgb(C["ink"]),
           anchor="rm", **_kw(q))
    # magnifier on the left of the field
    gx, gy, r = fx0 + 54 * SS, (fy0 + fy1) / 2, 21 * SS
    d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=rgb(C["gold_dk"]), width=int(4 * SS))
    d.line([gx + r * 0.72, gy + r * 0.72, gx + r * 1.5, gy + r * 1.5],
           fill=rgb(C["gold_dk"]), width=int(4.5 * SS))
    # the result line
    tone = e.get("tone", "red")
    col = C["red"] if tone == "red" else C["jade"]
    ry = m + 214 * SS
    band = Image.new("L", img.size, 0)
    ImageDraw.Draw(band).rounded_rectangle([m + 40 * SS, ry - 40 * SS, m + (w - 40) * SS, ry + 40 * SS],
                                           radius=18 * SS, fill=38)
    tint = Image.new("RGBA", img.size, rgb(col))
    tint.putalpha(band)
    img.alpha_composite(tint)
    d = ImageDraw.Draw(img)
    res = e.get("result", "")
    fr = rfit(res, w - 140, e.get("ressize", 32), 900)
    d.text((m + (w - 66) * SS, ry), res, font=fr, fill=rgb(col), anchor="rm", **_kw(res))
    d.rectangle([m + 46 * SS, ry - 30 * SS, m + 52 * SS, ry + 30 * SS], fill=rgb(col))
    return _finish(img)


def sprite_kwchips(e):
    """The keyword line itself, chip by chip: each `chips` entry is {"t": word,
    "ok": true/false}. An accepted term sits on gold, a vague one on a pale plate
    struck through in red -- the whole lesson of the scene in one card."""
    w = e.get("w", 900)
    chips = e["chips"]
    cap = e.get("cap")
    fs = e.get("size", 32)
    f = font("cairo", fs, 900)
    rowh = e.get("rowh", 86)
    pad = 34
    # lay the chips out right-to-left, wrapping
    rows, cur, curw = [], [], 0.0
    avail = w - 2 * pad
    for c in chips:
        b = f.getbbox(c["t"], **_kw(c["t"]))
        cw = (b[2] - b[0]) / SS + 56
        if cur and curw + cw + 18 > avail:
            rows.append((cur, curw))
            cur, curw = [], 0.0
        cur.append((c, cw))
        curw += cw + 18
    if cur:
        rows.append((cur, curw))
    head = 74 if cap else 26
    h = e.get("h", head + len(rows) * rowh + 26)
    img, m = rrect(w, h, 24, fill=C["ivory"], outline=C["gold"], ow=2.4)
    d = ImageDraw.Draw(img)
    if cap:
        d.text((m + (w - 40) * SS, m + 44 * SS), cap, font=font("cairo", e.get("capsize", 30), 900),
               fill=rgb(C["forest"]), anchor="rm", **_kw(cap))
        d.rectangle([m + 40 * SS, m + 68 * SS, m + (w - 40) * SS, m + 71 * SS], fill=rgb(C["sand"]))
    for ri, (row, _) in enumerate(rows):
        x = m + (w - pad) * SS
        cy = m + (head + rowh * ri + rowh / 2) * SS
        ch = rowh - 26
        for c, cw in row:
            ok = c.get("ok", True)
            x0 = x - cw * SS
            if ok:
                d.rounded_rectangle([x0, cy - ch / 2 * SS, x, cy + ch / 2 * SS],
                                    radius=ch / 2 * SS, fill=rgb(C["gold"]))
                fg = C["deep"]
            else:
                d.rounded_rectangle([x0, cy - ch / 2 * SS, x, cy + ch / 2 * SS],
                                    radius=ch / 2 * SS, fill=rgb(C["cream"]),
                                    outline=rgb(C["red"]), width=int(2.2 * SS))
                fg = "#8E2B2B"
            d.text(((x0 + x) / 2, cy), c["t"], font=f, fill=rgb(fg), anchor="mm", **_kw(c["t"]))
            if not ok:
                d.line([x0 + 16 * SS, cy, x - 16 * SS, cy], fill=rgb(C["red"]), width=int(3 * SS))
            x = x0 - 18 * SS
    return _finish(img)



def sprite_echopair(e):
    """Two chapters side by side on one plate, each row a tab naming the chapter and the
    sentence it carries. A row with `strike` is struck through in red -- that is how the
    same sentence appearing twice is shown: the results chapter stated it, the discussion
    chapter only repeated it. `link` draws the copy-arrow between the two rows."""
    w = e.get("w", 880)
    rows = e["rows"]
    rowh = e.get("rowh", 128)
    gap = e.get("gap", 30)
    pad = 26
    h = e.get("h", pad * 2 + len(rows) * rowh + (len(rows) - 1) * gap)
    img, m = rrect(w, h, 24, fill=C["ivory"], outline=C["sand"], ow=2.4)
    d = ImageDraw.Draw(img)
    tabw = e.get("tabw", 200)
    for i, r in enumerate(rows):
        tone = r.get("tone", "gold")
        col = C["red"] if tone == "red" else C["gold"]
        y0 = m + (pad + i * (rowh + gap)) * SS
        y1 = y0 + rowh * SS
        cy = (y0 + y1) / 2
        x_r = m + (w - pad) * SS
        x_l = m + pad * SS
        # the row plate
        d.rounded_rectangle([x_l, y0, x_r, y1], radius=20 * SS, fill="#FFFFFF",
                            outline=rgb(col), width=int(2.2 * SS))
        # the chapter tab on the right
        tx1 = x_r - 14 * SS
        tx0 = tx1 - tabw * SS
        d.rounded_rectangle([tx0, y0 + 14 * SS, tx1, y1 - 14 * SS], radius=16 * SS, fill=rgb(col))
        tag = r.get("tag", "")
        d.text(((tx0 + tx1) / 2, cy), tag, font=rfit(tag, tabw - 26, e.get("tagsize", 27), 900),
               fill=rgb(C["deep"] if tone != "red" else C["ivory"]), anchor="mm", **_kw(tag))
        # the sentence
        text = r.get("text", "")
        avail = (tx0 - x_l) / SS - 46
        ft = rfit(text, avail, e.get("size", 31), 800)
        tr = tx0 - 26 * SS
        d.text((tr, cy), text, font=ft, fill=rgb(C["ink"] if not r.get("strike") else "#8E2B2B"),
               anchor="rm", **_kw(text))
        if r.get("strike"):
            l, t, rr_, b = ft.getbbox(text, **_kw(text))
            d.line([tr - (rr_ - l), cy, tr, cy], fill=rgb(C["red"]), width=int(3 * SS))
        # the copy-arrow linking this row to the next
        if e.get("link", True) and i < len(rows) - 1:
            ax = m + (w / 2) * SS
            d.line([ax, y1 + 5 * SS, ax, y1 + (gap - 5) * SS], fill=rgb(C["gold_dk"]), width=int(3 * SS))
            ay = y1 + (gap - 5) * SS
            d.polygon([(ax, ay + 7 * SS), (ax - 9 * SS, ay - 6 * SS), (ax + 9 * SS, ay - 6 * SS)],
                      fill=rgb(C["gold_dk"]))
    return _finish(img)


def sprite_narrowplate(e):
    """One tier of the narrowing funnel: a trapezoid plate that tapers downward, with its
    stage label inside and a small counter disc at the leading (right) edge. Stack several
    with decreasing `w` and pair them with `wipe` or `settle` so the funnel closes in."""
    w, h = e.get("w", 820), e.get("h", 120)
    taper = e.get("taper", 52)
    img, m = canvas(w, h)
    pts = [(m, m), (m + w * SS, m),
           (m + (w - taper) * SS, m + h * SS), (m + taper * SS, m + h * SS)]
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    drop_shadow(img, mask, alpha=0.34, blur=12, dy=8)
    tone = e.get("tone", "dark")
    if tone == "gold":
        fill_mask(img, mask, None, GOLD, 40)
        label, note, disc_fill, disc_fg = rgb(C["deep"]), rgb(C["gold_dk"]), C["deep"], C["gold_lt"]
    elif tone == "light":
        fill_mask(img, mask, C["ivory"])
        label, note, disc_fill, disc_fg = rgb(C["forest"]), rgb(C["muted"]), None, C["deep"]
    else:
        fill_mask(img, mask, (255, 255, 255, 30))
        label, note, disc_fill, disc_fg = rgb(C["ivory"]), rgb(C["mint"]), None, C["deep"]
    ol = Image.new("L", img.size, 0)
    ImageDraw.Draw(ol).polygon(pts, outline=255, width=int(2.4 * SS))
    fill_mask(img, ol, None, GOLD, 30)
    d = ImageDraw.Draw(img)
    tx = m + w / 2 * SS
    if e.get("n"):
        cx, cy = m + (w - 58) * SS, m + h / 2 * SS
        disc = Image.new("L", img.size, 0)
        ImageDraw.Draw(disc).ellipse([cx - 27 * SS, cy - 27 * SS, cx + 27 * SS, cy + 27 * SS], fill=255)
        if disc_fill:
            fill_mask(img, disc, disc_fill)
        else:
            fill_mask(img, disc, None, GOLD, 45)
        d.text((cx, cy + 1 * SS), str(e["n"]), font=font("cairo", 29, 900),
               fill=rgb(disc_fg), anchor="mm")
        tx = m + (w - 58) / 2 * SS
    if e.get("note"):
        d.text((tx, m + (h / 2 - 21) * SS), e["text"], font=font("cairo", e.get("size", 36), 900),
               fill=label, anchor="mm", **_kw(e["text"]))
        d.text((tx, m + (h / 2 + 27) * SS), e["note"], font=font("cairo", e.get("notesize", 25), 700),
               fill=note, anchor="mm", **_kw(e["note"]))
    else:
        d.text((tx, m + h / 2 * SS), e["text"], font=font("cairo", e.get("size", 36), 900),
               fill=label, anchor="mm", **_kw(e["text"]))
    return _finish(img)


# ------------------------------------------------------------------ day-sprite 28 Dec
def sprite_confound(e):
    """The lurking (confounding) variable drawn as a diagram: the independent on the right
    and the dependent on the left joined by a solid gold arrow, with a dashed box above
    them sending a dashed arrow down to each -- the third variable that may explain both.
    Pair the dashed box with `settle` on a later beat so the explanation lands last."""
    w, h = e.get("w", 900), e.get("h", 430)
    tone = e.get("tone", "light")
    img, m = canvas(w, h)
    d = ImageDraw.Draw(img)
    box_w, box_h, r = e.get("bw", 318), e.get("bh", 104), 20
    bot_y = m + (h - box_h - (48 if e.get("note") else 8)) * SS
    right_x = m + (w - box_w - 10) * SS
    left_x = m + 10 * SS
    if tone == "light":
        bfill, bline, btext = C["ivory"], C["forest"], C["deep"]
        hline, htext = C["gold_dk"], C["gold_dk"]
        note_c = C["muted"]
    else:
        bfill, bline, btext = None, C["gold_lt"], C["ivory"]
        hline, htext = C["gold_lt"], C["gold_lt"]
        note_c = C["mint"]

    def box(x0, y0, label, size, dashed=False, outline=None, fill=None):
        mask = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([x0, y0, x0 + box_w * SS, y0 + box_h * SS], radius=r * SS, fill=255)
        if not dashed:
            drop_shadow(img, mask, alpha=0.30, blur=11, dy=7)
            if fill:
                fill_mask(img, mask, fill)
            else:
                fill_mask(img, mask, (255, 255, 255, 34))
            ol = Image.new("L", img.size, 0)
            ImageDraw.Draw(ol).rounded_rectangle([x0, y0, x0 + box_w * SS, y0 + box_h * SS],
                                                 radius=r * SS, outline=255, width=int(2.6 * SS))
            fill_mask(img, ol, outline or bline)
        else:
            dash(x0, y0, x0 + box_w * SS, y0, outline or hline)
            dash(x0, y0 + box_h * SS, x0 + box_w * SS, y0 + box_h * SS, outline or hline)
            dash(x0, y0, x0, y0 + box_h * SS, outline or hline)
            dash(x0 + box_w * SS, y0, x0 + box_w * SS, y0 + box_h * SS, outline or hline)
        d.text((x0 + box_w / 2 * SS, y0 + box_h / 2 * SS), label,
               font=font("cairo", size, 900), fill=rgb(htext if dashed else btext),
               anchor="mm", **_kw(label))

    def dash(x0, y0, x1, y1, col, seg=15, gap=11, width=2.6):
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 1:
            return
        ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
        s = 0.0
        while s < ln:
            t_end = min(s + seg * SS, ln)
            d.line([x0 + ux * s, y0 + uy * s, x0 + ux * t_end, y0 + uy * t_end],
                   fill=rgb(col), width=int(width * SS))
            s = t_end + gap * SS

    def head(x, y, ux, uy, col, size=15):
        px, py = -uy, ux
        d.polygon([(x, y),
                   (x - ux * size * SS + px * size * 0.6 * SS, y - uy * size * SS + py * size * 0.6 * SS),
                   (x - ux * size * SS - px * size * 0.6 * SS, y - uy * size * SS - py * size * 0.6 * SS)],
                  fill=rgb(col))

    # the solid relationship, right to left
    ay = bot_y + box_h / 2 * SS
    d.line([right_x - 14 * SS, ay, left_x + box_w * SS + 22 * SS, ay], fill=rgb(hline), width=int(5 * SS))
    head(left_x + box_w * SS + 12 * SS, ay, -1, 0, hline, 17)

    box(right_x, bot_y, e.get("cause", "س"), e.get("size", 34), fill=bfill)
    box(left_x, bot_y, e.get("effect", "ص"), e.get("size", 34), fill=bfill)

    # the hidden third variable above, with dashed arrows down to both
    top_x = m + (w - box_w) / 2 * SS
    top_y = m + 6 * SS
    if e.get("hidden"):
        box(top_x, top_y, e["hidden"], e.get("hsize", e.get("size", 34)), dashed=True)
        for tx, sgn in ((right_x + box_w / 2 * SS, 1), (left_x + box_w / 2 * SS, -1)):
            sx = top_x + box_w / 2 * SS + sgn * box_w * 0.30 * SS
            sy = top_y + box_h * SS
            ex, ey = tx, bot_y - 16 * SS
            ln = math.hypot(ex - sx, ey - sy)
            dash(sx, sy, ex - (ex - sx) / ln * 20 * SS, ey - (ey - sy) / ln * 20 * SS, hline)
            head(ex, ey, (ex - sx) / ln, (ey - sy) / ln, hline, 16)
    if e.get("note"):
        d.text((m + w / 2 * SS, bot_y + box_h * SS + 30 * SS), e["note"],
               font=font("cairo", e.get("notesize", 24), 700), fill=rgb(note_c), anchor="mm",
               **_kw(e["note"]))
    return _finish(img)


def sprite_pgauge(e):
    """The significance gauge: a horizontal track read right-to-left from 0 upward, a gold
    dashed threshold at 0.05 splitting it into a 'significant' zone on the right and a
    'not significant' zone on the left, and a disc marker sitting at the observed value.
    Give `p` and `thresh` as fractions of the track (0-1) and pair the marker with `settle`
    so the reading lands after the track is drawn."""
    w, h = e.get("w", 900), e.get("h", 360)
    tone = e.get("tone", "light")
    img, m = canvas(w, h)
    d = ImageDraw.Draw(img)
    pad = e.get("pad", 60)
    track_h = e.get("track", 26)
    ty = m + e.get("ty", 150) * SS
    x_right = m + (w - pad) * SS
    x_left = m + pad * SS
    tw = x_right - x_left

    if tone == "light":
        zone_ok, zone_no = C["jade"], C["sand"]
        line_c, lab_c, note_c = C["gold_dk"], C["deep"], C["muted"]
        disc_fill, disc_text, disc_ring = C["ivory"], C["deep"], C["forest"]
    else:
        zone_ok, zone_no = C["jade"], C["forest"]
        line_c, lab_c, note_c = C["gold_lt"], C["ivory"], C["mint"]
        disc_fill, disc_text, disc_ring = C["ivory"], C["deep"], C["gold_lt"]

    def xv(v):
        return x_right - clamp(v) * tw

    thr = clamp(e.get("thresh", 0.22))
    x_thr = xv(thr)

    # the track: the significant side on the right, the rest on the left
    for x0, x1, col in ((x_thr, x_right, zone_ok), (x_left, x_thr, zone_no)):
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([x0, ty, x1, ty + track_h * SS],
                                              radius=track_h / 2 * SS, fill=255)
        drop_shadow(img, mask, alpha=0.22, blur=9, dy=5)
        fill_mask(img, mask, col)

    # the threshold, dashed, with its label above
    s = ty - 54 * SS
    while s < ty + (track_h + 54) * SS:
        d.line([x_thr, s, x_thr, min(s + 13 * SS, ty + (track_h + 54) * SS)],
               fill=rgb(line_c), width=int(4 * SS))
        s += 24 * SS
    tl = e.get("threshlabel", "حدّ الدلالة ٠٫٠٥")
    d.text((x_thr, ty - 82 * SS), tl, font=font("cairo", e.get("tsize", 25), 900),
           fill=rgb(line_c), anchor="mm", **_kw(tl))

    # the two zone names, under their own halves
    for txt, cx in ((e.get("ok", "دالّة"), (x_thr + x_right) / 2),
                    (e.get("no", "غير دالّة"), (x_left + x_thr) / 2)):
        d.text((cx, ty + (track_h + 46) * SS), txt, font=font("cairo", e.get("zsize", 27), 800),
               fill=rgb(lab_c), anchor="mm", **_kw(txt))

    # the observed reading, a disc on the track
    if e.get("p") is not None:
        px = xv(clamp(e["p"]))
        r = e.get("r", 50) * SS
        cy = ty + track_h / 2 * SS
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).ellipse([px - r, cy - r, px + r, cy + r], fill=255)
        drop_shadow(img, mask, alpha=0.34, blur=13, dy=8)
        fill_mask(img, mask, disc_fill)
        ring = Image.new("L", img.size, 0)
        ImageDraw.Draw(ring).ellipse([px - r, cy - r, px + r, cy + r],
                                     outline=255, width=int(3.4 * SS))
        fill_mask(img, ring, disc_ring)
        pl = e.get("plabel", "p = 0.08")
        d.text((px, cy), pl, font=font("latin", e.get("psize", 27), 900),
               fill=rgb(disc_text), anchor="mm")

    if e.get("note"):
        d.text((m + w / 2 * SS, m + (h - 26) * SS), e["note"],
               font=font("cairo", e.get("notesize", 24), 700), fill=rgb(note_c),
               anchor="mm", **_kw(e["note"]))
    return _finish(img)



def sprite_errmatrix(e):
    """The decision matrix: truth in the population across the top (two columns, read
    right-to-left) against the statistical decision down the right edge (two rows), and
    four cells — two correct decisions on one diagonal, the Type I and Type II errors on
    the other. Pass `cells` as four dicts (`tag`, `label`, `kind`: ok / err) in reading
    order: top-right, top-left, bottom-right, bottom-left."""
    w, h = e.get("w", 940), e.get("h", 620)
    tone = e.get("tone", "light")
    img, m = canvas(w, h)
    d = ImageDraw.Draw(img)
    pad = e.get("pad", 8)
    head = e.get("head", 92)      # the column-header band
    side = e.get("side", 150)     # the row-header column, on the right (RTL)
    gap = e.get("gap", 14)

    if tone == "light":
        head_c, head_tx = C["deep"], C["gold_lt"]
        side_c, side_tx = C["forest"], C["mint"]
        ok_c, ok_tx, ok_tag = C["jade"], C["ivory"], C["gold_lt"]
        er_c, er_tx, er_tag = C["red"], C["ivory"], C["red_lt"]
        note_c = C["muted"]
    else:
        head_c, head_tx = C["gold_dk"], C["ivory"]
        side_c, side_tx = C["deep"], C["gold_lt"]
        ok_c, ok_tx, ok_tag = C["forest"], C["mint"], C["gold_lt"]
        er_c, er_tx, er_tag = C["red"], C["ivory"], C["red_lt"]
        note_c = C["mint"]

    x0 = m + pad * SS
    x1 = m + (w - pad) * SS
    y0 = m + pad * SS
    note_room = 70 * SS if e.get("note") else 0
    y1 = m + (h - pad) * SS - note_room
    xs = x1 - side * SS                 # the row headers sit between xs and x1
    cell_w = (xs - x0 - gap * SS) / 2
    cell_h = (y1 - y0 - head * SS - gap * SS * 2) / 2
    r = e.get("radius", 16) * SS

    def plate(bx0, by0, bx1, by1, col, shadow=True):
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([bx0, by0, bx1, by1], radius=r, fill=255)
        if shadow:
            drop_shadow(img, mask, alpha=0.26, blur=11, dy=6)
        fill_mask(img, mask, col)

    # column headers — the truth in the population
    cols = e.get("cols", ["الفرضية الصفرية صحيحة", "الفرضية الصفرية خاطئة"])
    for i, txt in enumerate(cols[:2]):
        cx0 = x0 + (1 - i) * (cell_w + gap * SS)
        plate(cx0, y0, cx0 + cell_w, y0 + head * SS, head_c)
        d.text((cx0 + cell_w / 2, y0 + head / 2 * SS), txt,
               font=font("cairo", e.get("colsize", 26), 900), fill=rgb(head_tx),
               anchor="mm", **_kw(txt))

    # the corner caption, above the row headers
    corner = e.get("corner", "الحقيقة في المجتمع")
    if corner:
        cwords = corner.split(" ")
        half = (len(cwords) + 1) // 2
        clines = [" ".join(cwords[:half]), " ".join(cwords[half:])] if len(cwords) > 1 else [corner]
        clines = [ln for ln in clines if ln]
        cf = font("cairo", e.get("cornersize", 19), 800)
        for k, ln in enumerate(clines):
            d.text((xs + side / 2 * SS,
                    y0 + head / 2 * SS + (k - (len(clines) - 1) / 2) * 28 * SS),
                   ln, font=cf, fill=rgb(note_c), anchor="mm", **_kw(ln))

    # row headers — the decision taken, down the right edge
    rows = e.get("rows", ["رفضنا الصفرية", "لم نرفض الصفرية"])
    for j, txt in enumerate(rows[:2]):
        ry0 = y0 + head * SS + gap * SS + j * (cell_h + gap * SS)
        plate(xs, ry0, x1, ry0 + cell_h, side_c)
        words = txt.split(" ")
        lines = [" ".join(words[:1]), " ".join(words[1:])] if len(words) > 1 else [txt]
        fs = e.get("rowsize", 25)
        for k, ln in enumerate(lines):
            d.text((xs + side / 2 * SS, ry0 + cell_h / 2 + (k - (len(lines) - 1) / 2) * 38 * SS),
                   ln, font=font("cairo", fs, 900), fill=rgb(side_tx), anchor="mm", **_kw(ln))

    # the four cells
    cells = e.get("cells", [])
    for n, cell in enumerate(cells[:4]):
        j, i = divmod(n, 2)
        cx0 = x0 + (1 - i) * (cell_w + gap * SS)
        cy0 = y0 + head * SS + gap * SS + j * (cell_h + gap * SS)
        err = cell.get("kind") == "err"
        plate(cx0, cy0, cx0 + cell_w, cy0 + cell_h, er_c if err else ok_c)
        tag = cell.get("tag", "")
        lab = cell.get("label", "")
        cxm = cx0 + cell_w / 2
        if tag:
            d.text((cxm, cy0 + cell_h * 0.34), tag,
                   font=font("cairo", e.get("tagsize", 30), 900),
                   fill=rgb(er_tag if err else ok_tag), anchor="mm", **_kw(tag))
            d.text((cxm, cy0 + cell_h * 0.66), lab,
                   font=font("cairo", e.get("labsize", 24), 700),
                   fill=rgb(er_tx if err else ok_tx), anchor="mm", **_kw(lab))
        else:
            d.text((cxm, cy0 + cell_h / 2), lab,
                   font=font("cairo", e.get("labsize", 26), 800),
                   fill=rgb(er_tx if err else ok_tx), anchor="mm", **_kw(lab))

    if e.get("note"):
        d.text((m + w / 2 * SS, m + (h - 24) * SS), e["note"],
               font=font("cairo", e.get("notesize", 25), 700), fill=rgb(note_c),
               anchor="mm", **_kw(e["note"]))
    return _finish(img)



def sprite_revlane(e):
    """Two correction routes side by side: each lane starts from a labelled pill on the
    right and runs left through its milestones, the short route above the long one.
    New for 31 Dec 2026 (post-viva corrections)."""
    lanes = e["lanes"]
    w, h = e.get("w", 950), e.get("h", 150 * len(lanes) + 60)
    tone = e.get("tone", "light")
    if tone == "dark":
        img, m = rrect(w, h, 22, fill="#0A2619", outline=C["gold_dk"], ow=2)
        txt_main, txt_sub, track = C["mint"], C["gold_lt"], C["gold_dk"]
    else:
        img, m = rrect(w, h, 22, fill="#FFFFFF", outline=C["sand"], ow=2)
        txt_main, txt_sub, track = C["deep"], C["muted"], C["sand"]
    d = ImageDraw.Draw(img)
    laneh = (h - 60) / len(lanes)
    for i, ln in enumerate(lanes):
        cy = m + (34 + laneh * (i + 0.5)) * SS
        label = ln["label"]
        heavy = ln.get("weight", "light") == "heavy"
        fl = rfit(label, 230, 27, 900)
        l, t, r, b = fl.getbbox(label, **_kw(label))
        pw = (r - l) + 46 * SS
        px = m + (w - 30) * SS - pw / 2
        pill = Image.new("L", img.size, 0)
        ImageDraw.Draw(pill).rounded_rectangle(
            [px - pw / 2, cy - 30 * SS, px + pw / 2, cy + 30 * SS], radius=30 * SS, fill=255)
        if heavy:
            fill_mask(img, pill, C["emerald"])
            d.rounded_rectangle([px - pw / 2, cy - 30 * SS, px + pw / 2, cy + 30 * SS],
                                radius=30 * SS, outline=rgb(C["gold"]), width=int(2 * SS))
            pill_fg = C["gold_lt"]
        else:
            fill_mask(img, pill, None, GOLD, 40)
            pill_fg = C["deep"]
        d.text((px, cy), label, font=fl, fill=rgb(pill_fg), anchor="mm", **_kw(label))
        # the track running leftwards, with one dot per milestone
        x1 = px - pw / 2 - 26 * SS
        x0 = m + 40 * SS
        d.rounded_rectangle([x0, cy - 4 * SS, x1, cy + 4 * SS], radius=4 * SS, fill=rgb(track))
        stops = ln["stops"]
        n = len(stops)
        for k, st in enumerate(stops):
            sx = x1 - (k + 0.5) * (x1 - x0) / n
            rd = 15 * SS
            if heavy:
                d.ellipse([sx - rd, cy - rd, sx + rd, cy + rd], fill=rgb(C["emerald"]),
                          outline=rgb(C["gold"]), width=int(3 * SS))
            else:
                knob = Image.new("L", img.size, 0)
                ImageDraw.Draw(knob).ellipse([sx - rd, cy - rd, sx + rd, cy + rd], fill=255)
                fill_mask(img, knob, None, GOLD, 60)
            cap = st
            fc = rfit(cap, (x1 - x0) / SS / n - 14, 21, 800)
            d.text((sx, cy + 36 * SS), cap, font=fc, fill=rgb(txt_main if heavy else txt_sub),
                   anchor="mm", **_kw(cap))
        note = ln.get("note", "")
        if note:
            d.text((x1, cy - 40 * SS), note, font=rfit(note, (x1 - x0) / SS - 20, 22, 700),
                   fill=rgb(txt_sub), anchor="rm", **_kw(note))
    return _finish(img)

def _girih_pts(cx, cy, r, inner=0.76, rot=0.0):
    """The eight-point star (girih) as a 16-vertex polygon, in supersampled units."""
    pts = []
    for k in range(16):
        q = r if k % 2 == 0 else r * inner
        a = math.radians(k * 22.5 + rot)
        pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return pts


def sprite_mashrabiya(e):
    """A pierced mashrabiya panel: a girih lattice of eight-point stars on a wooden ground,
    with empty seats where `girihcell` elements land on top of it (1 Jan 2027)."""
    w, h = e.get("w", 940), e.get("h", 680)
    cols, rows = e.get("cols", 4), e.get("rows", 2)
    tone = e.get("tone", "light")
    if tone == "dark":
        ground, strut, seat = [C["deep"], C["night"]], C["gold_dk"], C["night"]
    else:
        ground, strut, seat = [C["sand"], C["cream"]], C["gold_dk"], C["cream"]
    img, m = rrect(w, h, 34, gradient=ground, angle=120, outline=GOLD, ow=4)
    d = ImageDraw.Draw(img)
    cw, ch = w / cols, h / rows
    r = min(cw, ch) * 0.40
    lat = Image.new("L", img.size, 0)
    dl = ImageDraw.Draw(lat)
    # the lattice: a star per seat, and half-stars offset between them, drawn as thin struts
    for ry in range(rows):
        for cx_i in range(cols):
            x = m + (cx_i + 0.5) * cw * SS
            y = m + (ry + 0.5) * ch * SS
            dl.line(_girih_pts(x, y, r * SS) + [_girih_pts(x, y, r * SS)[0]], fill=255, width=int(3 * SS))
            dl.line(_girih_pts(x, y, r * 0.58 * SS, rot=22.5)
                    + [_girih_pts(x, y, r * 0.58 * SS, rot=22.5)[0]], fill=255, width=int(2 * SS))
            for k in range(8):
                a = math.radians(k * 45 + 22.5)
                dl.line([(x + r * 0.9 * SS * math.cos(a), y + r * 0.9 * SS * math.sin(a)),
                         (x + r * 1.55 * SS * math.cos(a), y + r * 1.55 * SS * math.sin(a))],
                        fill=255, width=int(2 * SS))
    fill_mask(img, lat, None, GOLD_SOFT, 45)
    # the seats read as shadowed recesses, so an opened star later reads as light coming through
    for ry in range(rows):
        for cx_i in range(cols):
            x = m + (cx_i + 0.5) * cw * SS
            y = m + (ry + 0.5) * ch * SS
            sm = Image.new("L", img.size, 0)
            ImageDraw.Draw(sm).polygon(_girih_pts(x, y, r * 0.66 * SS), fill=255)
            fill_mask(img, sm, seat)
    if e.get("caption"):
        d.text((m + w / 2 * SS, m + h * SS - 26 * SS), e["caption"], font=font("cairo", 26, 700),
               fill=rgb(C["muted"] if tone == "light" else C["sand"]), anchor="mm", **_kw(e["caption"]))
    return _finish(img)


def sprite_girihcell(e):
    """One star of the mashrabiya, opened: light behind it and a skill named inside.
    `lit` keeps it gold — the single skill that stays chosen for the year."""
    r = e.get("r", 96)
    img, m = canvas(2 * r, 2 * r, 26)
    cx = cy = m + r * SS
    star = Image.new("L", img.size, 0)
    ImageDraw.Draw(star).polygon(_girih_pts(cx, cy, r * SS), fill=255)
    if e.get("lit"):
        halo = star.filter(ImageFilter.GaussianBlur(20 * SS)).point(lambda v: int(v * 0.85))
        layer = Image.new("RGBA", img.size, rgb(C["gold_lt"])[:3] + (0,))
        layer.putalpha(halo)
        img.alpha_composite(layer)
        fill_mask(img, star, None, GOLD, 45)
        label_col, ring_col = C["deep"], C["ivory"]
    else:
        fill_mask(img, star, None, [C["forest"], C["emerald"], C["deep"]], 120)
        label_col, ring_col = C["ivory"], C["gold_lt"]
    ring = Image.new("L", img.size, 0)
    ImageDraw.Draw(ring).polygon(_girih_pts(cx, cy, r * SS), outline=255, width=int(4 * SS))
    fill_mask(img, ring, ring_col)
    txt = e.get("text", "")
    size = e.get("size", 27)
    while size > 15 and font("cairo", size, 800).getlength(txt) > r * SS * 1.34:
        size -= 1
    ImageDraw.Draw(img).text((cx, cy + 2 * SS), txt, font=font("cairo", size, 800),
                             fill=rgb(label_col), anchor="mm", **_kw(txt))
    return _finish(img)


def sprite_varcard(e):
    """One row of the SPSS Variable View, laid out as a workshop card (2 Jan 2027):
    a gold chip on the right carrying the column's Latin name, the Arabic meaning beside
    it, and a worked example underneath. `light` for the ivory scenes."""
    w, h = e.get("w", 840), e.get("h", 140)
    if e.get("light"):
        img, m = rrect(w, h, 26, fill="#FFFFFF", outline=C["gold"], ow=2)
        label, note = rgb(C["ink"]), rgb(C["muted"])
    else:
        img, m = rrect(w, h, 26, fill=(255, 255, 255, 30), outline=C["gold"], ow=2, shadow=False)
        label, note = rgb(C["ivory"]), rgb(C["mint"])
    d = ImageDraw.Draw(img)
    # the gold chip: the column as SPSS itself writes it, in Latin
    key = e.get("key", "Name")
    fk = font("latin", e.get("keysize", 34))
    kw_ = (fk.getbbox(key)[2] - fk.getbbox(key)[0]) / SS
    cw, chh = kw_ + 46, 62
    cx1 = m + (w - 22) * SS
    chip = Image.new("L", img.size, 0)
    ImageDraw.Draw(chip).rounded_rectangle([cx1 - cw * SS, m + (h / 2 - chh / 2) * SS,
                                            cx1, m + (h / 2 + chh / 2) * SS],
                                           radius=16 * SS, fill=255)
    fill_mask(img, chip, None, GOLD, 30)
    d.text((cx1 - cw / 2 * SS, m + h / 2 * SS), key, font=fk, fill=rgb(C["deep"]), anchor="mm")
    tx = cx1 - (cw + 26) * SS
    d.text((tx, m + (h / 2 - 22) * SS), e["text"], font=font("cairo", e.get("size", 36), 800),
           fill=label, anchor="rm", **_kw(e["text"]))
    if e.get("note"):
        d.text((tx, m + (h / 2 + 32) * SS), e["note"], font=font("cairo", e.get("notesize", 27), 600),
               fill=note, anchor="rm", **_kw(e["note"]))
    return _finish(img)


SPRITES = {
    "text": sprite_text, "pill": sprite_pill, "whatsapp": sprite_whatsapp, "emblem": sprite_emblem,
    "doc": sprite_doc, "stamp": sprite_stamp, "note": sprite_note, "check": sprite_check_row,
    "tick": sprite_tick, "step": sprite_step, "star": sprite_star, "line": sprite_line,
    "photo": sprite_photo, "arch": sprite_arch, "weekstrip": sprite_weekstrip, "badge": sprite_badge,
    "seal": sprite_seal, "scale5": sprite_scale5, "bar": sprite_bar, "quote": sprite_quote,
    "slide": sprite_slide_card,
    "fullbleed": sprite_fullbleed,
    "bookwall": sprite_bookwall, "chapter": sprite_chapter, "hardcover": sprite_hardcover, "veil": sprite_veil,
    "lensview": sprite_lensview, "fancard": sprite_fancard, "ticket": sprite_ticket,
    "monthcard": sprite_monthcard, "crowd": sprite_crowd, "scroll": sprite_scrollsheet,
    "hypocard": sprite_hypocard, "paperstack": sprite_paperstack, "quartile": sprite_quartile,
    "player": sprite_player,
    "varnode": sprite_varnode, "arrowdn": sprite_arrowdn, "column": sprite_column,
    "datasheet": sprite_datasheet, "steprow": sprite_steprow, "modelmini": sprite_modelmini,
    "msgcard": sprite_msgcard, "flagrow": sprite_flagrow, "gatecard": sprite_gatecard,
    "indexcard": sprite_indexcard,
    "matchline": sprite_matchline, "printdisk": sprite_printdisk, "quotecard": sprite_quotecard,
    "qbubble": sprite_qbubble, "deckframe": sprite_deckframe,
    "critrow": sprite_critrow, "forkboard": sprite_forkboard,
    "testplate": sprite_testplate, "shelfrow": sprite_shelfrow,
    "cutmap": sprite_cutmap, "journalslot": sprite_journalslot,
    "pgauge": sprite_pgauge,
    "knotball": sprite_knotball, "sieve": sprite_sieve, "qplate": sprite_qplate,
    "casecard": sprite_casecard, "whycard": sprite_whycard,
    "baitmail": sprite_baitmail, "redflag": sprite_redflag,
    "strandcol": sprite_strandcol, "cordpill": sprite_cordpill,
    "titlesplit": sprite_titlesplit,
    "searchbar": sprite_searchbar, "kwchips": sprite_kwchips,
    "echopair": sprite_echopair, "narrowplate": sprite_narrowplate,
    "confound": sprite_confound,
    "errmatrix": sprite_errmatrix,
    "revlane": sprite_revlane,
    "mashrabiya": sprite_mashrabiya, "girihcell": sprite_girihcell,
    "varcard": sprite_varcard,
}


# ------------------------------------------------------------------ backgrounds
def background(kind, tint=None):
    """A kinetic-type scene wants a flat field, not the brand's patterned gradient:
    pass bg "flat" and `tint` (one colour, or two for a soft duotone sweep)."""
    if kind == "flat":
        cols = tint if isinstance(tint, list) else [tint or C["emerald"], tint or C["emerald"]]
        return linear_gradient((RW, RH), cols, 115)
    if kind == "ivory":
        bg = linear_gradient((RW, RH), [C["ivory"], C["cream"], C["sand"]], 90)
        col, alpha = C["gold"], 30
    elif kind == "emerald":
        bg = linear_gradient((RW, RH), [C["forest"], C["emerald"], C["deep"]], 120)
        col, alpha = C["gold"], 30
    else:
        bg = linear_gradient((RW, RH), [C["night"], C["deep"], C["emerald"]], 100)
        col, alpha = C["gold"], 30
    d = ImageDraw.Draw(bg)
    cell = 180
    rr = cell * 0.42
    c = rgb(col)[:3] + (alpha,)
    y, row = 0, 0
    while y < RH + cell:
        x = cell / 2 if row % 2 else 0
        while x < RW + cell:
            pts = []
            for k in range(16):
                q = rr if k % 2 == 0 else rr * 0.76
                a = math.radians(k * 22.5)
                pts.append((x + q * math.cos(a), y + q * math.sin(a)))
            d.line(pts + [pts[0]], fill=c, width=2)
            x += cell
        y += cell * 0.866
        row += 1
    return bg


def glow_sprite(color, r, alpha):
    size = int(r * 3)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r], fill=rgb(color)[:3] + (alpha,))
    return img.filter(ImageFilter.GaussianBlur(r * 0.45))


# ------------------------------------------------------------------ animation
def place(frame, spr, cx, cy, alpha=1.0, scale=1.0, reveal=1.0, reveal_v=1.0, sx=1.0):
    if alpha <= 0.01:
        return
    s = spr
    if abs(scale - 1.0) > 0.005 or abs(sx - 1.0) > 0.005:
        s = spr.resize((max(1, int(spr.width * scale * sx)), max(1, int(spr.height * scale))),
                       Image.BILINEAR)
    x, y = int(cx - s.width / 2), int(cy - s.height / 2)
    if reveal < 0.999:
        keep = max(1, int(s.width * reveal))
        x += s.width - keep                      # RTL: the right edge stays put
        s = s.crop((s.width - keep, 0, s.width, s.height))
    if reveal_v < 0.999:
        keep = max(1, int(s.height * reveal_v))  # the top edge stays put: it unrolls downward
        s = s.crop((0, 0, s.width, keep))
    if alpha < 0.999:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(s, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


def animate(e, t):
    t0 = e.get("t", 0.0)
    dur = e.get("dur", 0.55)
    p = clamp((t - t0) / dur)
    if p <= 0:
        return None
    anim = e.get("anim", "up")
    if anim == "up":
        q = ease_out_cubic(p)
        return 0, (1 - q) * 70, q, 1.0
    if anim == "right":
        q = ease_out_cubic(p)
        return (1 - q) * 180, 0, q, 1.0
    if anim == "left":
        q = ease_out_cubic(p)
        return -(1 - q) * 180, 0, q, 1.0
    if anim == "pop":
        q = ease_out_back(p)
        return 0, 0, clamp(p * 2), 0.5 + 0.5 * q
    if anim == "slam":
        q = ease_out_cubic(clamp(p * 1.6))
        return 0, 0, clamp(p * 3), 2.4 - 1.4 * q
    if anim == "fade":
        return 0, 0, p, 1.0
    if anim == "pulse":
        q = ease_out_back(p)
        sc = 0.55 + 0.45 * q
        if p >= 1:
            sc = 1 + 0.045 * math.sin((t - t0 - dur) * 2 * math.pi * 1.1)
        return 0, 0, clamp(p * 2), sc
    if anim == "spin":   # slow rotation feel via gentle scale breathing
        return 0, 0, clamp(p * 2), 1 + 0.03 * math.sin((t - t0) * 2.2)
    if anim == "drop":   # falls in from above and settles with a bounce
        q = ease_out_back(p, 1.5)
        return 0, -(1 - q) * 460, clamp(p * 3), 1.0
    if anim == "zoom":   # grows from small without pop's overshoot
        q = ease_out_cubic(p)
        return 0, 0, clamp(p * 2), 0.28 + 0.72 * q
    if anim == "wipe":   # revealed right-to-left, the way Arabic is read
        return 0, 0, 1.0, 1.0, ease_out_cubic(p)
    if anim == "rise":   # a long travel up from below, settling with a small overshoot
        q = ease_out_back(p, 1.15)
        return 0, (1 - q) * 300, clamp(p * 2.2), 1.0
    if anim == "swing":  # swings in from the side and rocks to a stop, like a hung card
        q = ease_out_cubic(p)
        rock = 0.0 if p >= 1 else 46 * (1 - p) * math.sin(p * math.pi * 3.1)
        return (1 - q) * 150 + rock, 0, clamp(p * 2.4), 1.0
    if anim == "unroll":  # opens downward from its top edge -- for the scroll
        return 0, 0, 1.0, 1.0, 1.0, ease_out_cubic(p)
    if anim == "flip":   # turns over on its vertical axis, the way a card is flipped
        q = ease_out_cubic(p)
        sx = abs(math.cos(q * math.pi))
        return 0, 0, 1.0, 1.0, 1.0, 1.0, max(sx, 0.02)
    if anim == "sprout":  # grows upward out of its own base -- a column rising from its table
        q = ease_out_cubic(p)
        hh = e.get("h", e.get("height", 200))
        qq = max(q, 0.03)
        return 0, hh * (1 - qq) / 2, clamp(p * 4), qq, 1.0, 1.0, 1 / qq
    if anim == "peel":   # writes itself right-to-left while it settles down onto the page
        q = ease_out_cubic(p)
        return 0, (1 - q) * 26, clamp(p * 3), 1.0, ease_out_cubic(clamp(p * 1.25))
    if anim == "settle":  # arrives from above, overshoots once, then damps to rest
        q = ease_out_cubic(p)
        rock = 0.0 if p >= 1 else 34 * (1 - p) ** 1.4 * math.sin(p * math.pi * 2.4)
        return 0, -(1 - q) * 300 + rock, clamp(p * 2.6), 1.0
    if anim == "glide":  # arrives on a diagonal from the lower right and overshoots once
        q = ease_out_back(p, 1.1)
        return (1 - q) * 130, (1 - q) * 150, clamp(p * 2.2), 1.0
    if anim == "squash":  # lands with a squash and stretch, the way a stamped card would
        q = ease_out_cubic(p)
        k = 0.3 * (1 - q) * math.cos(p * math.pi * 2.6)
        return 0, 0, clamp(p * 3), 1 + k, 1.0, 1.0, (1 - k) / (1 + k)
    if anim == "float":  # eases up, then breathes in place
        q = ease_out_cubic(p)
        bob = 0.0 if p < 1 else 9 * math.sin((t - t0 - dur) * 1.7)
        return 0, (1 - q) * 46 + bob, q, 1.0
    if anim == "hinge":  # opens on its own vertical axis, the way a switch board swings out
        q = ease_out_cubic(p)
        return 0, 0, clamp(p * 3), 1.0, 1.0, 1.0, max(0.05, q)
    if anim == "converge":  # slides in from its own side and settles into the braid
        q = ease_out_cubic(p)
        return (1 - q) * e.get("dx0", 260), (1 - q) * 40, clamp(p * 2.2), 1.0
    if anim == "dangle":   # drops on a line and swings twice before it hangs still
        q = ease_out_cubic(p)
        sway = 0.0 if p >= 1 else 26 * (1 - p) ** 1.3 * math.sin(p * math.pi * 3.4)
        return sway, -(1 - q) * 520, clamp(p * 3), 1.0
    if anim == "plunge":  # drops hard from above and squashes once on landing
        q = ease_out_cubic(p)
        k = 0.0 if p < 0.82 else 0.22 * math.sin((p - 0.82) / 0.18 * math.pi)
        return 0, -(1 - q) * 520, clamp(p * 4), 1 - k, 1.0, 1.0, (1 + k) / (1 - k)
    return 0, 0, 1, 1


class Reel:
    def __init__(self, spec):
        self.spec = spec
        self.scenes = []
        self.fadein = spec.get("fadein", 0.25)
        start = 0.0
        for sc in spec["scenes"]:
            bg = background(sc.get("bg", "deep"), sc.get("tint"))
            light = sc.get("bg") == "ivory"
            glow = glow_sprite(sc.get("glow", C["jade"]), 380, 60 if light else 110)
            els = []
            for e in sc["elements"]:
                if e["type"] == "text":
                    e.setdefault("dark_bg", not light)
                if "bottom" in e:   # anchor the element's lower edge (people stand on the frame edge)
                    hh = e.get("height", e.get("h", 0))
                    e["y"] = e["bottom"] - hh / 2
                if e["type"] == "counter":
                    els.append((e, Counter(e), e["x"], e["y"]))
                    continue
                els.append((e, SPRITES[e["type"]](e), e["x"], e["y"]))
            self.scenes.append(dict(start=start, dur=sc["dur"], bg=bg, glow=glow, els=els,
                                    shake=sc.get("shake"), camera=sc.get("camera")))
            start += sc["dur"]
        self.total = start

    def scene_frame(self, sc, t):
        f = sc["bg"].copy()
        place(f, sc["glow"], 540 + 240 * math.sin(t * 0.6 + sc["start"]), 760 + 200 * math.cos(t * 0.45))
        def draw(e, spr, x, y):
            fr = holder[0]
            if isinstance(spr, Counter):
                spr.draw(fr, t)
                return
            a = animate(e, t)
            if a is None:
                return
            a = tuple(a) + (1.0,) * (7 - len(a))
            dx, dy, al, scale, rev, rev_v, sx = a
            if "shine" in e and e["shine"] <= t < e["shine"] + e.get("shine_dur", 0.8):
                spr = add_shine(spr, (t - e["shine"]) / e.get("shine_dur", 0.8))
            place(fr, spr, x + dx, y + dy, al, scale, rev, rev_v, sx)

        holder = [f]
        for e, spr, x, y in sc["els"]:
            if not e.get("hud"):
                draw(e, spr, x, y)
        cam = sc.get("camera")
        if cam:
            # camera pull-back / push: zoom from `from` to `to` between t0 and t1 around (x, y)
            q = clamp((t - cam.get("t0", 0)) / max(cam.get("t1", 1) - cam.get("t0", 0), 1e-3))
            q = q * q * (3 - 2 * q)
            z = cam.get("from", 3.0) + (cam.get("to", 1.0) - cam.get("from", 3.0)) * q
            cx = cam.get("x", RW / 2) + (RW / 2 - cam.get("x", RW / 2)) * q
            cy = cam.get("y", RH / 2) + (RH / 2 - cam.get("y", RH / 2)) * q
            if z > 1.001:
                w, h = RW / z, RH / z
                l = clamp(cx - w / 2, 0, RW - w)
                tp = clamp(cy - h / 2, 0, RH - h)
                f = f.crop((int(l), int(tp), int(l + w), int(tp + h))).resize((RW, RH), Image.BICUBIC)
                holder[0] = f
        for e, spr, x, y in sc["els"]:
            if e.get("hud"):
                draw(e, spr, x, y)
        f = holder[0]
        if sc["shake"] is not None:
            ts = sc["shake"]
            if ts <= t < ts + 0.3:
                k = 1 - (t - ts) / 0.3
                ox = int(14 * k * math.sin(t * 90))
                oy = int(10 * k * math.cos(t * 70))
                f = Image.fromarray(np.roll(np.roll(np.asarray(f), ox, axis=1), oy, axis=0), "RGBA")
        return f

    def finished(self, sc, t):
        """The scene, plus the moving finish that keeps it from reading as a slideshow.
        Every scene drifts unless its spec turns motion off with "motion": null."""
        spec_sc = self.spec["scenes"][self.scenes.index(sc)] if sc in self.scenes else {}
        motion = spec_sc.get("motion", self.spec.get("motion", {"kind": "push", "amount": 0.07}))
        return filmic.finish(self.scene_frame(sc, t), t, sc["dur"], motion,
                             self.spec.get("grain", 5.0), self.spec.get("vignette", 0.38))

    def frame(self, gt):
        for i, sc in enumerate(self.scenes):
            if sc["start"] <= gt < sc["start"] + sc["dur"] or i == len(self.scenes) - 1:
                f = self.finished(sc, gt - sc["start"])
                end = sc["start"] + sc["dur"]
                if (i + 1 < len(self.scenes) and gt > end - XFADE
                        and not self.spec["scenes"][i + 1].get("cut")):
                    nxt = self.finished(self.scenes[i + 1], 0.0)
                    f = Image.blend(f, nxt, clamp((gt - (end - XFADE)) / XFADE))
                fi = self.fadein
                if gt < fi:
                    f = Image.blend(Image.new("RGBA", f.size, (0, 0, 0, 255)), f, gt / fi)
                return f
        return self.scenes[-1]["bg"].copy()


# ------------------------------------------------------------------ music
MOODS = {
    # root: Hz of the tonic · semis: scale steps · lead: melodic voice · drum: pattern name
    # phrase: scale-degree line · swing: 0-0.25 · air: bed texture
    "hijaz": dict(root=146.83, semis=[0, 1, 4, 5, 7, 8, 10, 12, 13, 16], lead="oud", drum="maqsum",
                  phrase=[0, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 5, 4, 3, 2, 0], swing=0.0, air="drone",
                  bright=1.0),
    # thesis writing: warm minor, patient, resolves upward — "you will finish this"
    "resolve": dict(root=130.81, semis=[0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19], lead="oud",
                    drum="maqsum", phrase=[0, 2, 4, 2, 3, 5, 4, 2, 0, 2, 4, 7, 5, 4, 2, 0],
                    swing=0.06, air="pad", bright=0.85),
    # statistics: bright, precise, ticking — numbers clicking into place
    "insight": dict(root=174.61, semis=[0, 1, 3, 5, 7, 8, 10, 12, 13, 15, 17, 19], lead="bell",
                    drum="tick", phrase=[0, 3, 2, 5, 4, 3, 7, 5, 4, 3, 2, 3, 5, 7, 5, 3],
                    swing=0.0, air="shimmer", bright=1.25),
    # questionnaires: fast, upbeat, forward motion — responses arriving
    "pulse": dict(root=164.81, semis=[0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19], lead="pluck",
                  drum="ayyub", phrase=[0, 4, 2, 4, 5, 4, 2, 0, 2, 5, 4, 7, 5, 4, 2, 4],
                  swing=0.10, air="shaker", bright=1.15),
    # market data: low, serious, driving — a trading floor at work
    "market": dict(root=110.00, semis=[0, 2, 3, 5, 7, 8, 11, 12, 14, 15, 17], lead="pizz",
                   drum="drive", phrase=[0, 0, 3, 2, 0, 5, 3, 2, 0, 0, 7, 5, 3, 2, 0, 0],
                   swing=0.0, air="sub", bright=0.9),
    # warm and unhurried, a major key that simply reassures — for the closing/service reels
    "noor": dict(root=174.61, semis=[0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19], lead="felt",
                 drum="wahda", phrase=[0, 2, 4, 2, 5, 4, 2, 0, 4, 5, 7, 5, 4, 2, 0, 2],
                 swing=0.08, air="pad", bright=0.95),
    # classical Arabic colour, slow and dignified — for publishing and certification
    "saba": dict(root=138.59, semis=[0, 1, 3, 4, 7, 8, 10, 12, 13, 15, 16], lead="oud",
                 drum="wahda", phrase=[0, 1, 2, 3, 2, 1, 0, 3, 4, 3, 2, 1, 2, 1, 0, 0],
                 swing=0.0, air="drone", bright=0.8),
    # the research question: bright, climbing, each phrase a step higher — "it comes together"
    "ascent": dict(root=155.56, semis=[0, 2, 3, 5, 7, 9, 10, 12, 14, 15, 17, 19], lead="bell",
                   drum="maqsum", phrase=[0, 2, 4, 5, 7, 5, 4, 2, 4, 5, 7, 9, 7, 5, 4, 2],
                   swing=0.04, air="shimmer", bright=1.1),
    # study tools: slow, careful, hand-made — craft and validation
    "craft": dict(root=196.00, semis=[0, 1, 3, 5, 6, 8, 10, 12, 13, 15, 17], lead="felt",
                  drum="wahda", phrase=[0, 2, 1, 3, 2, 4, 3, 2, 1, 3, 5, 4, 3, 2, 1, 0],
                  swing=0.12, air="pad", bright=0.8),
}


def _lead_tone(kind, fr, pt, rng):
    """One plucked/struck note of the mood's melodic voice."""
    if kind == "bell":
        body = (np.sin(2 * np.pi * fr * pt) + 0.6 * np.sin(2 * np.pi * 2.76 * fr * pt)
                + 0.3 * np.sin(2 * np.pi * 5.4 * fr * pt))
        return np.exp(-pt * 4.5) * body
    if kind == "pluck":
        body = np.sign(np.sin(2 * np.pi * fr * pt)) * 0.35 + np.sin(2 * np.pi * fr * pt)
        return np.exp(-pt * 11) * body
    if kind == "pizz":
        body = np.sin(2 * np.pi * fr * pt) + 0.4 * np.sin(2 * np.pi * 3 * fr * pt)
        return np.exp(-pt * 16) * body + 0.25 * np.exp(-pt * 60) * rng.standard_normal(len(pt))
    if kind == "felt":
        body = np.sin(2 * np.pi * fr * pt) + 0.25 * np.sin(2 * np.pi * 2 * fr * pt)
        return (1 - np.exp(-pt * 40)) * np.exp(-pt * 3.2) * body
    # "oud": the original plucked stack
    body = (np.sin(2 * np.pi * fr * pt) + 0.5 * np.sin(2 * np.pi * 2 * fr * pt)
            + 0.25 * np.sin(2 * np.pi * 3 * fr * pt))
    return np.exp(-pt * 7) * body


DRUMS = {
    "maqsum": [("dum", 0.0), ("tak", 1.0), ("dum", 2.0), ("tak", 3.0), ("tak", 3.5)],
    "ayyub":  [("dum", 0.0), ("tak", 0.75), ("dum", 1.5), ("tak", 2.0), ("dum", 2.5), ("tak", 3.25)],
    "drive":  [("dum", 0.0), ("dum", 1.0), ("tak", 1.5), ("dum", 2.0), ("dum", 3.0), ("tak", 3.5)],
    "tick":   [("tak", 0.0), ("tak", 0.5), ("dum", 1.0), ("tak", 1.5), ("tak", 2.0),
               ("tak", 2.5), ("dum", 3.0), ("tak", 3.5)],
    "wahda":  [("dum", 0.0), ("tak", 2.0)],
}


def music(path, seconds, bpm=92, sr=44100, seed=1, hits=(), mood="hijaz"):
    """Original track. `mood` picks the scale, melodic voice, drum pattern and bed,
    so two reels in the same batch do not sound like the same cue retimed."""
    m = MOODS.get(mood, MOODS["hijaz"])
    n = int(seconds * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    beat = 60 / bpm
    base = m["root"]
    scale = [base * 2 ** (s / 12) for s in m["semis"]]
    rng = np.random.default_rng(seed)

    # bed
    air = m["air"]
    if air == "drone":
        out += 0.05 * (np.sin(2 * np.pi * base / 2 * t) + 0.6 * np.sin(2 * np.pi * base * 0.75 * t))
    elif air == "pad":
        sweep = 0.5 + 0.5 * np.sin(2 * np.pi * t / max(4.0, seconds / 2))
        out += 0.045 * (1 + 0.3 * sweep) * (np.sin(2 * np.pi * base / 2 * t)
                                            + 0.5 * np.sin(2 * np.pi * base * 1.5 * t))
    elif air == "sub":
        out += 0.07 * np.sin(2 * np.pi * base / 2 * t) * (0.8 + 0.2 * np.sin(2 * np.pi * t / 3))
    elif air == "shimmer":
        out += 0.03 * np.sin(2 * np.pi * base * 4 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 2.5))
        out += 0.035 * np.sin(2 * np.pi * base / 2 * t)
    elif air == "shaker":
        step = beat / 2
        pos = 0.0
        while pos < seconds:
            s0 = int(pos * sr)
            ln = min(int(0.08 * sr), n - s0)
            if ln > 0:
                pt = np.arange(ln) / sr
                amp = 0.035 if int(pos / step) % 2 else 0.055
                out[s0:s0 + ln] += amp * np.exp(-pt * 70) * rng.standard_normal(ln)
            pos += step

    # melody
    phrase = m["phrase"]
    swing, k, pos = m["swing"], 0, 0.0
    while pos < seconds:
        step = beat / 2
        idx = phrase[k % len(phrase)] + (2 if (k // 16) % 2 else 0)
        fr = scale[min(idx, len(scale) - 1)] * 2
        off = swing * beat if k % 2 else 0.0
        s0 = int((pos + off) * sr)
        ln = min(int(0.55 * sr), n - s0)
        if ln > 0 and not (k % 8 == 7):
            pt = np.arange(ln) / sr
            out[s0:s0 + ln] += 0.09 * m["bright"] * _lead_tone(m["lead"], fr, pt, rng)
        pos += step
        k += 1

    # drums
    pattern = DRUMS.get(m["drum"], DRUMS["maqsum"])
    bar, b = beat * 4, 0
    while b * bar < seconds:
        for kind, offb in pattern:
            s0 = int((b * bar + offb * beat) * sr)
            if s0 >= n:
                continue
            ln = min(int(0.3 * sr), n - s0)
            pt = np.arange(ln) / sr
            if kind == "dum":
                lo = 62 if m["drum"] == "drive" else 70
                out[s0:s0 + ln] += 0.38 * np.exp(-pt * 14) * np.sin(2 * np.pi * (lo + 60 * np.exp(-pt * 25)) * pt)
            else:
                out[s0:s0 + ln] += 0.10 * np.exp(-pt * 45) * rng.standard_normal(ln)
                out[s0:s0 + ln] += 0.08 * np.exp(-pt * 30) * np.sin(2 * np.pi * 420 * m["bright"] * pt)
        b += 1

    fade = np.minimum(1, t / 1.0) * np.minimum(1, (seconds - t) / 1.5)
    out *= fade
    out /= max(1e-6, np.abs(out).max()) / 0.6
    # impact accents on slams / counters landing
    for th in hits:
        s0 = int(th * sr)
        if 0 <= s0 < n:
            ln = min(int(0.8 * sr), n - s0)
            pt = np.arange(ln) / sr
            out[s0:s0 + ln] += 0.55 * np.exp(-pt * 7) * np.sin(2 * np.pi * (48 + 110 * np.exp(-pt * 20)) * pt)
            out[s0:s0 + ln] += 0.08 * np.exp(-pt * 9) * rng.standard_normal(ln)
    out = 0.89 * np.tanh(out * 1.1) / np.tanh(1.1)
    st = np.stack([out, out], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def mix_voice(wav_path, vo, seconds, duck=0.22):
    """Lay the narration over the music track in place, ducking the music under it.
    `duck` is what the music drops to while the voice speaks (0.22 = -13 dB)."""
    import voice as voice_mod

    with wave.open(wav_path, "rb") as w:
        sr, nch = w.getframerate(), w.getnchannels()
        bed = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    bed = bed.reshape(-1, nch)
    speech, gate = voice_mod.track(vo, seconds, sr)
    n = min(len(bed), len(speech))
    bed, speech, gate = bed[:n], speech[:n], gate[:n]
    ducked = bed * (1 - (1 - duck) * gate)[:, None]
    out = ducked + speech[:, None] * 0.95
    out = 0.92 * np.tanh(out * 1.15) / np.tanh(1.15)
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(nch)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())


def render(spec_path, out_path):
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    reel = Reel(spec)
    wav = out_path.replace(".mp4", ".wav")
    hits, st = [], 0.0
    for sc in spec["scenes"]:
        for e in sc["elements"]:
            if e.get("anim") == "slam":
                hits.append(st + e.get("t", 0) + e.get("dur", 0.55) * 0.6)
            elif e["type"] == "counter":
                hits.append(st + e.get("t", 0) + e.get("dur", 1.2))
        st += sc["dur"]
    music(wav, reel.total, bpm=spec.get("bpm", 92), seed=spec.get("music_seed", 1), hits=hits,
          mood=spec.get("mood", "hijaz"))
    if spec.get("vo"):
        mix_voice(wav, spec["vo"], reel.total, duck=spec.get("duck", 0.22))
    # Encoded to Meta's published Reels requirements (checked 11 Nov 2026):
    #   container mp4 / H.264 High, progressive, 4:2:0, fixed 30 fps (Meta accepts 24-60)
    #   closed GOP of 2 s -- Facebook's Reels API asks for 2-5 s and rejects open GOP
    #   AAC-LC 48 kHz stereo, >= 128 kbps (Meta's minimum; we send 192)
    #   VBR around 10 Mbps, inside Instagram's recommended 8-12 and under Facebook's 25 cap
    #   bt709 tagged, moov up front so the upload can be scanned without the whole file
    # Meta re-encodes everything it receives, so a generous master is what survives that pass;
    # `vbitrate` lets a spec dial it down when a batch has to stay light in git.
    vb = spec.get("vbitrate", "10M")
    gop = int(round(FPS * spec.get("gop_seconds", 2)))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}",
           "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", spec.get("preset", "medium"),
           "-profile:v", "high", "-level", "4.0",
           "-b:v", vb, "-maxrate", spec.get("maxrate", "12M"), "-bufsize", spec.get("bufsize", "20M"),
           "-g", str(gop), "-keyint_min", str(gop), "-sc_threshold", "0", "-flags", "+cgop",
           "-r", str(FPS), "-fps_mode", "cfr", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           # 2 Jan 2027: deliver at broadcast loudness with a true-peak ceiling, so the
           # reel is not played back quiet next to everything else in the feed
           "-af", "loudnorm=I={}:TP=-2.0:LRA=9,alimiter=limit=0.66:level=disabled".format(spec.get("loudness", -14.5)),
           "-c:a", "aac", "-profile:a", "aac_low", "-ar", "48000", "-ac", "2",
           "-b:a", spec.get("abitrate", "192k"),
           "-shortest", "-movflags", "+faststart", "-use_editlist", "0", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nframes = int(reel.total * FPS)
    for i in range(nframes):
        proc.stdin.write(reel.frame(i / FPS).convert("RGB").tobytes())
        if i % 120 == 0:
            print(f"frame {i}/{nframes}", flush=True)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    last = reel.scenes[spec.get("cover_scene", -1)]
    reel.scene_frame(last, spec.get("cover_t", last["dur"] - 0.01)).convert("RGB").save(out_path.replace(".mp4", "-cover.png"))
    print("done", out_path)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
