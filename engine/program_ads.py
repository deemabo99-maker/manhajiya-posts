"""
Ad set «برامج الإرشاد البحثي» for one brand: a 5-card carousel (1080 x 1350) and a
vertical 1080 x 1920 version for Stories / Reels placements.

    python3 engine/program_ads.py manhajiya posts/ads-02
    python3 engine/program_ads.py nabigha  nabigha/posts/ads-01

Reads <dir>/ads.json. Meta wording rule (brand/BRAND.md): guidance, review and training
only — never writing or preparing the work, no prices, no discounts, no guarantees.
Every word sits inside Meta's unified safe zone on the 9:16 (y 270-1248, 65 px sides).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

BRAND = sys.argv[1] if len(sys.argv) > 1 else "manhajiya"
if BRAND == "nabigha":
    from brands import NABIGHA  # noqa: E402
    kit.C.update(NABIGHA["palette"])
    kit.RING[:] = NABIGHA["ring"]
    kit.WARM[:] = NABIGHA["warm"]
    kit.FONT_FILES.update(NABIGHA["fonts"])
    kit.font.cache_clear()
    kit.LOGO = NABIGHA["logo"]
    kit.CONTACT.update(NABIGHA["contact"])
    ACC = ["#8FB8FF", "#4F8BFF", "#2F6BFF"]          # light accents on navy
    BG = ["#081233", "#0D1D4D", "#12286A"]
    HOT = "#5AA8FF"
    WFONT = "kufi"
else:
    ACC = ["#FFC21A", "#F28C28", "#E8457E"]
    BG = ["#24092F", "#4B1A5E", "#7B1FA2"]
    HOT = "#E5394B"                                  # the brand's red accent
    WFONT = "kufi"

from PIL import Image, ImageDraw  # noqa: E402
from kit import C, Canvas, font, measure  # noqa: E402


def _kfont(sz):
    return font("kufi", sz, 900) if BRAND != "nabigha" else font("kufi", sz)


def texture(c, H):
    """Full-bleed brand texture, strongest at the edges (Meta border guard)."""
    import numpy as np
    k = kit.S
    W = kit.W
    lay = Image.new("L", (W * k, H * k), 0)
    d = ImageDraw.Draw(lay)
    if BRAND == "nabigha":
        step = 64 * k
        t60 = math.tan(math.radians(60))
        for x in range(-H * k, W * k + H * k, step):
            d.line([(x, 0), (x + H * k / t60, H * k)], fill=120, width=2 * k)
            d.line([(x, 0), (x - H * k / t60, H * k)], fill=120, width=2 * k)
    else:
        for j in range(0, H * k + 30 * k, 30 * k):
            for i in range(0, W * k + 30 * k, 30 * k):
                cx = i + (15 * k if (j // (30 * k)) % 2 else 0)
                d.ellipse([cx - 3 * k, j - 3 * k, cx + 3 * k, j + 3 * k], fill=255)
        for yy in range(-W * k, H * k, 64 * k):
            d.line([(0, yy), (W * k, yy - W * k)], fill=50, width=14 * k)
    a = np.asarray(lay, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:H * k, 0:W * k].astype(np.float32)
    edge = np.minimum.reduce([xx, W * k - 1 - xx, yy, H * k - 1 - yy]) / k
    a *= 0.25 + 0.75 * np.clip(1 - edge / 240.0, 0, 1)
    base = np.asarray(c.im.convert("RGB"), dtype=np.float32)
    m = (a * 0.30)[..., None]
    out = base * (1 - m) + np.array((225, 232, 255), dtype=np.float32) * m
    c.im = Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")


# ------------------------------------------------------------------ icons (drawn, no clip-art)
def icon(c, kind, cx, cy, r):
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=ACC[::-1] + [ACC[0]], angle=45,
            shadow=dict(offset=(0, 14), blur=24, alpha=120, color="#000000"))
    c.shape("ellipse", [cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12], fill=BG[1])
    w = r * 0.9
    if kind == "proposal":       # a page with a target on it
        c.shape("round", [cx - w * 0.5, cy - w * 0.62, cx + w * 0.5, cy + w * 0.62], fill="#FFFFFF", radius=10)
        for i in range(3):
            c.shape("round", [cx - w * 0.34, cy - w * 0.4 + i * w * 0.2, cx + w * 0.34, cy - w * 0.32 + i * w * 0.2],
                    fill="#C9C2D6", radius=4)
        for rr, col in ((w * 0.26, HOT), (w * 0.17, "#FFFFFF"), (w * 0.08, HOT)):
            c.shape("ellipse", [cx - rr, cy + w * 0.3 - rr, cx + rr, cy + w * 0.3 + rr], fill=col)
    elif kind == "theory":       # three books leaning
        cols = ["#FFFFFF", ACC[0], HOT]
        for i in range(3):
            x0 = cx - w * 0.55 + i * w * 0.36
            c.shape("round", [x0, cy - w * 0.55 + i * 8, x0 + w * 0.3, cy + w * 0.6], fill=cols[i], radius=6)
            c.shape("rect", [x0 + 6, cy - w * 0.3 + i * 8, x0 + w * 0.3 - 6, cy - w * 0.22 + i * 8], fill=BG[1])
    elif kind == "analysis":     # bars + trend line
        hs = [0.4, 0.65, 0.5, 0.95]
        for i, h in enumerate(hs):
            x0 = cx - w * 0.6 + i * w * 0.32
            c.shape("round", [x0, cy + w * 0.6 - h * w * 1.1, x0 + w * 0.22, cy + w * 0.6], fill="#FFFFFF" if i < 3 else HOT, radius=5)
        c.line([(cx - w * 0.55, cy + w * 0.05), (cx - w * 0.1, cy - w * 0.2), (cx + w * 0.15, cy - w * 0.05),
                (cx + w * 0.6, cy - w * 0.55)], ACC[0], 8)
    else:                        # full journey: a path with a flag
        pts = [(cx - w * 0.6, cy + w * 0.55), (cx - w * 0.2, cy + w * 0.2), (cx + w * 0.05, cy + w * 0.45), (cx + w * 0.4, cy - w * 0.1)]
        c.line(pts, "#FFFFFF", 9)
        for p in pts[:-1]:
            c.shape("ellipse", [p[0] - 10, p[1] - 10, p[0] + 10, p[1] + 10], fill=ACC[0])
        fx, fy = pts[-1]
        c.line([(fx, fy), (fx, fy - w * 0.6)], "#FFFFFF", 7)
        c.shape("poly", [(fx, fy - w * 0.6), (fx + w * 0.42, fy - w * 0.48), (fx, fy - w * 0.34)], fill=HOT)


def logo_and_name(c, p, y=112):
    c.logo(150, y, 130 if BRAND == "nabigha" else 150)


def contact(c, p, y, site=True):
    """WhatsApp pill + website line, centred."""
    num = kit.CONTACT["whatsapp"]
    fnum, flab = font("latin", 30), font("almarai-xb", 28)
    nw, _ = measure(num, fnum)
    lw, _ = measure("واتساب", flab)
    pw = nw + lw + 110
    W = kit.W
    x0, x1 = W / 2 - pw / 2, W / 2 + pw / 2
    c.shape("round", [x0, y - 38, x1, y + 38], fill=C["green"], radius=38,
            shadow=dict(offset=(0, 8), blur=16, alpha=70, color="#062A14"))
    gx = x1 - 40
    c.shape("ellipse", [gx - 19, y - 19, gx + 19, y + 19], fill="#FFFFFF")
    c.text((gx, y + 1), "☎", font("latin", 22), fill=C["green"], anchor="mm")
    c.text((gx - 32, y), "واتساب", flab, fill="#FFFFFF", anchor="rm")
    c.text((x0 + 24, y + 1), num, fnum, fill="#FFFFFF", anchor="lm")
    if site:
        c.text((W / 2, y + 66), p["site"], font("latin", 26), fill=ACC[0], anchor="mm")


def free_tag(c, p, y):
    f = font("almarai-xb", 34)
    tw, _ = measure(p["free"], f)
    W = kit.W
    c.shape("round", [W / 2 - tw / 2 - 36, y - 34, W / 2 + tw / 2 + 36, y + 34], fill=HOT, radius=34)
    c.text((W / 2, y), p["free"], f, fill="#FFFFFF", anchor="mm")


def base(H):
    kit.H = H
    c = Canvas(BG[0])
    c.gradient_bg(BG, angle=120)
    c.glow(540, H * 0.45, 460, ACC[2], 90)
    c.glow(150, H * 0.85, 300, HOT, 50)
    texture(c, H)
    return c


# ------------------------------------------------------------------ cover: «اختر مرحلتك»
def cover(p, H=1350, top=None, dy=125, gap=290, line=True, r=78):
    c = base(H)
    W = kit.W
    t = top if top is not None else 40
    if top is None:
        logo_and_name(c, p)
    c.text((W - 66, t), p["cover_t1"], _kfont(58), fill="#FFFFFF", anchor="ra")
    c.text((W - 66, t + 92), p["cover_t2"], _kfont(96), gradient=ACC, angle=0, anchor="ra")
    # a rising path of four stage stations (bottom right -> top left), RTL journey
    y0 = t + gap
    stations = [(860, y0 + 3 * dy), (640, y0 + 2 * dy), (420, y0 + dy), (200, y0)]
    c.line(stations, "#FFFFFF", 6)
    for i, ((x, y), prog) in enumerate(zip(stations, p["programs"])):
        icon(c, prog["icon"], x, y, r)
        c.shape("ellipse", [x + r * 0.5, y - r - 10, x + r * 0.5 + 48, y - r + 38], fill=HOT)
        c.text((x + r * 0.5 + 24, y - r + 14), str(i + 1), font("latin", 26), fill="#FFFFFF", anchor="mm")
        lines = prog["short"].split("\n")
        for j, ln in enumerate(lines):
            c.text((x, y + r + 34 + j * 40), ln, font("almarai-xb", 31), fill="#FFFFFF", anchor="mm")
    if line:
        c.text((W / 2, y0 + 3 * dy + r + 150), p["cover_line"], font("almarai-xb", 34), fill="#FFFFFF", anchor="mm")
    return c, y0 + 680


def program_card(p, i):
    pr = p["programs"][i]
    c = base(1350)
    W = kit.W
    logo_and_name(c, p)
    c.text((W - 66, 44), p["series"], font("almarai-xb", 30), fill=ACC[0], anchor="ra")
    c.text((W - 66, 96), pr["t1"], _kfont(70), fill="#FFFFFF", anchor="ra")
    c.text((W - 66, 196), pr["t2"], _kfont(70), gradient=ACC, angle=0, anchor="ra")
    icon(c, pr["icon"], 540, 470, 120)
    c.shape("ellipse", [540 + 70, 470 - 130, 540 + 130, 470 - 70], fill=HOT)
    c.text((540 + 100, 470 - 100), str(i + 1), font("latin", 30), fill="#FFFFFF", anchor="mm")
    # card of what you get
    x0, x1, y0 = 110, 970, 650
    n = len(pr["points"])
    y1 = y0 + 70 + n * 78
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=30,
            shadow=dict(offset=(0, 18), blur=30, alpha=120, color="#000000"))
    for j, pt in enumerate(pr["points"]):
        yy = y0 + 70 + j * 78
        c.shape("ellipse", [x1 - 74, yy - 22, x1 - 30, yy + 22], fill=HOT if j == 0 else ACC[2])
        c.text((x1 - 52, yy + 1), "✓", font("latin", 24), fill="#FFFFFF", anchor="mm")
        c.text((x1 - 92, yy), pt, font("almarai-xb", 31), fill=C["ink"], anchor="rm")
    free_tag(c, p, y1 + 80)
    contact(c, p, 1215)
    return c


def vertical(p):
    """9:16 for Stories / Reels: the cover idea, all words inside y 270-1248."""
    kit.H = 1920
    c, yb = cover(p, H=1920, top=300, dy=110, gap=290, line=False, r=74)
    c.logo(150, 372, 110 if BRAND == "nabigha" else 120)
    free_tag(c, p, 1112)
    contact(c, p, 1196, site=False)
    # imagery in the bottom 35 % (no words there): echo rings of the brand accent
    for k, (rr, a) in enumerate(((110, 90), (200, 70), (290, 50), (380, 34))):
        c.ring(540, 1740, rr, 10, stops=ACC + [ACC[0]], angle=40 + k * 20)
    return c


def main(out):
    p = json.load(open(os.path.join(out, "ads.json"), encoding="utf-8"))
    kit.H = 1350
    c, yb = cover(p)
    free_tag(c, p, 1105)
    contact(c, p, 1215)
    c.save(os.path.join(out, "card-1.png"))
    for i in range(4):
        program_card(p, i).save(os.path.join(out, f"card-{i + 2}.png"))
    vertical(p).save(os.path.join(out, "vertical-9x16.png"))
    print("rendered", out)


if __name__ == "__main__":
    main(sys.argv[2])
