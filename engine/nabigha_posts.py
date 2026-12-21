"""
Feed posts (1080 x 1350) for المؤسسة النابغة.

    python3 engine/nabigha_posts.py nabigha/posts/batch-01

Re-skins kit (palette, Tajawal, logo, WhatsApp number) exactly as engine/brands.py does
for the reels, then renders <batch>/content.json with the Al-Nabigha templates below:
navy / royal / ice backgrounds, a triangle lattice with small hexagons strongest at the
edges, hexagonal motifs from the logo. Nothing purple or gold: that is المنهجية.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from brands import NABIGHA  # noqa: E402

kit.C.update(NABIGHA["palette"])
kit.RING[:] = NABIGHA["ring"]
kit.WARM[:] = NABIGHA["warm"]
kit.FONT_FILES.update(NABIGHA["fonts"])
kit.font.cache_clear()
kit.LOGO = NABIGHA["logo"]
kit.CONTACT.update(NABIGHA["contact"])

from PIL import Image, ImageDraw  # noqa: E402
from kit import C, W, H, Canvas, font, measure  # noqa: E402  (H is re-bound for stories)

SKY = ["#CFE6FF", "#8FB8FF", "#4F8BFF"]


def _hex(cx, cy, r, rot=30):
    return [(cx + r * math.cos(math.radians(60 * q + rot)), cy + r * math.sin(math.radians(60 * q + rot))) for q in range(6)]


def lattice(c, dark=True):
    """Al-Nabigha triangle lattice with hexagon nodes, strongest at the edges."""
    k = kit.S
    lay = Image.new("L", (W * k, H * k), 0)
    d = ImageDraw.Draw(lay)
    step = 64 * k
    t60 = math.tan(math.radians(60))
    Hk, Wk = H * k, W * k
    for x in range(-Hk, Wk + Hk, step):
        d.line([(x, 0), (x + Hk / t60, Hk)], fill=120, width=2 * k)
        d.line([(x, 0), (x - Hk / t60, Hk)], fill=120, width=2 * k)
    hy = step * t60 / 2
    j = 0
    y = 0.0
    while y < Hk + hy:
        i = 0
        x = 0.0
        while x < Wk + step:
            xx = x + (step / 2 if j % 2 else 0)
            if (i + j) % 3 == 0:
                d.polygon(_hex(xx, y, 7 * k), outline=255)
            x += step
            i += 1
        y += hy
        j += 1
    import numpy as np
    a = np.asarray(lay, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:Hk, 0:Wk].astype(np.float32)
    edge = np.minimum.reduce([xx, Wk - 1 - xx, yy, Hk - 1 - yy]) / k
    a *= 0.28 + 0.72 * np.clip(1 - edge / 230.0, 0, 1)
    col = (210, 228, 255) if dark else (27, 58, 143)
    st = 0.30 if dark else 0.26
    base = np.asarray(c.im.convert("RGB"), dtype=np.float32)
    m = (a * st)[..., None]
    out = base * (1 - m) + np.array(col, dtype=np.float32) * m
    c.im = Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")


def head(c, p, dark=True):
    """Al-Nabigha frame (its own, not المنهجية's): the title centred at the top, no logo up
    there — the full original logo lives in the bottom band (see footer)."""
    c.text((W / 2, 36), p["title1"], font("kufi", 74), fill="#FFFFFF" if dark else C["plum"], anchor="ma")
    c.text((W / 2, 142), p["title2"], font("kufi", 80), gradient=SKY if dark else [C["purple"], C["magenta"], "#5AA8FF"],
           angle=0, anchor="ma")


def footer(c, p, dark=True, top=1178):
    """Bottom band: white glass with a sapphire hairline, the full original logo (hexagon +
    name) on the right, CTA + WhatsApp number + website stacked beside it. Small hexagons
    keep the band textured to the edge (no flat strip)."""
    c.shape("rect", [0, top, W, H], fill="#FFFFFF", opacity=238)
    c.shape("rect", [0, top, W, top + 5], gradient=["#2F6BFF", "#8FB8FF", "#2F6BFF"], angle=0)
    for i in range(12):
        x = 30 + i * 92
        c.shape("poly", _hex(x, H - 14, 16), fill="#E3ECFA")
    lw = 150
    lg = Image.open(kit.LOGO).convert("RGBA")
    lh = lw * lg.height / lg.width
    lg = lg.resize((int(lw * kit.S), int(lh * kit.S)), Image.LANCZOS)
    cy = (top + H) / 2 - 4
    c.im.alpha_composite(lg, (int((W - 70 - lw) * kit.S), int((cy - lh / 2) * kit.S)))
    xr = W - 70 - lw - 40
    c.line([(xr + 20, top + 30), (xr + 20, H - 40)], "#C9D2DE", 2)
    c.text((xr, top + 26), p["cta"], font("almarai-xb", 27), fill=C["plum"], anchor="ra")
    num = kit.CONTACT["whatsapp"]
    fnum = font("latin", 32)
    nw, _ = measure(num, fnum)
    y2 = top + 98
    c.shape("poly", _hex(xr - 18, y2, 20), fill=C["green"])
    c.text((xr - 18, y2 + 1), "☎", font("latin", 20), fill="#FFFFFF", anchor="mm")
    c.text((xr - 50, y2), "واتساب", font("almarai-xb", 26), fill=C["green"], anchor="rm")
    c.text((xr - 150, y2 + 1), num, fnum, fill=C["ink"], anchor="rm")
    c.text((xr, top + 140), p.get("site", "alnabeghah-academy.com"), font("latin", 24), fill="#2F6BFF", anchor="ra")


# ------------------------------------------------------------------ 1. decision honeycomb (navy)
def test_honeycomb(p):
    """Navy: a honeycomb decision map. The researcher's question sits in the big central
    hexagon; around it, hexagon cells each pair a question type with the statistical test that
    answers it, linked to the centre by thin spokes (choosing the right test in SPSS)."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["plum"], "#12286A"], angle=115)
    c.glow(540, 720, 440, C["magenta"], 110)
    lattice(c, True)
    head(c, p, True)
    cx, cy = 540, 688
    cells = p["cells"]
    R = 286
    pos = []
    for i in range(len(cells)):
        a = math.radians(-90 + i * 360 / len(cells))
        pos.append((cx + R * math.cos(a), cy + R * 1.02 * math.sin(a)))
    for (x, y) in pos:
        c.line([(cx, cy), (x, y)], "#4F8BFF", 4)
    # centre
    c.shape("poly", _hex(cx, cy, 150), fill="#FFFFFF", shadow=dict(offset=(0, 18), blur=30, alpha=140, color="#000000"))
    c.shape("poly", _hex(cx, cy, 136), gradient=[C["purple"], C["magenta"]], angle=90)
    c.text((cx, cy - 34), p["centre"][0], font("kufi", 36), fill="#FFFFFF", anchor="mm")
    c.text((cx, cy + 22), p["centre"][1], font("kufi", 36), fill="#CFE6FF", anchor="mm")
    c.text((cx, cy + 74), "SPSS", font("latin", 26), fill="#FFFFFF", anchor="mm")
    for (x, y), (q, t) in zip(pos, cells):
        c.shape("poly", _hex(x, y, 132), fill="#8FB8FF", shadow=dict(offset=(0, 12), blur=22, alpha=120, color="#000000"))
        c.shape("poly", _hex(x, y, 124), fill="#FFFFFF")
        c.text((x, y - 24), q, font("almarai-xb", 23), fill=C["muted"], anchor="mm")
        c.text((x, y + 26), t, font("kufi", 30), fill=C["plum"], anchor="mm")
    c.text((W / 2, 1140), p["line"], font("almarai-xb", 32), fill="#CFE6FF", anchor="mm")
    footer(c, p, True)
    return c


# ------------------------------------------------------------------ 2. two lenses (ice)
def two_lenses(p):
    """Ice/light: one thesis page seen through two big lenses side by side — the similarity
    lens (matched phrases highlighted, a source tag) and the AI-writing lens (uniform, generic
    sentences flagged) — each lens with its own three tips underneath (originality checks)."""
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(300, 700, 380, "#8FB8FF", 70)
    c.glow(800, 700, 380, "#4F8BFF", 50)
    lattice(c, False)
    head(c, p, False)
    for k, (cx, lens) in enumerate(((790, p["lenses"][0]), (290, p["lenses"][1]))):
        cy, r = 560, 205
        # handle
        a = math.radians(55 if k == 0 else 125)
        hx0, hy0 = cx + (r + 4) * math.cos(a), cy + (r + 4) * math.sin(a)
        c.line([(hx0, hy0), (hx0 + 95 * math.cos(a), hy0 + 95 * math.sin(a))], C["plum"], 34)
        c.shape("ellipse", [cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], gradient=[C["plum"], C["purple"], C["magenta"]],
                angle=45, shadow=dict(offset=(0, 16), blur=26, alpha=90, color="#0D1D4D"))
        c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], fill="#FFFFFF")
        # text lines seen through the lens
        for i in range(7):
            y = cy - 130 + i * 40
            half = math.sqrt(max(0, r * r - (y - cy) ** 2)) - 34
            x1, x0 = cx + half, cx - half + (i % 3) * 22
            if k == 0 and i in (2, 3, 5):
                c.shape("round", [x0 + 30, y - 14, x1, y + 14], fill="#FFE3A3", radius=8)
            if k == 1 and i in (1, 2, 3, 4):
                c.shape("round", [x0 + 10, y - 14, x1, y + 14], fill="#D6E6FF", radius=8)
            c.shape("round", [x0 + 30, y - 6, x1 - 10, y + 6], fill="#B9C6DA", radius=6)
        tg = font("almarai-xb", 26)
        tw_, _ = measure(lens["tag"], tg)
        c.shape("round", [cx - tw_ / 2 - 30, cy + r - 6, cx + tw_ / 2 + 30, cy + r + 50], fill=C["plum"], radius=28)
        c.text((cx, cy + r + 22), lens["tag"], tg, fill="#FFFFFF", anchor="mm")
        # card of tips
        x0c, x1c = cx - 235, cx + 235
        c.shape("round", [x0c, 845, x1c, 1135], fill="#FFFFFF", radius=26,
                shadow=dict(offset=(0, 14), blur=24, alpha=60, color="#0D1D4D"))
        c.text((x1c - 30, 870), lens["title"], font("kufi", 34), fill=C["purple"], anchor="ra")
        for i, tip in enumerate(lens["tips"]):
            yy = 950 + i * 62
            c.shape("poly", _hex(x1c - 44, yy + 2, 15), fill=C["magenta"])
            c.text((x1c - 70, yy), tip, font("almarai-xb", 27), fill=C["ink"], anchor="rm")
    footer(c, p, False)
    return c


