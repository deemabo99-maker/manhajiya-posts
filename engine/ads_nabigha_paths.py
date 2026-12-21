"""
المؤسسة النابغة — «مسارات الإرشاد البحثي» ad set, concept «الجوهرة»: the hexagonal cut gem of
the Nabigha logo, split into four facets, one research path each, with the silver cube at its
heart. The cover shows the whole gem; each path card is a light page with a navy side panel
holding a huge outlined path number and the gem with that facet lit, and the path's steps as a
vertical timeline. Al-Nabigha's own frame: centred title, white bottom band with the full
original logo. Nothing here is shared with المنهجية's «ملف الباحث» set.

    python3 engine/ads_nabigha_paths.py nabigha/posts/ads-01

Writes card-1..5.png (FB/IG carousel 1080x1350), vertical-9x16.png, x-hero-16x9.png (1600x900)
and x-card-1..4.png (1080x1080). Wording: guidance and review only, no prices, no offers.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nabigha_posts as N  # noqa: E402  (re-skins kit for Al-Nabigha on import)
import kit  # noqa: E402
from kit import C, Canvas, font, measure  # noqa: E402
from PIL import Image  # noqa: E402

FACETS = [["#5AA8FF", "#2F6BFF"], ["#2F6BFF", "#1B3A8F"], ["#1B3A8F", "#12286A"], ["#4F8BFF", "#163080"]]
SAPH = "#2F6BFF"


def canvas(w, h, dark):
    kit.W, kit.H = w, h
    N.W, N.H = w, h
    c = Canvas(C["night"] if dark else C["paper"])
    if dark:
        c.gradient_bg([C["night"], C["plum"], "#12286A"], angle=115)
        c.glow(w * 0.35, h * 0.45, min(w, h) * 0.45, SAPH, 110)
    else:
        c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
        c.glow(w * 0.3, h * 0.4, min(w, h) * 0.4, "#8FB8FF", 60)
    N.lattice(c, dark)
    return c


def facet_polys(cx, cy, R):
    h = R * math.sqrt(3) / 2
    # flat-top hexagon split by the vertical and horizontal axes; order = right-top, left-top,
    # left-bottom, right-bottom (paths 1..4, read right to left, top to bottom)
    return [[(cx, cy), (cx, cy - h), (cx + R / 2, cy - h), (cx + R, cy)],
            [(cx, cy), (cx - R, cy), (cx - R / 2, cy - h), (cx, cy - h)],
            [(cx, cy), (cx, cy + h), (cx - R / 2, cy + h), (cx - R, cy)],
            [(cx, cy), (cx + R, cy), (cx + R / 2, cy + h), (cx, cy + h)]]


def cube(c, cx, cy, r):
    """The silver cube at the heart of the logo (isometric)."""
    pts = [(cx + r * math.cos(math.radians(60 * q - 90)), cy + r * math.sin(math.radians(60 * q - 90))) for q in range(6)]
    top = [pts[0], pts[1], (cx, cy), pts[5]]
    right = [pts[1], pts[2], pts[3], (cx, cy)]
    left = [pts[5], (cx, cy), pts[3], pts[4]]
    c.shape("poly", top, gradient=["#FFFFFF", "#D7DEE8"], angle=90)
    c.shape("poly", right, gradient=["#B8C2D0", "#8A96A8"], angle=90)
    c.shape("poly", left, gradient=["#E4E9F0", "#AEB8C6"], angle=90)


def gem(c, cx, cy, R, lit=None, labels=None, s=1.0):
    h = R * math.sqrt(3) / 2
    outer = [(cx + (R + 26 * s) * math.cos(math.radians(60 * q)), cy + (R + 26 * s) * math.sin(math.radians(60 * q))) for q in range(6)]
    c.shape("poly", outer, gradient=["#E4E9F0", "#8A96A8", "#C9D2DE"], angle=45,
            shadow=dict(offset=(0, 24), blur=40, alpha=150, color="#000000"))
    for i, poly in enumerate(facet_polys(cx, cy, R)):
        g = FACETS[i]
        if lit is not None and i != lit:
            g = ["#2A3B66", "#1A2850"]
        if lit == i:
            g = ["#9FD8FF", "#2F6BFF"]
        c.shape("poly", poly, gradient=g, angle=60 + i * 30)
    # facet seams
    c.line([(cx, cy - h), (cx, cy + h)], "#FFFFFF", 6 * s)
    c.line([(cx - R, cy), (cx + R, cy)], "#FFFFFF", 6 * s)
    cube(c, cx, cy, R * 0.2)
    if labels:
        cent = [(cx + R * 0.48, cy - h * 0.5), (cx - R * 0.48, cy - h * 0.5), (cx - R * 0.48, cy + h * 0.5), (cx + R * 0.48, cy + h * 0.5)]
        for i, ((x, y), lab) in enumerate(zip(cent, labels)):
            dy = -16 * s if i < 2 else 16 * s
            c.text((x, y + dy - 30 * s), f"0{i + 1}", font("latin", 26 * s), fill="#CFE6FF", anchor="mm")
            for j, ln in enumerate(lab.split("\n")):
                c.text((x, y + dy + 8 * s + j * 36 * s), ln, font("kufi", 30 * s), fill="#FFFFFF", anchor="mm")


def ctitle(c, t1, t2, y=36, s1=70, s2=78, dark=True):
    c.text((kit.W / 2, y), t1, font("kufi", s1), fill="#FFFFFF" if dark else C["plum"], anchor="ma")
    c.text((kit.W / 2, y + s1 * 1.35), t2, font("kufi", s2), gradient=N.SKY if dark else [C["purple"], SAPH, "#5AA8FF"],
           angle=0, anchor="ma")


def logo_full(c, cx, cy, w):
    lg = Image.open(kit.LOGO).convert("RGBA")
    h = w * lg.height / lg.width
    c.shape("round", [cx - w / 2 - 22, cy - h / 2 - 18, cx + w / 2 + 22, cy + h / 2 + 18], fill="#FFFFFF", radius=26,
            shadow=dict(offset=(0, 10), blur=22, alpha=90, color="#000000"))
    lg = lg.resize((int(w * kit.S), int(h * kit.S)), Image.LANCZOS)
    c.im.alpha_composite(lg, (int((cx - w / 2) * kit.S), int((cy - h / 2) * kit.S)))


def wa_line(c, cx, cy, dark=True, s=1.0, site=True):
    num = kit.CONTACT["whatsapp"]
    fnum = font("latin", 34 * s)
    nw, _ = measure(num, fnum)
    w = nw + 210 * s
    x0, x1 = cx - w / 2, cx + w / 2
    c.shape("rect", [x0, cy - 36 * s, x1, cy + 36 * s], fill="#FFFFFF" if dark else C["plum"])
    c.shape("rect", [x0, cy - 36 * s, x0 + 10 * s, cy + 36 * s], fill=C["green"])
    ink = C["plum"] if dark else "#FFFFFF"
    c.shape("poly", N._hex(x1 - 40 * s, cy, 22 * s), fill=C["green"])
    c.text((x1 - 40 * s, cy + 1), "☎", font("latin", 22 * s), fill="#FFFFFF", anchor="mm")
    c.text((x1 - 72 * s, cy), "واتساب", font("almarai-xb", 27 * s), fill=C["green"] if dark else "#9FE3B8", anchor="rm")
    c.text((x0 + 26 * s, cy + 1), num, fnum, fill=ink, anchor="lm")
    if site:
        c.text((cx, cy + 62 * s), "alnabeghah-academy.com", font("latin", 25 * s), fill="#8FB8FF" if dark else SAPH, anchor="mm")


def card_cover(p):
    c = canvas(1080, 1350, True)
    ctitle(c, p["cover"][0], p["cover"][1])
    c.text((540, 250), p["audience"], font("almarai-xb", 30), fill="#CFE6FF", anchor="mm")
    gem(c, 540, 680, 360, labels=[q["facet"] for q in p["paths"]])
    c.text((540, 1088), p["line"], font("almarai-xb", 32), fill="#FFFFFF", anchor="mm")
    N.footer(c, dict(cta=p["cta"]))
    return c


def path_panel(c, p, i, x0, y0, x1, y1, s=1.0):
    c.shape("rect", [x0, y0, x1, y1], gradient=[C["night"], C["plum"], "#14307A"], angle=100)
    cx = (x0 + x1) / 2
    num = f"0{i + 1}"
    c.text((cx, y0 + 40 * s), p["path_word"], font("almarai-xb", 30 * s), fill="#8FB8FF", anchor="ma")
    c.text((cx, y0 + 80 * s), num, font("latin", 170 * s), fill="#0E1F55", anchor="ma", stroke=4 * s, stroke_fill="#8FB8FF")
    gem(c, cx, y0 + 560 * s, 150 * s, lit=i, s=0.5 * s)
    for k in range(3):
        c.shape("poly", N._hex(cx, y1 - 170 * s + k * 0 , (120 - k * 34) * s), fill=["#132A66", "#173278", "#1B3A8F"][k])


def path_body(c, p, i, xr, y, s=1.0, dark=False):
    q = p["paths"][i]
    ink = "#FFFFFF" if dark else C["plum"]
    c.text((xr, y), f'{p["path_word"]} {i + 1} من 4', font("almarai-xb", 28 * s), fill=SAPH, anchor="ra")
    c.text((xr, y + 46 * s), q["t1"], font("kufi", 64 * s), fill=ink, anchor="ra")
    c.text((xr, y + 138 * s), q["t2"], font("kufi", 64 * s), gradient=[C["purple"], SAPH, "#5AA8FF"], angle=0, anchor="ra")
    ty = y + 330 * s
    step = 175 * s
    c.line([(xr - 16 * s, ty), (xr - 16 * s, ty + step * (len(q["steps"]) - 1))], "#8FB8FF", 4 * s)
    for j, st in enumerate(q["steps"]):
        yy = ty + j * step
        c.shape("round", [xr - 600 * s, yy - 50 * s, xr - 40 * s, yy + 70 * s], fill="#FFFFFF", radius=18 * s,
                shadow=dict(offset=(0, 10), blur=18, alpha=40, color="#0D1D4D"))
        c.shape("poly", N._hex(xr - 16 * s, yy, 22 * s), fill=SAPH if j else "#1FAF5A")
        c.text((xr - 70 * s, yy - 30 * s), st[0], font("kufi", 36 * s), fill=ink, anchor="ra")
        c.text((xr - 70 * s, yy + 22 * s), st[1], font("almarai-bold", 28 * s), fill=C["muted"], anchor="ra")


def card_path(p, i):
    c = canvas(1080, 1350, False)
    path_panel(c, p, i, 0, 0, 380, 1178)
    path_body(c, p, i, 1014, 70)
    c.text((1014, 1095), p["paths"][i]["note"], font("almarai-xb", 30), fill=SAPH, anchor="ra")
    N.footer(c, dict(cta=p["cta"]))
    return c


def vertical(p):
    c = canvas(1080, 1920, False)
    for k, r in enumerate((520, 430, 340)):
        c.shape("poly", N._hex(540, 1700, r), fill=["#E3ECFA", "#D3E2F8", "#C3D8F6"][k])
    logo_full(c, 540, 380, 150)
    c.text((540, 500), p["cover"][0], font("kufi", 56), fill=C["plum"], anchor="ma")
    c.text((540, 578), p["cover"][1], font("kufi", 62), gradient=[C["purple"], SAPH, "#5AA8FF"], angle=0, anchor="ma")
    gem(c, 540, 900, 255, labels=[q["facet"] for q in p["paths"]], s=0.78)
    wa_line(c, 540, 1190, dark=False, s=0.95, site=False)
    return c


def x_hero(p):
    c = canvas(1600, 900, True)
    gem(c, 430, 470, 300, labels=[q["facet"] for q in p["paths"]], s=0.9)
    xr = 1540
    c.text((xr, 60), p["cover"][0], font("kufi", 60), fill="#FFFFFF", anchor="ra")
    c.text((xr, 142), p["cover"][1], font("kufi", 66), gradient=N.SKY, angle=0, anchor="ra")
    c.text((xr, 250), p["audience"], font("almarai-xb", 28), fill="#CFE6FF", anchor="ra")
    for i, q in enumerate(p["paths"]):
        y = 340 + i * 74
        c.shape("poly", N._hex(xr - 26, y, 24), gradient=FACETS[i], angle=60)
        c.text((xr - 26, y + 1), str(i + 1), font("latin", 22), fill="#FFFFFF", anchor="mm")
        c.text((xr - 66, y), q["name"], font("kufi", 30), fill="#FFFFFF", anchor="rm")
    c.text((xr, 650), p["line"], font("almarai-xb", 28), fill="#8FB8FF", anchor="ra")
    wa_line(c, 1130, 760, dark=True, s=0.9)
    logo_full(c, 1468, 770, 100)
    return c


def x_card(p, i):
    c = canvas(1080, 1080, False)
    path_panel(c, p, i, 0, 0, 360, 1080, s=0.92)
    logo_full(c, 180, 900, 150)
    path_body(c, p, i, 1014, 40, s=0.82)
    wa_line(c, 720, 960, dark=False, s=0.85)
    return c


def main(out):
    p = json.load(open(os.path.join(out, "ads.json"), encoding="utf-8"))
    card_cover(p).save(os.path.join(out, "card-1.png"))
    for i in range(4):
        card_path(p, i).save(os.path.join(out, f"card-{i + 2}.png"))
        x_card(p, i).save(os.path.join(out, f"x-card-{i + 1}.png"))
    vertical(p).save(os.path.join(out, "vertical-9x16.png"))
    x_hero(p).save(os.path.join(out, "x-hero-16x9.png"))
    print("rendered", out)


if __name__ == "__main__":
    main(sys.argv[1])
