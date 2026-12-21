"""
المنهجية — «برامج الإرشاد البحثي» ad set, concept «ملف الباحث»: a research folder with four
coloured index tabs, one per programme. The cover shows the whole folder; each programme card
pulls its own tab forward and opens the page behind it. Al-Manhajiya's own frame: logo badge
top-left, headline top-right, purple + red, social footer.

    python3 engine/ads_manhajiya_programs.py posts/ads-02

Writes card-1..5.png (FB/IG carousel 1080x1350), vertical-9x16.png, x-hero-16x9.png (1600x900)
and x-card-1..4.png (1080x1080). Wording: guidance and review only, no prices or discounts.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit import C, RING, Canvas, font, measure  # noqa: E402

RED = "#E5394B"
TABS = ["#FFC21A", "#F28C28", RED, "#C2309E"]      # tab colours, right -> left (RTL)


def canvas(w, h):
    kit.W, kit.H = w, h
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["purple"]], angle=125)
    c.glow(w * 0.3, h * 0.55, min(w, h) * 0.42, RED, 70)
    c.glow(w * 0.8, h * 0.2, min(w, h) * 0.32, C["magenta"], 80)
    # brand texture to every edge: dot lattice + diagonal ribbons, one layer (Meta border guard)
    from PIL import Image, ImageDraw
    k = kit.S
    lay = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for yy in range(-w, h, 70):
        d.line([(0, (yy) * k), (w * k, (yy - w) * k)], fill=(255, 255, 255, 14), width=16 * k)
    for j in range(0, h + 30, 34):
        for i in range(0, w + 30, 34):
            x = i + (17 if (j // 34) % 2 else 0)
            edge = min(x, w - x, j, h - j)
            a = 72 if edge < 160 else 24
            d.ellipse([(x - 2.6) * k, (j - 2.6) * k, (x + 2.6) * k, (j + 2.6) * k], fill=(255, 255, 255, a))
    c.im = Image.alpha_composite(c.im, lay)
    return c


def pill(c, text, cx, cy, size=32, fill=RED, ink="#FFFFFF"):
    f = font("almarai-xb", size)
    tw, _ = measure(text, f)
    c.shape("round", [cx - tw / 2 - size, cy - size * 1.05, cx + tw / 2 + size, cy + size * 1.05], fill=fill,
            radius=size * 1.05, shadow=dict(offset=(0, 8), blur=16, alpha=80, color="#1A0623"))
    c.text((cx, cy), text, f, fill=ink, anchor="mm")


def wa(c, cx, cy, s=1.0, site=None):
    num = kit.CONTACT["whatsapp"]
    fnum, flab = font("latin", 30 * s), font("almarai-xb", 27 * s)
    nw, _ = measure(num, fnum)
    lw, _ = measure("واتساب", flab)
    pw = nw + lw + 110 * s
    x0, x1 = cx - pw / 2, cx + pw / 2
    c.shape("round", [x0, cy - 38 * s, x1, cy + 38 * s], fill=C["green"], radius=38 * s,
            shadow=dict(offset=(0, 8), blur=16, alpha=70, color="#062A14"))
    gx = x1 - 40 * s
    c.shape("ellipse", [gx - 19 * s, cy - 19 * s, gx + 19 * s, cy + 19 * s], fill="#FFFFFF")
    c.text((gx, cy + 1), "☎", font("latin", 22 * s), fill=C["green"], anchor="mm")
    c.text((gx - 32 * s, cy), "واتساب", flab, fill="#FFFFFF", anchor="rm")
    c.text((x0 + 24 * s, cy + 1), num, fnum, fill="#FFFFFF", anchor="lm")
    if site:
        c.text((cx, cy + 64 * s), site, font("latin", 25 * s), fill="#FFD45C", anchor="mm")


def folder(c, cx, cy, w, h, tabs, active=None, paper=None, flap=None, s=1.0):
    """The researcher's file. tabs: 4 short labels (right -> left). active: index pulled forward.
    paper(c, x0, y0, x1, y1): draws the visible part of the page. flap: text on the front flap."""
    x0, x1 = cx - w / 2, cx + w / 2
    top = cy - h / 2
    th = 74 * s
    tw = (w - 60 * s) / 4
    # tabs (behind the panel); the active one stands taller and brighter
    for i, lab in enumerate(tabs):
        tx1 = x1 - 24 * s - i * tw
        tx0 = tx1 - tw + 10 * s
        up = 22 * s if i == active else 0
        col = TABS[i]
        c.shape("round", [tx0, top - up, tx1, top + th + 30 * s], fill=col, radius=18 * s,
                shadow=dict(offset=(0, 6), blur=12, alpha=60, color="#1A0623"))
        f = font("almarai-xb", (26 if i == active else 23) * s)
        c.text(((tx0 + tx1) / 2, top - up + th / 2 + 2 * s), lab, f, fill=C["night"] if i < 2 else "#FFFFFF", anchor="mm")
    # back panel
    c.shape("round", [x0, top + th, x1, top + h], gradient=["#6E1B92", C["violet"], "#5A1680"], angle=90, radius=26 * s,
            shadow=dict(offset=(0, 26), blur=40, alpha=150, color="#12031A"))
    # page
    py0 = top + th + 22 * s
    fy = top + h * 0.56
    c.shape("round", [x0 + 34 * s, py0, x1 - 34 * s, top + h - 20 * s], fill="#FFFFFF", radius=14 * s)
    c.shape("rect", [x1 - 70 * s, py0, x1 - 66 * s, fy], fill=(232, 69, 126, 120))     # red margin rule
    if active is not None:
        c.shape("rect", [x0 + 34 * s, py0, x1 - 34 * s, py0 + 10 * s], fill=TABS[active])
    if paper:
        paper(c, x0 + 60 * s, py0 + 20 * s, x1 - 90 * s, fy)
    # front flap, slightly lower at the right like a real folder
    c.shape("poly", [(x0, fy + 20 * s), (x1, fy), (x1, top + h), (x0, top + h)],
            gradient=[RED, C["magenta"], C["purple"]], angle=0, shadow=dict(offset=(0, -6), blur=14, alpha=70, color="#12031A"))
    c.shape("poly", [(x0, fy + 20 * s), (x1, fy), (x1, fy + 6 * s), (x0, fy + 26 * s)], fill=(255, 255, 255, 120))
    if flap:
        c.text((cx, (fy + top + h) / 2 + 8 * s), flap, font("kufi", 40 * s, 900), fill="#FFFFFF", anchor="mm")


def paper_list(p, s=1.0):
    def fn(c, x0, y0, x1, y1):
        n = len(p["programs"])
        step = min(64 * s, (y1 - y0 - 10 * s) / n)
        for i, pr in enumerate(p["programs"]):
            y = y0 + 24 * s + i * step
            c.shape("ellipse", [x1 - 34 * s, y - 15 * s, x1 - 4 * s, y + 15 * s], fill=TABS[i])
            c.text((x1 - 19 * s, y + 1), str(i + 1), font("latin", 17 * s), fill=C["night"] if i < 2 else "#FFFFFF", anchor="mm")
            c.text((x1 - 50 * s, y), pr["name"], font("kufi", 30 * s, 800), fill=C["ink"], anchor="rm")
    return fn


def paper_program(pr, i, s=1.0):
    def fn(c, x0, y0, x1, y1):
        c.text((x1, y0 + 6 * s), pr["t1"] + " " + pr["t2"], font("kufi", 33 * s, 900), fill=C["plum"], anchor="ra")
        step = min(60 * s, (y1 - y0 - 80 * s) / 3)
        for j, pt in enumerate(pr["points"]):
            y = y0 + 92 * s + j * step
            c.line([(x1 - 30 * s, y), (x1 - 20 * s, y + 10 * s), (x1 - 2 * s, y - 12 * s)], C["green"], 6 * s)
            c.text((x1 - 44 * s, y), pt, font("almarai-xb", 28 * s), fill=C["ink"], anchor="rm")
        # reviewer's red underline under the first point
        tw, _ = measure(pr["points"][0], font("almarai-xb", 28 * s))
        c.line([(x1 - 44 * s - tw, y0 + 92 * s + 24 * s), (x1 - 44 * s, y0 + 92 * s + 20 * s)], RED, 4 * s)
    return fn


def head(c, p, t1, t2, size=72):
    c.logo(150, 112, 150)
    c.text((kit.W - 66, 34), t1, font("almarai-xb", 32), fill="#FFD45C", anchor="ra")
    c.text((kit.W - 66, 84), t2[0], font("kufi", size, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=80, color="#000000"))
    c.text((kit.W - 66, 84 + size * 1.4), t2[1], font("kufi", size, 900), gradient=list(reversed(kit.WARM)), angle=0, anchor="ra")


def card_cover(p):
    c = canvas(1080, 1350)
    head(c, p, p["series_tag"], p["cover"])
    folder(c, 540, 760, 900, 640, p["tabs"], paper=paper_list(p), flap=p["flap"])
    pill(c, p["free"], 540, 1140)
    c.footer(y=1262, dark=True, cta=p["footer_cta"])
    return c


def card_program(p, i):
    pr = p["programs"][i]
    c = canvas(1080, 1350)
    head(c, p, f'{p["series_tag"]} · {i + 1} من 4', [pr["t1"], pr["t2"]], size=66)
    folder(c, 540, 760, 900, 640, p["tabs"], active=i, paper=paper_program(pr, i), flap=p["free"])
    c.footer(y=1262, dark=True, cta=p["footer_cta"])
    return c


def vertical(p):
    c = canvas(1080, 1920)
    for k, rr in enumerate((120, 210, 300, 390)):
        c.ring(540, 1730, rr, 10, angle=40 + k * 20)
    c.logo(150, 360, 120)
    c.text((1014, 290), p["series_tag"], font("almarai-xb", 30), fill="#FFD45C", anchor="ra")
    c.text((1014, 340), p["cover"][0], font("kufi", 60, 900), fill="#FFFFFF", anchor="ra")
    c.text((1014, 430), p["cover"][1], font("kufi", 64, 900), gradient=list(reversed(kit.WARM)), angle=0, anchor="ra")
    folder(c, 540, 830, 900, 560, p["tabs"], paper=paper_list(p), flap=p["flap"], s=0.95)
    pill(c, p["free"], 540, 1150, size=30)
    wa(c, 540, 1220, s=0.85)
    return c


def x_hero(p):
    c = canvas(1600, 900)
    c.logo(150, 108, 140)
    folder(c, 480, 540, 780, 560, p["tabs"], paper=paper_quote(p), flap="almanhajiya.com", s=0.92)
    xr = 1540
    c.text((xr, 50), p["series_tag"], font("almarai-xb", 30), fill="#FFD45C", anchor="ra")
    c.text((xr, 96), p["cover"][0], font("kufi", 62, 900), fill="#FFFFFF", anchor="ra")
    c.text((xr, 184), p["cover"][1], font("kufi", 66, 900), gradient=list(reversed(kit.WARM)), angle=0, anchor="ra")
    for i, pr in enumerate(p["programs"]):
        y = 350 + i * 76
        c.shape("round", [960, y - 30, xr, y + 30], fill=(255, 255, 255, 26), radius=30)
        c.shape("round", [xr - 64, y - 24, xr - 8, y + 24], fill=TABS[i], radius=24)
        c.text((xr - 36, y + 1), str(i + 1), font("latin", 24), fill=C["night"] if i < 2 else "#FFFFFF", anchor="mm")
        c.text((xr - 84, y), pr["name"].replace("برنامج ", "").replace(" البحث (Proposal)", " البحث"), font("kufi", 30, 800),
               fill="#FFFFFF", anchor="rm")
    pill(c, p["free"], 1250, 690, size=28)
    wa(c, 1250, 780, s=0.9)
    return c


def paper_quote(p):
    def fn(c, x0, y0, x1, y1):
        c.text((x1, y0 + 10), p["quote"][0], font("kufi", 34, 900), fill=C["plum"], anchor="ra")
        c.text((x1, y0 + 70), p["quote"][1], font("kufi", 34, 900), fill=RED, anchor="ra")
    return fn


def x_card(p, i):
    pr = p["programs"][i]
    c = canvas(1080, 1080)
    head(c, p, f'{p["series_tag"]} · {i + 1} من 4', [pr["t1"], pr["t2"]], size=56)
    folder(c, 540, 610, 880, 540, p["tabs"], active=i, paper=paper_program(pr, i, s=0.9), flap=p["free"], s=0.9)
    wa(c, 540, 960, s=0.85, site="almanhajiya.com")
    return c


def main(out):
    p = json.load(open(os.path.join(out, "ads.json"), encoding="utf-8"))
    card_cover(p).save(os.path.join(out, "card-1.png"))
    for i in range(4):
        card_program(p, i).save(os.path.join(out, f"card-{i + 2}.png"))
        x_card(p, i).save(os.path.join(out, f"x-card-{i + 1}.png"))
    vertical(p).save(os.path.join(out, "vertical-9x16.png"))
    x_hero(p).save(os.path.join(out, "x-hero-16x9.png"))
    print("rendered", out)


if __name__ == "__main__":
    main(sys.argv[1])