# ------------------------------------------------------------------ 3. blueprint page (royal)
def blueprint_page(p):
    """Royal blue: a thesis page drawn as a blueprint — white page tilted slightly on the grid,
    dimension lines with arrowheads measuring its margins, callouts on the heading, body text,
    page number, table caption and reference list, each naming what the university guide sets
    (formatting to the university's guide)."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], "#14307A", C["plum"]], angle=125)
    c.glow(540, 720, 420, "#4F8BFF", 90)
    lattice(c, True)
    head(c, p, True)
    px0, py0, px1, py1 = 330, 340, 750, 1000
    c.shape("rect", [px0 + 16, py0 + 18, px1 + 16, py1 + 18], fill=(8, 18, 51, 120))
    c.shape("rect", [px0, py0, px1, py1], fill="#FFFFFF")
    m = 46
    g0, g1, g2, g3 = px0 + m, py0 + m, px1 - m, py1 - m
    c.line([(g0, g1), (g2, g1), (g2, g3), (g0, g3), (g0, g1)], "#8FB8FF", 2)
    # page content
    c.shape("round", [px0 + 120, py0 + 80, px1 - m - 10, py0 + 110], fill=C["plum"], radius=8)
    for i in range(9):
        y = py0 + 150 + i * 30
        c.shape("round", [px0 + m + 14 + (30 if i == 8 else 0), y, px1 - m - 10, y + 10], fill="#C9D2DE", radius=5)
    t0, t1, t2, t3 = px0 + m + 14, py0 + 440, px1 - m - 10, py0 + 540
    c.shape("rect", [t0, t1, t2, t3], fill="#EEF3FC")
    c.line([(t0, t1), (t2, t1), (t2, t3), (t0, t3), (t0, t1)], C["purple"], 3)
    for j in range(1, 3):
        c.line([(px0 + m + 14, py0 + 440 + j * 33), (px1 - m - 10, py0 + 440 + j * 33)], C["purple"], 2)
    c.shape("round", [px0 + 160, py0 + 552, px1 - m - 10, py0 + 564], fill="#8FB8FF", radius=5)
    c.shape("ellipse", [(px0 + px1) / 2 - 14, py1 - 38, (px0 + px1) / 2 + 14, py1 - 10], fill=C["magenta"])
    # dimension lines (margins)
    col = "#CFE6FF"
    for (a, b) in (((px0, py0 - 26), (px0 + m, py0 - 26)), ((px1 - m, py0 - 26), (px1, py0 - 26))):
        c.line([a, b], col, 3)
        for e, s_ in ((a, 1), (b, -1)):
            c.shape("poly", [e, (e[0] + 12 * s_, e[1] - 7), (e[0] + 12 * s_, e[1] + 7)], fill=col)
    # callouts: right side and left side, RTL text
    f, fs = font("kufi", 30), font("almarai-xb", 23)
    right = [(py0 + 95, px1 - m - 10, p["callouts"][0]), (py0 + 210, px1 - m - 10, p["callouts"][1]),
             (py0 + 490, px1 - m - 10, p["callouts"][2])]
    left = [(py0 + 26, px0 + m, p["callouts"][3]), (py0 + 558, px0 + 160, p["callouts"][4]),
            (py1 - 24, (px0 + px1) / 2 - 14, p["callouts"][5])]
    for y, x, (t, s_) in right:
        c.line([(x, y), (px1 + 40, y)], col, 2)
        c.shape("ellipse", [x - 7, y - 7, x + 7, y + 7], fill=col)
        c.text((W - 66, y - 30), t, f, fill="#FFFFFF", anchor="ra")
        c.text((W - 66, y + 14), s_, fs, fill=col, anchor="ra")
    for y, x, (t, s_) in left:
        c.line([(x, y), (px0 - 40, y)], col, 2)
        c.shape("ellipse", [x - 7, y - 7, x + 7, y + 7], fill=col)
        c.text((70, y - 30), t, f, fill="#FFFFFF", anchor="la")
        c.text((70, y + 14), s_, fs, fill=col, anchor="la")
    c.shape("round", [190, 1080, 890, 1144], fill="#FFFFFF", radius=32)
    c.text((540, 1112), p["line"], font("almarai-xb", 30), fill=C["plum"], anchor="mm")
    footer(c, p, True)
    return c


TEMPLATES = {"test_honeycomb": test_honeycomb, "two_lenses": two_lenses, "blueprint_page": blueprint_page}


def stories(batch):
    """WhatsApp status (1080 x 1920) in Al-Nabigha's own frame: ice ground with the lattice,
    the post on a slight tilt with a sapphire hexagon behind it, and a navy contact card under it."""
    import glob
    global H
    for src in sorted(glob.glob(os.path.join(batch, "[0-9][0-9].png"))):
        kit.H = H = 1920
        c = Canvas(C["paper"])
        c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
        lattice(c, False)
        c.shape("poly", _hex(540, 820, 560), fill="#DCE8FB")
        c.shape("poly", _hex(540, 820, 520), gradient=["#2F6BFF", "#1B3A8F"], angle=60)
        post = Image.open(src).convert("RGBA").resize((int(820 * kit.S), int(1025 * kit.S)), Image.LANCZOS)
        post = post.rotate(-2.5, resample=Image.BICUBIC, expand=True)
        c.im.alpha_composite(post, (int((W * kit.S - post.width) / 2), int(830 * kit.S - post.height / 2)))
        c.shape("round", [140, 1410, 940, 1600], fill=C["plum"], radius=30)
        c.text((540, 1450), "راسلنا على واتساب", font("kufi", 40), fill="#FFFFFF", anchor="mm")
        c.text((540, 1520), kit.CONTACT["whatsapp"], font("latin", 44), fill="#8FB8FF", anchor="mm")
        c.text((540, 1572), "alnabeghah-academy.com", font("latin", 24), fill="#CFE6FF", anchor="mm")
        dst = os.path.join(batch, "story-" + os.path.basename(src))
        c.save(dst)
        print("story", dst)
    kit.H = H = 1350


def main(batch):
    posts = json.load(open(os.path.join(batch, "content.json"), encoding="utf-8"))["posts"]
    for i, p in enumerate(posts, 1):
        TEMPLATES[p["template"]](p).save(os.path.join(batch, f"{i:02d}.png"))
        print("rendered", f"{i:02d}.png", p["template"])
    stories(batch)


if __name__ == "__main__":
    main(sys.argv[1])
