"""
Post layouts for أكاديمية العلماء العرب للاستشارات والتدريب.

Visual language: ivory paper, deep emerald, gold foil, the emblem's ribbon red,
eight-point-star (girih) ornaments, arches and classical Arabic calligraphy -
deliberately nothing like the purple/neon look of المنهجية.
Each template takes a content dict and returns a finished Canvas.
"""
import math

from PIL import Image, ImageDraw

from kit import (C, GOLD, GOLD_SOFT, GREEN, W, H, Canvas, font, linear_gradient, measure, rgb)


def gold_text(c, xy, txt, f, anchor="ra", shadow=True, dark=False):
    """Gold-foil text. dark=True uses a deeper foil that reads on ivory backgrounds."""
    stops = (["#6E500F", "#B48A22", "#D9B54F", "#A27C1C", "#6E500F"] if dark
             else ["#9C7A22", "#E9CF7A", "#F7E7B4", "#C8A02E", "#8C6A1F"])
    sh = None
    if shadow:
        sh = (dict(offset=(0, 5), blur=8, alpha=55, color="#5A4310") if dark
              else dict(offset=(0, 6), blur=12, alpha=110, color="#04140C"))
    c.text(xy, txt, f, gradient=stops, angle=90, anchor=anchor, shadow=sh)


def bullet_row(c, x_right, y, text, f, color, gap=48):
    c.diamond(x_right - 12, y, 12, gradient=GOLD_SOFT)
    c.diamond(x_right - 12, y, 4, fill=C["deep"])
    c.text((x_right - gap, y), text, f, fill=color, anchor="rm")


def arch_path(x0, y0, x1, y1, steps=48):
    """Pointed (mihrab) arch outline as a polygon: straight sides, two curves meeting at a tip."""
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


# ------------------------------------------------------------------ 1 arch hero
def arch_hero(p):
    c = Canvas(C["deep"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=26, cell=170)
    c.glow(540, 520, 420, C["jade"], 70)
    c.lockup(W - 70, 110, size=104, dark=True)

    ax0, ay0, ax1, ay1 = 120, 210, 960, 1110
    arch = arch_path(ax0, ay0, ax1, ay1)
    outer = arch_path(ax0 - 14, ay0 - 14, ax1 + 14, ay1)
    c.shape("poly", outer, gradient=GOLD, angle=20,
            shadow=dict(offset=(0, 18), blur=30, alpha=120, color="#000000"))
    c.shape("poly", arch, gradient=[C["ivory"], C["cream"], C["sand"]], angle=90)
    c.girih(alpha=30, cell=120, box=(ax0, ay0 + 160, ax1, ay1), color=C["gold"])
    c.star8(540, ay0 + 120, 30, gradient=GOLD_SOFT)
    c.star8(540, ay0 + 120, 11, fill=C["emerald"])

    c.text((540, 410), p["kicker"], font("messiri", 34, 700), fill=C["red"], anchor="mm")
    c.text((540, 500), p["title1"], font("ruqaa", 80), fill=C["forest"], anchor="mm",
           shadow=dict(offset=(0, 4), blur=6, alpha=40, color="#0B2E1E"))
    gold_text(c, (540, 610), p["title2"], font("ruqaa", 72), anchor="mm", shadow=False, dark=True)
    c.divider(540, 700, 520)
    y = 765
    for t in p["bullets"]:
        bullet_row(c, 820, y, t, font("messiri", 36, 600), C["ink"])
        y += 66
    c.footer(dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 2 big stats
def laurel(c, cx, cy, r, side, n=13, start=-64, end=62):
    """One laurel branch along the side of a circle. side=-1 left, 1 right.
    Angles in degrees measured from the bottom of the circle going up the side."""
    pts_stem = []
    for i in range(n):
        t = i / (n - 1)
        deg = start + (end - start) * t
        a = math.radians(deg)
        x = cx + side * r * math.cos(a)
        y = cy - r * math.sin(a)
        pts_stem.append((x, y))
    c.line(pts_stem, C["gold_dk"], 3)
    for i, (x, y) in enumerate(pts_stem):
        t = i / (n - 1)
        deg = start + (end - start) * t
        a = math.radians(deg)
        # tangent direction (going up the branch)
        tx, ty = -side * math.sin(a), -math.cos(a)
        for k, off in ((0, 0.55), (1, -0.55)):
            # leaf direction: tangent rotated outward/inward
            nx, ny = side * math.cos(a), -math.sin(a)
            dx = tx * 0.75 + (nx if k == 0 else -nx) * 0.62
            dy = ty * 0.75 + (ny if k == 0 else -ny) * 0.62
            L = 54 - 18 * t
            Wd = 17 - 5 * t
            ang = math.atan2(dy, dx)
            leaf = []
            for j in range(28):
                u = j / 27
                px = L * u
                py = Wd * math.sin(math.pi * u) ** 0.9
                leaf.append((px, py))
            for j in range(27, -1, -1):
                u = j / 27
                leaf.append((L * u, -Wd * math.sin(math.pi * u) ** 0.9))
            poly = [(x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang))
                    for px, py in leaf]
            c.shape("poly", poly, gradient=["#9C7A22", "#E9CF7A", "#B98E25"], angle=45)
    # top leaf
    x, y = pts_stem[-1]


def stat_hero(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=90)
    c.girih(alpha=38, cell=150, color=C["gold"])
    c.paper_noise(4)
    c.lockup(W - 70, 110, size=104)
    c.text((540, 255), p["kicker"], font("messiri", 38, 700), fill=C["red"], anchor="mm")

    cy = 540
    laurel(c, 540, cy, 395, -1)
    laurel(c, 540, cy, 395, 1)
    gold_text(c, (540, cy - 40), p["number"], font("rakkas", 220), anchor="mm", dark=True)
    c.text((540, cy + 110), p["number_label"], font("messiri", 46, 700), fill=C["forest"], anchor="mm")
    c.divider(540, cy + 185, 300)

    # second stat in an emerald plaque
    px0, py0, px1, py1 = 150, 820, 930, 1010
    c.shape("round", [px0, py0, px1, py1], gradient=[C["emerald"], C["deep"]], angle=0, radius=34,
            shadow=dict(offset=(0, 16), blur=26, alpha=70))
    c.gold_frame([px0, py0, px1, py1], radius=34, inset=12, corners=False)
    gold_text(c, (px1 - 60, (py0 + py1) / 2 + 4), p["number2"], font("rakkas", 110), anchor="rm", shadow=False)
    c.text((px1 - 330, (py0 + py1) / 2 - 22), p["number2_label1"], font("messiri", 38, 700),
           fill=C["ivory"], anchor="rm")
    c.text((px1 - 330, (py0 + py1) / 2 + 30), p["number2_label2"], font("messiri", 28, 500),
           fill=C["gold_lt"], anchor="rm")
    c.text((540, 1080), p["line"], font("messiri", 32, 600), fill=C["muted"], anchor="mm")
    c.footer(dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 3 chat mock-up
def bubble(c, x_side, y, lines, me, maxw=360):
    f = font("almarai-bold", 25)
    lh = 36
    wmax = max(measure(t, f)[0] for t in lines)
    bw = min(maxw, wmax) + 48
    bh = lh * len(lines) + 30
    if me:   # academy (left, white)
        x0 = x_side
        box = [x0, y, x0 + bw, y + bh]
        c.shape("round", box, fill="#FFFFFF", radius=22, shadow=dict(offset=(0, 4), blur=8, alpha=25))
        tx = x0 + bw - 24
    else:    # student (right, light green)
        x1 = x_side
        box = [x1 - bw, y, x1, y + bh]
        c.shape("round", box, fill="#D9FDD3", radius=22, shadow=dict(offset=(0, 4), blur=8, alpha=25))
        tx = x1 - 24
    for i, t in enumerate(lines):
        c.text((tx, y + 18 + i * lh), t, f, fill=C["ink"], anchor="ra")
    return y + bh


def chat_mock(p):
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=22, cell=160)
    c.lockup(W - 66, 95, size=92, dark=True)
    gold_text(c, (W - 66, 170), p["title1"], font("ruqaa", 82))
    c.text((W - 66, 290), p["title2"], font("messiri", 38, 600), fill=C["ivory"], anchor="ra")

    # phone
    fx0, fy0, fx1, fy1 = 300, 370, 780, 1150
    c.shape("round", [fx0, fy0, fx1, fy1], fill="#0E1512", radius=56,
            shadow=dict(offset=(0, 24), blur=40, alpha=140, color="#000000"))
    c.shape("round", [fx0, fy0, fx1, fy1], outline=GOLD, width=3, radius=56)
    sx0, sy0, sx1, sy1 = fx0 + 16, fy0 + 16, fx1 - 16, fy1 - 16
    c.shape("round", [sx0, sy0, sx1, sy1], fill="#EFE7DC", radius=42)
    c.girih(alpha=18, cell=70, color="#8C7A5A", box=(sx0, sy0 + 100, sx1, sy1 - 20))
    # header bar
    c.shape("round", [sx0, sy0, sx1, sy0 + 100], fill="#0F5236", radius=42)
    c.shape("rect", [sx0, sy0 + 50, sx1, sy0 + 100], fill="#0F5236")
    c.logo(sx1 - 50, sy0 + 54, 50, shadow=False)
    c.text((sx1 - 86, sy0 + 40), "أكاديمية العلماء العرب", font("messiri", 25, 700), fill="#FFFFFF", anchor="rm")
    c.text((sx1 - 86, sy0 + 74), "متصل الآن", font("almarai", 19), fill="#BFE3CC", anchor="rm")
    c.shape("round", [(fx0 + fx1) / 2 - 50, fy0 + 24, (fx0 + fx1) / 2 + 50, fy0 + 36], fill="#0E1512", radius=6)

    y = sy0 + 130
    for who, lines in p["chat"]:
        if who == "student":
            y = bubble(c, sx1 - 18, y, lines, me=False) + 16
        else:
            y = bubble(c, sx0 + 18, y, lines, me=True) + 16

    # side tags
    for i, t in enumerate(p["tags"]):
        ty = 520 + i * 190
        side_r = i % 2 == 0
        f = font("messiri", 26, 700)
        tw, _ = measure(t, f)
        if side_r:
            box = [fx1 + 14, ty, min(fx1 + 14 + tw + 56, W - 20), ty + 64]
        else:
            box = [max(fx0 - 14 - tw - 56, 20), ty, fx0 - 14, ty + 64]
        c.shape("round", box, gradient=GOLD_SOFT, angle=0, radius=32,
                shadow=dict(offset=(0, 8), blur=14, alpha=90, color="#000000"))
        c.text(((box[0] + box[2]) / 2, ty + 32), t, f, fill=C["deep"], anchor="mm")

    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 4 myth vs fact
def myth_fact(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"]], angle=90)
    c.paper_noise(4)
    c.lockup(W - 70, 100, size=96)
    c.text((540, 210), p["kicker"], font("messiri", 36, 700), fill=C["gold_dk"], anchor="mm")

    # myth card (tilted look via offset shadow)
    mx0, my0, mx1, my1 = 90, 270, 990, 590
    c.shape("round", [mx0, my0, mx1, my1], fill="#FBEDEA", radius=36,
            shadow=dict(offset=(0, 12), blur=22, alpha=40))
    c.shape("round", [mx0, my0, mx1, my1], outline=C["red"], width=2.5, radius=36)
    c.shape("round", [mx1 - 230, my0 - 30, mx1 - 40, my0 + 30], fill=C["red"], radius=30)
    c.text((mx1 - 135, my0), "خرافة", font("messiri", 32, 700), fill="#FFFFFF", anchor="mm")
    c.shape("ellipse", [mx0 + 50, my0 + 70, mx0 + 170, my0 + 190], fill=C["red"])
    c.text((mx0 + 110, my0 + 130), "✕", font("latin", 62), fill="#FFFFFF", anchor="mm")
    y = my0 + 95
    for t in p["myth"]:
        c.text((mx1 - 50, y), t, font("messiri", 40, 700), fill="#5A1E1E", anchor="ra")
        y += 64
    # strike line across myth
    c.shape("rect", [mx0 + 200, my0 + 140, mx1 - 50, my0 + 146], fill=(178, 58, 58, 150))

    # arrow
    c.shape("poly", [(540 - 34, 612), (540 + 34, 612), (540, 662)], gradient=GOLD_SOFT, angle=90)

    # fact card
    fx0, fy0, fx1, fy1 = 70, 690, 1010, 1130
    c.shape("round", [fx0, fy0, fx1, fy1], gradient=[C["emerald"], C["deep"]], angle=120, radius=40,
            shadow=dict(offset=(0, 18), blur=30, alpha=80))
    c.girih(alpha=24, cell=120, box=(fx0, fy0, fx1, fy1))
    c.gold_frame([fx0, fy0, fx1, fy1], radius=40, inset=12)
    c.shape("round", [fx1 - 250, fy0 - 32, fx1 - 50, fy0 + 32], gradient=GOLD_SOFT, angle=0, radius=32)
    c.text((fx1 - 150, fy0), "الحقيقة", font("messiri", 34, 700), fill=C["deep"], anchor="mm")
    gold_text(c, (fx1 - 60, fy0 + 62), p["fact_title"], font("messiri", 48, 800), shadow=False)
    y = fy0 + 168
    for t in p["fact"]:
        bullet_row(c, fx1 - 60, y, t, font("messiri", 33, 600), C["ivory"])
        y += 57
    # Q badges row
    qx = fx0 + 60
    fq = font("serif", 28)
    for q in p.get("badges", []):
        bw = max(86, measure(q, fq)[0] + 36)
        c.shape("round", [qx, fy1 - 110, qx + bw, fy1 - 50], gradient=GOLD_SOFT, angle=90, radius=14)
        c.text((qx + bw / 2, fy1 - 80), q, fq, fill=C["deep"], anchor="mm")
        qx += bw + 14
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 5 checklist on paper
def checklist_paper(p):
    c = Canvas(C["deep"])
    c.gradient_bg(["#0D3B27", C["deep"], C["night"]], angle=60)
    c.girih(alpha=16, cell=200)
    c.lockup(W - 66, 95, size=92, dark=True)
    gold_text(c, (W - 66, 165), p["title1"], font("ruqaa", 66))

    # paper sheet with clip, slight perspective via polygon
    pts = [(150, 330), (950, 300), (975, 1135), (125, 1150)]
    c.shape("poly", pts, gradient=[C["ivory"], C["cream"], C["sand"]], angle=90,
            shadow=dict(offset=(10, 26), blur=34, alpha=150, color="#000000"))
    # ruled lines
    for i in range(12):
        yy = 470 + i * 56
        c.line([(175, yy + 8 - i * 0.2), (935, yy - 22 + i * 0.6)], "#E2D6BD", 1.6)
    c.shape("rect", [215, 330, 219, 1140], fill=(178, 58, 58, 120))
    # clip
    c.shape("round", [470, 270, 630, 350], gradient=GOLD, angle=0, radius=18,
            shadow=dict(offset=(0, 6), blur=10, alpha=90, color="#000000"))
    c.shape("round", [505, 290, 595, 318], fill=C["deep"], radius=10)

    c.text((900, 395), p["sheet_title"], font("messiri", 42, 700), fill=C["forest"], anchor="ra")
    y = 495
    for i, t in enumerate(p["items"]):
        yy = y + i * 98
        bx = 900
        c.shape("round", [bx - 46, yy - 23, bx, yy + 23], outline=C["forest"], width=3, radius=8)
        c.text((bx - 21, yy - 2), "✓", font("latin", 40), fill=C["red"], anchor="mm")
        c.text((bx - 70, yy), t, font("naskh", 38, 700), fill=C["ink"], anchor="rm")
    # stamp
    sx, sy = 290, 1020
    c.shape("ellipse", [sx - 95, sy - 95, sx + 95, sy + 95], outline=C["red"], width=5)
    c.shape("ellipse", [sx - 80, sy - 80, sx + 80, sy + 80], outline=C["red"], width=2)
    c.text((sx, sy - 14), p["stamp1"], font("messiri", 30, 700), fill=C["red"], anchor="mm")
    c.text((sx, sy + 26), p["stamp2"], font("messiri", 24, 600), fill=C["red"], anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 6 analysis dashboard
def gauge(c, cx, cy, r, frac, label):
    steps = 60
    for i in range(steps):
        a0 = math.pi + math.pi * i / steps
        col = C["gold"] if i / steps <= frac else "#2C5A44"
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + (r - 26) * math.cos(a0), cy + (r - 26) * math.sin(a0)
        c.line([(x0, y0), (x1, y1)], col, 5)
    a = math.pi + math.pi * frac
    c.line([(cx, cy), (cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a))], C["ivory"], 6)
    c.shape("ellipse", [cx - 12, cy - 12, cx + 12, cy + 12], gradient=GOLD_SOFT)
    c.text((cx, cy + 40), label, font("messiri", 26, 600), fill=C["gold_lt"], anchor="mm")


def data_dashboard(p):
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], "#0D3B27"], angle=135)
    c.girih(alpha=14, cell=140)
    c.glow(900, 300, 330, C["jade"], 60)
    c.lockup(W - 66, 95, size=92, dark=True)
    c.text((W - 66, 175), p["kicker"], font("messiri", 34, 700), fill=C["gold_lt"], anchor="ra")
    c.text((W - 66, 225), p["title1"], font("kufi", 70, 800), fill=C["ivory"], anchor="ra")
    gold_text(c, (W - 66, 320), p["title2"], font("kufi", 70, 800), shadow=False)

    # dashboard panel
    x0, y0, x1, y1 = 70, 450, 1010, 960
    c.shape("round", [x0, y0, x1, y1], fill=(255, 255, 255, 18), radius=34,
            shadow=dict(offset=(0, 20), blur=34, alpha=120, color="#000000"))
    c.shape("round", [x0, y0, x1, y1], outline=GOLD, width=2, radius=34)
    # left: gauge, right: bars
    gauge(c, 270, 640, 150, 0.78, p["gauge_label"])
    bx0, by1 = 520, 900
    vals = [0.42, 0.58, 0.5, 0.74, 0.66, 0.9]
    for i, v in enumerate(vals):
        bx = bx0 + i * 76
        c.shape("round", [bx, by1 - 330 * v, bx + 46, by1], gradient=[C["gold_lt"], C["gold"], C["gold_dk"]],
                angle=90, radius=10)
    c.shape("rect", [bx0 - 20, by1, x1 - 40, by1 + 3], fill=C["gold"])
    c.text((x1 - 50, y0 + 40), p["panel_title"], font("messiri", 28, 700), fill=C["ivory"], anchor="ra")
    # r value chip
    c.shape("round", [110, 850, 430, 920], gradient=[C["red"], "#8E2B2B"], angle=0, radius=35)
    c.text((270, 885), p["chip"], font("messiri", 28, 700), fill="#FFFFFF", anchor="mm")

    y = 1010
    row = [t for t in p["bullets"]]
    # three pills in a row
    f = font("messiri", 28, 700)
    widths = [measure(t, f)[0] + 70 for t in row]
    total = sum(widths) + 20 * (len(row) - 1)
    xr = (W + total) / 2
    for t, w in zip(row, widths):
        c.shape("round", [xr - w, y - 32, xr, y + 32], fill=(255, 255, 255, 22), radius=32,
                outline=C["gold"], width=1.6)
        c.text((xr - w / 2, y), t, f, fill=C["ivory"], anchor="mm")
        xr -= w + 20
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 7 before / after
def before_after(p):
    c = Canvas(C["ivory"])
    # diagonal split: left/top "before" muted, right/bottom "after" emerald
    c.gradient_bg([C["cream"], C["sand"]], angle=90)
    c.shape("poly", [(0, 760), (W, 520), (W, H), (0, H)], gradient=[C["emerald"], C["deep"]], angle=90)
    c.girih(alpha=22, cell=150, box=(0, 520, W, H))
    c.shape("poly", [(0, 754), (W, 514), (W, 526), (0, 766)], gradient=GOLD, angle=0)
    c.lockup(W - 66, 95, size=92)
    c.text((W - 66, 168), p["title1"], font("ruqaa", 64), fill=C["forest"], anchor="ra")

    # BEFORE doc (left top)
    def doc(x0, y0, w, h, rot_shadow, messy):
        c.shape("round", [x0, y0, x0 + w, y0 + h], fill="#FFFFFF", radius=16,
                shadow=dict(offset=(rot_shadow, 14), blur=18, alpha=70, color="#000000"))
        for i in range(9):
            yy = y0 + 56 + i * 34
            ww = w - 70 - (i % 3) * 40
            c.shape("round", [x0 + w - 35 - ww, yy, x0 + w - 35, yy + 10], fill="#E3DCCF", radius=5)
            if messy and i in (1, 3, 4, 7):
                c.line([(x0 + w - 35 - ww * 0.8, yy + 14), (x0 + w - 35 - ww * 0.3, yy + 18)], C["red"], 3)
        return x0, y0

    doc(110, 300, 360, 340, -8, True)
    c.text((290, 290), p["before_label"], font("messiri", 34, 700), fill=C["red"], anchor="mm")
    y = 340
    for t in p["before"]:
        c.text((W - 80, y), t, font("messiri", 32, 600), fill="#7A3B33", anchor="ra")
        c.shape("ellipse", [W - 64, y + 12, W - 50, y + 26], fill=C["red"])
        y += 60

    doc(610, 640, 360, 380, 8, False)
    c.shape("ellipse", [880, 600, 990, 710], gradient=GOLD_SOFT,
            shadow=dict(offset=(0, 8), blur=12, alpha=90, color="#000000"))
    c.text((935, 655), "✓", font("latin", 58), fill=C["deep"], anchor="mm")
    c.text((790, 1050), p["after_label"], font("messiri", 34, 700), fill=C["gold_lt"], anchor="mm")
    y = 820
    for t in p["after"]:
        bullet_row(c, 560, y, t, font("messiri", 32, 600), C["ivory"])
        y += 62
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


TEMPLATES = {
    "arch_hero": arch_hero,
    "stat_hero": stat_hero,
    "chat_mock": chat_mock,
    "myth_fact": myth_fact,
    "checklist_paper": checklist_paper,
    "data_dashboard": data_dashboard,
    "before_after": before_after,
}


# ====================================================================== photo templates
# Owner (26 Oct 2026): use real-looking people (young men only), clear Cairo type.

def stack(c, x_right, y, lines, f, colors, gap=1.08, maxw=None):
    """Right-aligned stacked headline; returns y after the block. Shrinks to fit maxw."""
    if maxw:
        size = f.size / 2
        while size > 30 and max(measure(t, font("cairo", size, 900))[0] for t in lines) > maxw:
            size -= 2
        f = font("cairo", size, 900)
    asc = f.getmetrics()[0] / 2
    for i, t in enumerate(lines):
        col = colors[i % len(colors)]
        if col == "gold_dk":
            gold_text(c, (x_right, y), t, f, dark=True, shadow=False)
        elif col == "gold":
            gold_text(c, (x_right, y), t, f, shadow=True)
        else:
            c.text((x_right, y), t, f, fill=col, anchor="ra")
        y += asc * gap
    return y


def sticker(c, cx, cy, r, big, small, dark=False):
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=GOLD_SOFT, angle=45,
            shadow=dict(offset=(0, 10), blur=18, alpha=90, color="#04140C"))
    c.shape("ellipse", [cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], outline=C["deep"], width=2)
    c.text((cx, cy - r * 0.18), big, font("cairo", r * 0.62, 900), fill=C["deep"], anchor="mm")
    c.text((cx, cy + r * 0.38), small, font("cairo", r * 0.22, 700), fill=C["deep"], anchor="mm")


# ------------------------------------------------------------------ P1 graduate + arch
def hero_grad(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=90)
    c.girih(alpha=34, cell=150, color=C["gold"])
    c.lockup(W - 66, 100, size=96)
    arch = arch_path(60, 330, 520, 1150)
    c.shape("poly", arch_path(46, 316, 534, 1150), gradient=GOLD, angle=20,
            shadow=dict(offset=(0, 18), blur=30, alpha=80))
    c.shape("poly", arch, gradient=[C["emerald"], C["deep"]], angle=90)
    c.girih(alpha=40, cell=110, box=(60, 330, 520, 1150), color=C["gold"])
    c.photo(p["photo"], cx=290, bottom=1150, height=880)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    sticker(c, 500, 1030, 86, p["sticker_big"], p["sticker_small"])

    xr = W - 64
    c.text((xr, 220), p["kicker"], font("cairo", 32, 700), fill=C["red"], anchor="ra")
    y = stack(c, xr, 270, p["title"], font("cairo", 78, 900), [C["forest"], "gold_dk"], gap=1.12, maxw=W - 64 - 600)
    c.divider(xr - 190, y + 18, 360)
    y += 60
    for t in p["bullets"]:
        bullet_row(c, xr, y + 20, t, font("cairo", 30, 700), C["ink"], gap=40)
        y += 62
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ P2 two graduates + big number
def stats_duo(p):
    c = Canvas(C["deep"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=26, cell=170)
    c.glow(540, 760, 430, C["jade"], 110)
    c.lockup(W - 66, 100, size=96, dark=True)
    c.text((540, 215), p["kicker"], font("cairo", 34, 700), fill=C["gold_lt"], anchor="mm")
    gold_text(c, (540, 310), p["number"], font("cairo", 180, 900), anchor="mm")
    c.text((540, 432), p["number_label"], font("cairo", 44, 800), fill=C["ivory"], anchor="mm")
    c.ring(540, 860, 300, 10, stops=GOLD, angle=45)
    c.photo(p["photo"], cx=540, bottom=1150, height=650)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    # side chips
    f = font("cairo", 30, 800)
    for (t, x, y, right) in ((p["chip1"], 50, 600, False), (p["chip2"], W - 50, 720, True)):
        tw, _ = measure(t, f)
        box = [x - tw - 56, y - 34, x, y + 34] if right else [x, y - 34, x + tw + 56, y + 34]
        c.shape("round", box, gradient=GOLD_SOFT, angle=0, radius=34,
                shadow=dict(offset=(0, 10), blur=16, alpha=100, color="#000000"))
        c.text(((box[0] + box[2]) / 2, y), t, f, fill=C["deep"], anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ P3 man with phone + chat
def chat_bubble(c, x_right, y, text, me, f, maxw=520):
    tw, _ = measure(text, f)
    bw = min(maxw, tw) + 48
    bh = 74
    fill = "#FFFFFF" if me else "#D9FDD3"
    c.shape("round", [x_right - bw, y, x_right, y + bh], fill=fill, radius=26,
            shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#000000"))
    tail = [(x_right - 6, y + bh - 20), (x_right + 14, y + bh + 6), (x_right - 30, y + bh - 2)] if not me else \
        [(x_right - bw + 6, y + bh - 20), (x_right - bw - 14, y + bh + 6), (x_right - bw + 30, y + bh - 2)]
    c.shape("poly", tail, fill=fill)
    c.text((x_right - 24, y + bh / 2), text, f, fill=C["ink"], anchor="rm")
    return y + bh + 22


def chat_person(p):
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=24, cell=160)
    c.glow(300, 820, 360, C["jade"], 120)
    c.lockup(W - 66, 100, size=96, dark=True)
    gold_text(c, (W - 66, 185), p["title"], font("cairo", 70, 900))
    c.text((W - 66, 290), p["subtitle"], font("cairo", 36, 700), fill=C["ivory"], anchor="ra")
    c.photo(p["photo"], cx=290, bottom=1150, height=800)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    f = font("cairo", 29, 700)
    y = 420
    for who, t in p["chat"]:
        if who == "student":
            y = chat_bubble(c, W - 70, y, t, False, f)
        else:
            y = chat_bubble(c, W - 150, y, t, True, f)
    # "online" badge
    bx, by = W - 70, y + 20
    tag = p["tag"]
    tw, _ = measure(tag, font("cairo", 30, 800))
    c.shape("round", [bx - tw - 70, by, bx, by + 66], gradient=GOLD_SOFT, angle=0, radius=33,
             shadow=dict(offset=(0, 8), blur=14, alpha=90, color="#000000"))
    c.text((bx - 35 - tw / 2, by + 33), tag, font("cairo", 30, 800), fill=C["deep"], anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ P4 researcher + journal badges
def publish_person(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"]], angle=90)
    c.girih(alpha=30, cell=150, color=C["gold"])
    # emerald panel behind the person (right)
    c.shape("round", [590, 330, 1140, 1180], gradient=[C["emerald"], C["deep"]], angle=90, radius=60)
    c.girih(alpha=34, cell=120, box=(590, 330, 1080, 1150), color=C["gold"])
    c.photo(p["photo"], cx=850, bottom=1150, height=790)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.lockup(W - 66, 100, size=96)
    xr = 520
    c.text((xr, 200), p["kicker"], font("cairo", 30, 700), fill=C["red"], anchor="ra")
    y = stack(c, xr, 245, p["title"], font("cairo", 80, 900), [C["forest"], "gold_dk"], gap=1.1, maxw=460)
    y += 30
    fq = font("cairo", 40, 900)
    cols = [p["badges"][i:i + 2] for i in range(0, len(p["badges"]), 2)]
    for row in cols:
        x = xr
        for q in row:
            bw = max(150, measure(q, fq)[0] + 60)
            c.shape("round", [x - bw, y, x, y + 76], gradient=GOLD_SOFT, angle=90, radius=20,
                    shadow=dict(offset=(0, 8), blur=12, alpha=60))
            c.text((x - bw / 2, y + 38), q, fq, fill=C["deep"], anchor="mm")
            x -= bw + 18
        y += 94
    y += 16
    for t in p["bullets"]:
        bullet_row(c, xr, y + 18, t, font("cairo", 27, 700), C["ink"], gap=40)
        y += 54
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ P5 laptop photo in arch + checklist
def laptop_arch(p):
    c = Canvas(C["deep"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=80)
    c.girih(alpha=22, cell=170)
    c.lockup(W - 66, 100, size=96, dark=True)
    ax0, ay0, ax1, ay1 = 150, 190, 930, 760
    c.shape("poly", arch_path(ax0 - 12, ay0 - 12, ax1 + 12, ay1 + 12), gradient=GOLD, angle=20,
            shadow=dict(offset=(0, 20), blur=30, alpha=120, color="#000000"))
    c.photo(p["photo"], box=(ax0, ay0, ax1, ay1), mask=("poly", arch_path(ax0, ay0, ax1, ay1)),
            cx=0.5, bottom=0.25, shadow=False)
    gold_text(c, (540, 800), p["title"], font("cairo", 64, 900), anchor="ma")
    gx0, gx1, gy = 70, W - 70, 920
    cw = (gx1 - gx0 - 24) / 2
    f = font("cairo", 31, 800)
    for i, t in enumerate(p["items"]):
        col, row = i % 2, i // 2
        xr = gx1 - col * (cw + 24)
        y0 = gy + row * 104
        c.shape("round", [xr - cw, y0, xr, y0 + 88], fill=C["ivory"], radius=22,
                shadow=dict(offset=(0, 8), blur=12, alpha=90, color="#000000"))
        c.shape("ellipse", [xr - 64, y0 + 20, xr - 16, y0 + 68], gradient=GOLD_SOFT, angle=45)
        c.text((xr - 40, y0 + 45), "✓", font("latin", 28), fill=C["deep"], anchor="mm")
        c.text((xr - 80, y0 + 44), t, f, fill=C["ink"], anchor="rm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ P6 analyst photo split
def analyst_split(p):
    c = Canvas(C["night"])
    c.photo(p["photo"], box=(400, 170, W, 1150), cx=0.3, bottom=0.0, shadow=False, fade_left=0.4, fade_top=0.12)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.shape("rect", [0, 1156, W, H], fill=C["night"])
    c.lockup(W - 66, 100, size=96, dark=True)
    xr = 560
    c.shape("round", [xr - 260, 300, xr, 360], fill=(200, 160, 46, 40), outline=C["gold"], width=2, radius=30)
    c.text((xr - 130, 330), p["kicker"], font("cairo", 28, 800), fill=C["gold_lt"], anchor="mm")
    y = stack(c, xr, 395, p["title"], font("cairo", 84, 900), [C["ivory"], "gold"], gap=1.1, maxw=500)
    y += 40
    for t in p["bullets"]:
        bullet_row(c, xr, y + 20, t, font("cairo", 32, 700), C["ivory"], gap=42)
        y += 66
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ P7 before / after with person
def before_after_person(p):
    c = Canvas(C["ivory"])
    # right half: before (warm/red), left half: after (emerald)
    c.gradient_bg([C["ivory"], C["cream"]], angle=90)
    c.shape("rect", [540, 250, W, 1150], gradient=["#FBEDEA", "#F3D9D5"], angle=90)
    c.shape("rect", [0, 250, 540, 1150], gradient=[C["emerald"], C["deep"]], angle=90)
    c.girih(alpha=30, cell=130, box=(0, 250, 540, 1150))
    c.shape("rect", [536, 250, 544, 1150], gradient=GOLD, angle=90)
    c.shape("rect", [0, 244, W, 250], gradient=GOLD, angle=0)
    c.lockup(W - 66, 90, size=86)
    c.text((60, 125), p["title"], font("cairo", 56, 900), fill=C["forest"], anchor="lm")
    # BEFORE
    c.shape("round", [W - 230, 268, W - 66, 328], fill=C["red"], radius=30)
    c.text((W - 148, 298), p["before_label"], font("cairo", 32, 900), fill="#FFFFFF", anchor="mm")
    y = 360
    for t in p["before"]:
        c.shape("ellipse", [W - 100, y + 4, W - 66, y + 38], fill=C["red"])
        c.text((W - 83, y + 21), "✕", font("latin", 18), fill="#FFFFFF", anchor="mm")
        c.text((W - 112, y + 21), t, font("cairo", 28, 700), fill="#5A1E1E", anchor="rm")
        y += 56
    c.photo(p["photo"], cx=820, bottom=1150, height=600)
    # AFTER
    c.shape("round", [374, 268, 500, 328], gradient=GOLD_SOFT, angle=0, radius=30)
    c.text((437, 298), p["after_label"], font("cairo", 32, 900), fill=C["deep"], anchor="mm")
    # clean document
    dx0, dy0, dx1, dy1 = 120, 640, 420, 1040
    c.shape("round", [dx0, dy0, dx1, dy1], fill="#FFFFFF", radius=16,
            shadow=dict(offset=(0, 14), blur=20, alpha=110, color="#000000"))
    c.shape("round", [dx0 + 30, dy0 + 30, dx1 - 30, dy0 + 52], fill=C["forest"], radius=8)
    for i in range(9):
        yy = dy0 + 80 + i * 32
        c.shape("round", [dx0 + 30 + (i % 3) * 20, yy, dx1 - 30, yy + 10], fill="#E3DCCF", radius=5)
    c.shape("ellipse", [dx1 - 70, dy1 - 70, dx1 + 30, dy1 + 30], gradient=GOLD_SOFT,
            shadow=dict(offset=(0, 8), blur=12, alpha=90, color="#000000"))
    c.text((dx1 - 20, dy1 - 20), "✓", font("latin", 52), fill=C["deep"], anchor="mm")
    y = 360
    for t in p["after"]:
        c.shape("ellipse", [466, y + 4, 500, y + 38], gradient=GOLD_SOFT)
        c.text((483, y + 21), "✓", font("latin", 18), fill=C["deep"], anchor="mm")
        c.text((454, y + 21), t, font("cairo", 27, 700), fill=C["ivory"], anchor="rm")
        y += 56
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "hero_grad": hero_grad,
    "stats_duo": stats_duo,
    "chat_person": chat_person,
    "publish_person": publish_person,
    "laptop_arch": laptop_arch,
    "analyst_split": analyst_split,
    "before_after_person": before_after_person,
})


# ======================================================== batch-02 templates (week 2)
# Seven fresh compositions. None reuses a week-1 layout: in each one the hero is a drawn
# instrument -- a rated questionnaire, a research-gap funnel, a rank staircase, a lit
# stage, a course player, a citation dial, a translated spread -- so every design has a
# single focal point that still reads at thumbnail size on a phone.

def seal(c, cx, cy, r, big, small, light=False):
    """Gold certification seal: foil disc, inner rule, a ring of studs, two Cairo lines."""
    sh = dict(offset=(0, 12), blur=20, alpha=100, color="#6B5C3A" if light else "#000000")
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=GOLD, angle=40, shadow=sh)
    c.shape("ellipse", [cx - r + 13, cy - r + 13, cx + r - 13, cy + r - 13], outline=C["deep"], width=3)
    for k in range(16):
        a = math.radians(k * 22.5)
        c.diamond(cx + (r - 6.5) * math.cos(a), cy + (r - 6.5) * math.sin(a), 4, fill=C["gold_dk"])
    c.text((cx, cy - r * 0.20), big, font("cairo", r * 0.40, 900), fill=C["deep"], anchor="mm")
    c.text((cx, cy + r * 0.30), small, font("cairo", r * 0.23, 800), fill=C["deep"], anchor="mm")


def head_block(c, p, xr=W - 64, y0=178, size=88, dark=False, maxw=W - 128, subw=410):
    """Kicker + headline stack + sub-line, right-aligned. Returns the y below the block.

    `subw` is the width the sub-line must stay inside -- the gap between the right margin
    and whatever hero object or cut-out sits below it -- so the sub-line can never slide
    under a card or across a face."""
    kick = C["gold_lt"] if dark else C["red"]
    body = C["mint"] if dark else C["muted"]
    cols = [C["ivory"], "gold"] if dark else [C["forest"], "gold_dk"]
    c.text((xr, y0), p["kicker"], font("cairo", 31, 700), fill=kick, anchor="ra")
    y = stack(c, xr, y0 + 44, p["title"], font("cairo", size, 900), cols, gap=1.1, maxw=maxw)
    fs = 32
    while fs > 21 and measure(p["subtitle"], font("cairo", fs, 700))[0] > subw:
        fs -= 1
    c.text((xr, y + 14), p["subtitle"], font("cairo", fs, 700), fill=body, anchor="ra")
    return y + 70


# ------------------------------------------------------------------ B1 rated study instrument
def tools_card(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=28, cell=160, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, subw=410)

    x0, y0, x1, y1 = 70, 470, 540, 1050
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=28,
            shadow=dict(offset=(0, 18), blur=30, alpha=90, color="#6B5C3A"))
    c.shape("round", [x0 + 24, y0 + 22, x1 - 24, y0 + 102], gradient=[C["forest"], C["emerald"]],
            angle=0, radius=18)
    c.text(((x0 + x1) / 2, y0 + 62), p["card_title"], font("cairo", 28, 800), fill=C["ivory"], anchor="mm")
    for i, q in enumerate(p["questions"]):
        qy = y0 + 158 + i * 140
        c.text((x1 - 40, qy), q, font("cairo", 25, 700), fill=C["ink"], anchor="rm")
        for k in range(5):
            dx = x1 - 80 - k * 88
            if k == p["marked"][i]:
                c.shape("ellipse", [dx - 22, qy + 38, dx + 22, qy + 82], gradient=GOLD_SOFT, angle=45,
                        shadow=dict(offset=(0, 6), blur=10, alpha=70, color="#6B5C3A"))
                c.text((dx, qy + 60), "✓", font("latin", 21), fill=C["deep"], anchor="mm")
            else:
                c.shape("ellipse", [dx - 22, qy + 38, dx + 22, qy + 82], outline=C["sand"], width=3)
    seal(c, 500, 1062, 76, p["seal1"], p["seal2"], light=True)
    c.photo(p["photo"], cx=830, bottom=1150, height=590)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ B2 research-gap funnel
def gap_funnel(p):
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=24, cell=170)
    c.glow(540, 700, 420, C["jade"], 95)
    c.lockup(W - 66, 96, size=94, dark=True)
    c.text((540, 180), p["kicker"], font("cairo", 31, 700), fill=C["gold_lt"], anchor="ma")
    gold_text(c, (540, 226), p["title"][0], font("cairo", 74, 900), anchor="ma")
    c.text((540, 318), p["title"][1], font("cairo", 42, 800), fill=C["ivory"], anchor="ma")

    widths = [960, 800, 640, 470, 360]
    top, bh, gap = 440, 112, 20
    n = len(p["levels"])
    for i, t in enumerate(p["levels"]):
        wt, wb = widths[i], widths[i + 1]
        yy = top + i * (bh + gap)
        pts = [(540 - wt / 2, yy), (540 + wt / 2, yy), (540 + wb / 2, yy + bh), (540 - wb / 2, yy + bh)]
        if i == n - 1:
            c.shape("poly", pts, gradient=GOLD, angle=0,
                    shadow=dict(offset=(0, 12), blur=22, alpha=120, color="#000000"))
            c.text((540, yy + bh / 2), t, font("cairo", 40, 900), fill=C["deep"], anchor="mm")
        else:
            c.shape("poly", pts, fill=(255, 255, 255, 24))
            c.line(pts + [pts[0]], C["gold"], 2)
            c.text((540, yy + bh / 2), t, font("cairo", 35, 800), fill=C["ivory"], anchor="mm")
            c.tri(540, yy + bh + gap / 2, 12, color=C["gold"], rot=90)
    c.star8(540, 1040, 42, gradient=GOLD_SOFT)
    c.star8(540, 1040, 15, fill=C["deep"])
    c.text((540, 1106), p["star"], font("cairo", 37, 900), fill=C["gold_lt"], anchor="mm")
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ B3 academic rank staircase
def rank_stairs(p):
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=24, cell=165)
    c.glow(300, 830, 380, C["jade"], 105)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, size=90, dark=True, subw=410)

    base = 1120
    # RTL: the climb starts at the right-hand column and rises leftwards
    cols = [(410, 575, 980), (235, 400, 866), (60, 225, 752)]
    for (cx0, cx1, ctop), label in zip(cols, p["ranks"]):
        c.shape("round", [cx0, ctop, cx1, base], gradient=GOLD_SOFT, angle=90, radius=16,
                shadow=dict(offset=(0, 12), blur=20, alpha=110, color="#04140C"))
        c.shape("round", [cx0 + 8, ctop + 8, cx1 - 8, ctop + 70], fill=C["deep"], radius=10)
        c.text(((cx0 + cx1) / 2, ctop + 39), label, font("cairo", 22, 800), fill=C["gold_lt"], anchor="mm")
    c.star8(142, 690, 54, gradient=GOLD_SOFT)
    c.star8(142, 690, 19, fill=C["deep"])
    c.photo(p["photo"], cx=820, bottom=1150, height=590)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ B4 defence-day stage
def spotlight_stage(p):
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#05150E", C["deep"]], angle=90)
    c.girih(alpha=15, cell=190)
    c.shape("poly", [(430, 0), (650, 0), (980, 1150), (100, 1150)], fill=(238, 217, 160, 24))
    c.shape("poly", [(472, 0), (608, 0), (830, 1150), (250, 1150)], fill=(238, 217, 160, 20))
    c.glow(540, 86, 180, C["gold_lt"], 55)
    c.lockup(W - 66, 96, size=94, dark=True)
    gold_text(c, (540, 196), p["title"], font("cairo", 72, 900), anchor="ma")
    c.text((540, 294), p["subtitle"], font("cairo", 35, 700), fill=C["ivory"], anchor="ma")

    for off in (24, 12, 0):
        bx0, by0 = 744 + off, 498 + off
        c.shape("round", [bx0, by0, bx0 + 248, by0 + 166], fill=C["ivory"] if off == 0 else "#B9B1A0",
                radius=14, shadow=dict(offset=(0, 10), blur=16, alpha=100, color="#000000"))
    c.shape("round", [790, 526, 968, 548], fill=C["forest"], radius=8)
    for i in range(3):
        c.shape("round", [790 + i * 8, 572 + i * 26, 968, 584 + i * 26], fill="#DDD3C0", radius=6)
    c.text((868, 700), p["deck_label"], font("cairo", 25, 800), fill=C["gold_lt"], anchor="mm")

    c.photo(p["photo"], cx=468, bottom=1150, height=780)
    c.shape("poly", [(344, 938), (596, 938), (640, 1150), (300, 1150)],
            gradient=[C["emerald"], C["deep"]], angle=90,
            shadow=dict(offset=(0, 14), blur=24, alpha=130, color="#000000"))
    c.shape("poly", [(328, 900), (612, 900), (600, 944), (340, 944)], gradient=GOLD, angle=90)
    c.logo(470, 1038, 82)
    seal(c, 890, 1000, 92, p["seal1"], p["seal2"])
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ B5 online course player
def course_window(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"]], angle=90)
    c.girih(alpha=26, cell=155, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, size=86, subw=380)

    wx0, wy0, wx1, wy1 = 70, 486, 600, 950
    c.shape("round", [wx0, wy0, wx1, wy1], fill="#FFFFFF", radius=24,
            shadow=dict(offset=(0, 18), blur=30, alpha=85, color="#6B5C3A"))
    c.shape("round", [wx0, wy0, wx1, wy0 + 62], fill="#E7E0D0", radius=24)
    c.shape("rect", [wx0, wy0 + 38, wx1, wy0 + 62], fill="#E7E0D0")
    for i, col in enumerate((C["red"], C["gold"], C["jade"])):
        c.shape("ellipse", [wx0 + 20 + i * 26, wy0 + 23, wx0 + 34 + i * 26, wy0 + 37], fill=col)
    c.shape("round", [wx0 + 116, wy0 + 13, wx1 - 20, wy0 + 49], fill="#FFFFFF", radius=18)
    c.text((wx1 - 38, wy0 + 32), p["url"], font("cairo", 18, 700), fill=C["muted"], anchor="rm")

    vx0, vy0, vx1, vy1 = wx0 + 24, wy0 + 86, wx1 - 24, wy1 - 24
    c.shape("round", [vx0, vy0, vx1, vy1], gradient=[C["emerald"], C["deep"]], angle=90, radius=16)
    pcx, pcy = (vx0 + vx1) / 2, (vy0 + vy1) / 2
    c.ring(pcx, pcy, 112, 3, stops=GOLD_SOFT, angle=45)
    c.shape("ellipse", [pcx - 78, pcy - 78, pcx + 78, pcy + 78], gradient=GOLD_SOFT, angle=45,
            shadow=dict(offset=(0, 12), blur=22, alpha=130, color="#000000"))
    c.shape("poly", [(pcx - 24, pcy - 40), (pcx - 24, pcy + 40), (pcx + 44, pcy)], fill=C["deep"])

    f = font("cairo", 24, 800)
    for i, t in enumerate(p["courses"]):
        row, col = i // 2, i % 2
        bw = measure(t, f)[0] + 46
        xr = wx1 - col * 268
        yy = 982 + row * 70
        c.shape("round", [xr - bw, yy, xr, yy + 58], gradient=GOLD_SOFT, angle=0, radius=29,
                shadow=dict(offset=(0, 7), blur=11, alpha=60))
        c.text((xr - bw / 2, yy + 29), t, f, fill=C["deep"], anchor="mm")
    c.photo(p["photo"], cx=850, bottom=1150, height=580)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ B6 citation dial
def citation_dial(p):
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=22, cell=170)
    c.glow(540, 700, 400, C["jade"], 95)
    c.lockup(W - 66, 96, size=94, dark=True)
    c.text((540, 180), p["kicker"], font("cairo", 31, 700), fill=C["gold_lt"], anchor="ma")
    gold_text(c, (540, 226), p["title"], font("cairo", 70, 900), anchor="ma")
    c.text((540, 322), p["subtitle"], font("cairo", 33, 700), fill=C["ivory"], anchor="ma")

    cx, cy = 540, 830
    c.arc_band(cx, cy, 336, 322, 180, 360, gradient=GOLD, angle=0)
    c.arc_band(cx, cy, 318, 212, 180, 240, fill=C["red"])
    c.arc_band(cx, cy, 318, 212, 240, 300, gradient=GOLD_SOFT, angle=45)
    c.arc_band(cx, cy, 318, 212, 300, 360, fill=C["jade"])
    for a, t, col in ((210, p["zones"][0], "#FFFFFF"), (270, p["zones"][1], C["deep"]),
                      (330, p["zones"][2], "#FFFFFF")):
        lx = cx + 266 * math.cos(math.radians(a))
        ly = cy + 266 * math.sin(math.radians(a))
        c.text((lx, ly), t, font("cairo", 25, 800), fill=col, anchor="mm")
    na, pa = math.radians(345), math.radians(345) + math.pi / 2
    c.shape("poly", [(cx + 24 * math.cos(pa), cy + 24 * math.sin(pa)),
                     (cx - 24 * math.cos(pa), cy - 24 * math.sin(pa)),
                     (cx + 246 * math.cos(na), cy + 246 * math.sin(na))],
            gradient=GOLD, angle=0, shadow=dict(offset=(0, 8), blur=14, alpha=110, color="#000000"))
    c.shape("ellipse", [cx - 46, cy - 46, cx + 46, cy + 46], gradient=GOLD_SOFT, angle=45)
    c.shape("ellipse", [cx - 29, cy - 29, cx + 29, cy + 29], fill=C["deep"])

    f = font("cairo", 29, 800)
    bw = measure(p["pill"], f)[0] + 100
    c.shape("round", [540 - bw / 2, 906, 540 + bw / 2, 972], gradient=GOLD, angle=0, radius=33,
            shadow=dict(offset=(0, 10), blur=18, alpha=110, color="#000000"))
    c.text((540 - bw / 2 + 34, 939), "✓", font("latin", 24), fill=C["deep"], anchor="mm")
    c.text((540 + 26, 939), p["pill"], f, fill=C["deep"], anchor="mm")
    for i, t in enumerate(p["notes"]):
        c.text((540, 1026 + i * 54), t, font("cairo", 28, 700), fill=C["mint"], anchor="mm")
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ B7 certified translation spread
def translation_spread(p):
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=160, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=158, size=86, subw=560)

    rp, lp = (560, 540, 1020, 1046), (60, 540, 520, 1046)
    for box, head, hcol, rtl in ((rp, p["page_ar"], C["emerald"], True),
                                 (lp, p["page_en"], C["forest"], False)):
        x0, y0, x1, y1 = box
        c.shape("round", box, fill="#FFFFFF", radius=14,
                shadow=dict(offset=(0, 16), blur=26, alpha=85, color="#6B5C3A"))
        c.shape("round", [x0 + 20, y0 + 20, x1 - 20, y0 + 78], fill=hcol, radius=10)
        c.text(((x0 + x1) / 2, y0 + 49), head, font("cairo", 27, 800), fill=C["ivory"], anchor="mm")
        for i in range(10):
            yy = y0 + 118 + i * 38
            ww = (x1 - x0 - 40) * (0.95 if i % 4 else 0.6)
            bx = [x1 - 20 - ww, yy, x1 - 20, yy + 13] if rtl else [x0 + 20, yy, x0 + 20 + ww, yy + 13]
            c.shape("round", bx, fill="#E3DCCF", radius=6)
    c.shape("rect", [520, 540, 560, 1046], gradient=GOLD_SOFT, angle=90)
    c.shape("ellipse", [484, 737, 596, 849], gradient=GOLD, angle=45,
            shadow=dict(offset=(0, 10), blur=16, alpha=100, color="#6B5C3A"))
    c.shape("poly", [(566, 759), (566, 827), (508, 793)], fill=C["deep"])
    seal(c, 540, 1062, 86, p["seal1"], p["seal2"], light=True)
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "tools_card": tools_card,
    "gap_funnel": gap_funnel,
    "rank_stairs": rank_stairs,
    "spotlight_stage": spotlight_stage,
    "course_window": course_window,
    "citation_dial": citation_dial,
    "translation_spread": translation_spread,
})


# ======================================================== batch-03 templates (week 3)
# Seven compositions drawn from scratch again. Week 2's heroes were flat objects laid on
# the canvas; this week every hero is a *physical* thing with its own edge -- a lens over a
# page, a fan of tilted cards, a field of respondents, an unrolled scroll, a tilted referee
# report with a stamp slapped across it, a wall calendar, a perforated voucher. None of the
# layouts from week 1 or week 2 is reused, and the new `layer()` / `paste_rot()` pair lets a
# piece be built flat, rotated and dropped on the canvas with a shadow that follows its real
# outline -- which is what makes the tilted and notched pieces possible at all.

SS2 = 2          # kit draws at 2x; free-floating layers are built at the same scale
AR_DIGITS = ("١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩")


def _rtl(t):
    return {"direction": "rtl", "language": "ar"} if any("؀" <= ch <= "ۿ" for ch in t) else {}


def layer(w, h, pad=48):
    """A free-floating 2x RGBA layer: draw on it, then drop it with paste_rot()."""
    im = Image.new("RGBA", (int((w + 2 * pad) * SS2), int((h + 2 * pad) * SS2)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), int(pad * SS2)


def paste_rot(c, im, cx, cy, rot=0.0, shadow=None):
    """Composite a layer centred on (cx, cy), optionally rotated, with a shadow cast by its
    own alpha -- so a tilted card or a notched ticket throws the right shadow."""
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    ox, oy = int(cx * SS2 - im.width / 2), int(cy * SS2 - im.height / 2)
    if shadow:
        m = Image.new("L", c.im.size, 0)
        m.paste(im.getchannel("A"), (ox, oy))
        c.shadow_from(m, **shadow)
    base = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
    base.paste(im, (ox, oy), im)
    c.im = Image.alpha_composite(c.im, base)


def lt(d, xy, t, f, fill, anchor="mm"):
    """RTL-aware text on a layer."""
    d.text(xy, t, font=f, fill=rgb(fill), anchor=anchor, **_rtl(t))


def grad_rr(im, box, radius, stops, angle=0):
    """Gradient-filled rounded rectangle inside a layer."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=255)
    bb = m.getbbox()
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g.paste(linear_gradient((max(bb[2] - bb[0], 1), max(bb[3] - bb[1], 1)), stops, angle), bb[:2])
    im.paste(g, (0, 0), m)


def head_center(c, p, y0=168, size=72, dark=True, maxw=940):
    """Centred kicker / headline / sub-line -- the mirror of head_block, for the designs whose
    hero is symmetrical and would look lopsided under a right-aligned head."""
    c.text((540, y0), p["kicker"], font("cairo", 30, 700), fill=C["gold_lt"] if dark else C["red"],
           anchor="ma")
    y = y0 + 46
    for i, t in enumerate(p["title"]):
        fs = size
        while fs > 34 and measure(t, font("cairo", fs, 900))[0] > maxw:
            fs -= 2
        f = font("cairo", fs, 900)
        if i == 0:
            gold_text(c, (540, y), t, f, anchor="ma", dark=not dark)
        else:
            c.text((540, y), t, f, fill=C["ivory"] if dark else C["forest"], anchor="ma")
        y += fs * 1.42
    fs = 30
    while fs > 21 and measure(p["subtitle"], font("cairo", fs, 700))[0] > maxw:
        fs -= 1
    c.text((540, y + 10), p["subtitle"], font("cairo", fs, 700),
           fill=C["mint"] if dark else C["muted"], anchor="ma")
    return y + fs + 40


def gold_rule(c):
    c.shape("rect", [0, 1150, W, 1156], gradient=GOLD, angle=0)


# ------------------------------------------------------------------ C1 lens over the draft
def lens_focus(p):
    """A gold reading lens lying on a page of vague prose: everything under glass is sharp."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=158, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=150, size=76, subw=424)

    px0, py0, px1, py1 = 92, 476, 650, 1098
    c.shape("round", [px0, py0, px1, py1], fill="#FFFFFF", radius=20,
            shadow=dict(offset=(0, 16), blur=28, alpha=85, color="#6B5C3A"))
    c.shape("round", [px0 + 34, py0 + 32, px1 - 34, py0 + 84], fill=C["sand"], radius=10)
    for i in range(12):
        yy = py0 + 124 + i * 42
        ww = (px1 - px0 - 68) * (0.94 if i % 3 else 0.56)
        c.shape("round", [px1 - 34 - ww, yy, px1 - 34, yy + 13], fill="#E6DECE", radius=6)

    # the red flag on the vague draft
    f = font("cairo", 24, 800)
    tw = measure(p["vague"], f)[0] + 56
    c.shape("round", [px1 - 30 - tw, py0 + 96, px1 - 30, py0 + 152], fill=C["red_lt"],
            outline=C["red"], width=2.4, radius=28)
    c.text((px1 - 58, py0 + 124), p["vague"], f, fill=C["red"], anchor="rm")

    lx, ly, lr = 430, 838, 202
    # handle, laid under the glass
    hl, d, m = layer(188, 50)
    grad_rr(hl, [m, m, m + 188 * SS2, m + 50 * SS2], 25 * SS2, ["#6E500F", "#C8A02E", "#8C6A1F"], 20)
    paste_rot(c, hl, lx + 232, ly + 232, -45,
              shadow=dict(offset=(0, 10), blur=18, alpha=80, color="#6B5C3A"))
    # the glass: an emerald disc carrying the one sharp sentence
    c.shape("ellipse", [lx - lr, ly - lr, lx + lr, ly + lr], gradient=[C["emerald"], C["deep"]],
            angle=100, shadow=dict(offset=(0, 14), blur=26, alpha=95, color="#6B5C3A"))
    c.text((lx, ly - 112), p["lens_label"], font("cairo", 25, 800), fill=C["gold_lt"], anchor="mm")
    c.divider(lx, ly - 76, 220)
    yy = ly - 34
    for line in p["lens_text"]:
        fs = 34
        while fs > 22 and measure(line, font("cairo", fs, 900))[0] > 300:
            fs -= 1
        c.text((lx, yy), line, font("cairo", fs, 900), fill=C["ivory"], anchor="mm")
        yy += fs * 1.5
    c.star8(lx, ly + 128, 20, gradient=GOLD_SOFT)
    # the rim, over everything
    c.ring(lx, ly, lr + 17, 20, stops=GOLD, angle=35)
    c.ring(lx, ly, lr + 1, 3, stops=GOLD_SOFT, angle=35)

    c.photo(p["photo"], cx=884, bottom=1150, height=598)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ C2 fanned method cards
def method_fan(p):
    """Three tilted cards held like a hand: the study's question is what picks one."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=24, cell=165)
    c.glow(400, 820, 410, C["jade"], 100)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=150, size=76, dark=True, subw=416)

    specs = [(160, 858, 14, 228, 322), (392, 808, 0, 258, 356), (624, 862, -14, 228, 322)]
    order = [0, 2, 1]                      # middle card lands last, so it sits on top
    for k in order:
        cx, cy, rot, cw, ch = specs[k]
        card = p["cards"][k]
        im, d, m = layer(cw, ch)
        grad_rr(im, [m, m, m + cw * SS2, m + ch * SS2], 22 * SS2, ["#FFFFFF", "#F1E9D9"], 90)
        grad_rr(im, [m + 16 * SS2, m + 16 * SS2, m + (cw - 16) * SS2, m + 80 * SS2], 14 * SS2,
                GOLD_SOFT, 0)
        lt(d, (m + cw / 2 * SS2, m + 48 * SS2), card["name"], font("cairo", 27, 900), C["deep"])
        for i, ln in enumerate(card["lines"]):
            yy = m + (126 + i * 56) * SS2
            dx = m + (cw - 38) * SS2
            d.polygon([(dx, yy - 9 * SS2), (dx + 9 * SS2, yy), (dx, yy + 9 * SS2),
                       (dx - 9 * SS2, yy)], fill=rgb(C["gold"]))
            lt(d, (dx - 24 * SS2, yy), ln, font("cairo", 21, 700), C["ink"], anchor="rm")
        if k == 1:                       # only the front card carries the tools strip
            d.rounded_rectangle([m + 26 * SS2, m + (ch - 56) * SS2, m + (cw - 26) * SS2,
                                 m + (ch - 24) * SS2], radius=16 * SS2, fill=rgb("#EDE4D0"))
            lt(d, (m + cw / 2 * SS2, m + (ch - 40) * SS2), card["tool"], font("cairo", 19, 800),
               C["muted"])
        paste_rot(c, im, cx, cy, rot,
                  shadow=dict(offset=(0, 14), blur=24, alpha=115, color="#04140C"))

    f = font("cairo", 30, 900)
    bw = measure(p["pick"], f)[0] + 96
    c.shape("round", [392 - bw / 2, 1062, 392 + bw / 2, 1128], gradient=GOLD, angle=0, radius=33,
            shadow=dict(offset=(0, 10), blur=18, alpha=120, color="#000000"))
    c.text((392, 1095), p["pick"], f, fill=C["deep"], anchor="mm")
    c.photo(p["photo"], cx=934, bottom=1150, height=520)
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ C3 the sample, respondent by respondent
def inflow_grid(p):
    """A field of respondents: the ones that count are gold, the rest are empty outlines."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=22, cell=175)
    c.glow(540, 760, 430, C["jade"], 95)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=158, size=68)

    cols, rows, step = 9, 5, 94
    gx0 = 540 - (cols - 1) * step / 2
    gy0 = 540
    out = set(p["excluded"])
    for j in range(rows):
        for i in range(cols):
            n = j * cols + i
            x, y = gx0 + i * step, gy0 + j * step
            if n in out:
                c.shape("ellipse", [x - 15, y - 29, x + 15, y + 1], outline="#4E6A5B", width=3)
                c.shape("round", [x - 25, y + 8, x + 25, y + 38], outline="#4E6A5B", width=3,
                        radius=14)
            else:
                c.shape("ellipse", [x - 15, y - 29, x + 15, y + 1], gradient=GOLD_SOFT, angle=45)
                c.shape("round", [x - 25, y + 8, x + 25, y + 38], gradient=GOLD_SOFT, angle=45,
                        radius=14)

    fl = font("cairo", 24, 700)
    pairs = [(p["legend"][0], True), (p["legend"][1], False)]
    widths = [measure(t, fl)[0] + 68 for t, _ in pairs]
    xr = 540 + (sum(widths) + 46) / 2
    for txt, gold in pairs:
        lx, y = xr - 24, 1014
        if gold:
            c.shape("ellipse", [lx - 13, y - 25, lx + 13, y + 1], gradient=GOLD_SOFT, angle=45)
            c.shape("round", [lx - 22, y + 7, lx + 22, y + 33], gradient=GOLD_SOFT, angle=45,
                    radius=12)
        else:
            c.shape("ellipse", [lx - 13, y - 25, lx + 13, y + 1], outline="#4E6A5B", width=3)
            c.shape("round", [lx - 22, y + 7, lx + 22, y + 33], outline="#4E6A5B", width=3,
                    radius=12)
        c.text((lx - 34, y + 6), txt, fl, fill=C["ivory"] if gold else C["mint"], anchor="rm")
        xr -= widths[0 if gold else 1] + 46

    f = font("cairo", 29, 900)
    bw = measure(p["pill"], f)[0] + 96
    c.shape("round", [540 - bw / 2, 1064, 540 + bw / 2, 1126], gradient=GOLD, angle=0, radius=31,
            shadow=dict(offset=(0, 10), blur=18, alpha=120, color="#000000"))
    c.text((540, 1095), p["pill"], f, fill=C["deep"], anchor="mm")
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ C4 the unrolled scroll
def scroll_findings(p):
    """An unrolled scroll with two gold rollers: what the results actually say, and what to do."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=24, cell=160, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=150, size=76, subw=420)

    sx0, sx1, top, bot = 88, 676, 486, 1104
    c.shape("rect", [sx0, top + 28, sx1, bot - 28], gradient=["#FFFDF6", "#F4EBD7"], angle=0,
            shadow=dict(offset=(0, 14), blur=26, alpha=80, color="#6B5C3A"))
    c.shape("rect", [sx0, top + 28, sx0 + 5, bot - 28], fill="#E2D6BB")
    c.shape("rect", [sx1 - 5, top + 28, sx1, bot - 28], fill="#E2D6BB")

    c.text((sx1 - 46, top + 104), p["scroll_title"], font("cairo", 34, 900), fill=C["forest"],
           anchor="rm")
    c.divider((sx0 + sx1) / 2, top + 152, 420)
    for i, item in enumerate(p["items"]):
        yy = top + 232 + i * 128
        c.shape("ellipse", [sx1 - 96, yy - 32, sx1 - 32, yy + 32], gradient=GOLD_SOFT, angle=45,
                shadow=dict(offset=(0, 6), blur=10, alpha=60, color="#6B5C3A"))
        c.text((sx1 - 64, yy + 2), AR_DIGITS[i], font("cairo", 32, 900), fill=C["deep"], anchor="mm")
        c.text((sx1 - 118, yy - 18), item["t"], font("cairo", 29, 900), fill=C["forest"], anchor="rm")
        fs = 23
        while fs > 16 and measure(item["d"], font("cairo", fs, 700))[0] > sx1 - sx0 - 150:
            fs -= 1
        c.text((sx1 - 118, yy + 24), item["d"], font("cairo", fs, 700), fill=C["muted"], anchor="rm")

    for yy in (top + 28, bot - 28):
        c.shape("round", [sx0 - 22, yy - 34, sx1 + 22, yy + 34], gradient=GOLD, angle=90, radius=34,
                shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))
        c.shape("round", [sx0 - 8, yy - 15, sx1 + 8, yy + 15], gradient=GOLD_SOFT, angle=90,
                radius=15)
        c.star8(sx0 - 22, yy, 16, gradient=GOLD_SOFT)
        c.star8(sx1 + 22, yy, 16, gradient=GOLD_SOFT)

    wx, wy = sx0 + 88, bot - 28
    c.shape("ellipse", [wx - 56, wy - 56, wx + 56, wy + 56], gradient=["#C0463F", "#8E2B2B"],
            angle=45, shadow=dict(offset=(0, 8), blur=14, alpha=90, color="#6B5C3A"))
    c.star8(wx, wy, 34, gradient=GOLD_SOFT)
    c.text((wx, wy + 1), p["seal"], font("cairo", 18, 900), fill=C["deep"], anchor="mm")

    c.photo(p["photo"], cx=892, bottom=1150, height=612)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ C5 referee report + stamp
def review_letter(p):
    """The referees' report, tilted on the desk, with the acceptance stamp slapped across it."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=22, cell=168)
    c.glow(470, 760, 410, C["jade"], 100)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=156, size=66)

    lw, lh = 586, 620
    im, d, m = layer(lw, lh)
    grad_rr(im, [m, m, m + lw * SS2, m + lh * SS2], 16 * SS2, ["#FFFFFF", "#F5F0E4"], 90)
    grad_rr(im, [m + 34 * SS2, m + 34 * SS2, m + (lw - 34) * SS2, m + 98 * SS2], 11 * SS2,
            [C["emerald"], C["forest"]], 0)
    lt(d, (m + lw / 2 * SS2, m + 66 * SS2), p["letter_title"], font("cairo", 27, 800), C["ivory"])
    for i, note in enumerate(p["notes"]):
        yy = m + (150 + i * 128) * SS2
        d.rounded_rectangle([m + (lw - 46) * SS2, yy - 6 * SS2, m + (lw - 36) * SS2, yy + 72 * SS2],
                            radius=5 * SS2, fill=rgb(C["red"]))
        lt(d, (m + (lw - 64) * SS2, yy + 20 * SS2), note, font("cairo", 25, 800), C["ink"],
           anchor="rm")
        for k in range(2):
            ww = (lw - 150) * (0.88 if k == 0 else 0.52)
            ly = yy + (52 + k * 24) * SS2
            d.rounded_rectangle([m + (lw - 64) * SS2 - ww * SS2, ly, m + (lw - 64) * SS2,
                                 ly + 11 * SS2], radius=5 * SS2, fill=rgb("#E3DCCF"))
    d.line([(m + 60 * SS2, m + (lh - 62) * SS2), (m + 250 * SS2, m + (lh - 62) * SS2)],
           fill=rgb("#C8BFA8"), width=3 * SS2)
    lt(d, (m + 60 * SS2, m + (lh - 36) * SS2), p["sign"], font("cairo", 19, 700), C["muted"],
       anchor="lm")
    paste_rot(c, im, 430, 768, -4.5,
              shadow=dict(offset=(0, 18), blur=30, alpha=130, color="#04140C"))

    sw, sh = 312, 112
    st, sd, sm = layer(sw, sh)
    sd.rounded_rectangle([sm, sm, sm + sw * SS2, sm + sh * SS2], radius=16 * SS2,
                         outline=rgb(C["gold"]), width=7 * SS2)
    sd.rounded_rectangle([sm + 13 * SS2, sm + 13 * SS2, sm + (sw - 13) * SS2, sm + (sh - 13) * SS2],
                         radius=9 * SS2, outline=rgb(C["gold"]), width=3 * SS2)
    lt(sd, (sm + sw / 2 * SS2, sm + sh / 2 * SS2), p["stamp"], font("cairo", 34, 900), C["gold"])
    paste_rot(c, st, 676, 1008, 11,
              shadow=dict(offset=(0, 8), blur=14, alpha=90, color="#04140C"))

    f = font("cairo", 26, 900)
    xr = W - 66
    for ch in p["chips"]:
        bw = measure(ch, f)[0] + 52
        c.shape("round", [xr - bw, 1082, xr, 1140], gradient=GOLD_SOFT, angle=0, radius=29,
                shadow=dict(offset=(0, 7), blur=12, alpha=90, color="#000000"))
        c.text((xr - bw / 2, 1111), ch, f, fill=C["deep"], anchor="mm")
        xr -= bw + 14
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ C6 the wall calendar
def calendar_plan(p):
    """A month on the wall with the agreed milestones ringed in gold -- a plan you can see."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=110)
    c.girih(alpha=22, cell=172)
    c.glow(360, 760, 400, C["jade"], 95)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=150, size=76, dark=True, subw=408)

    x0, y0, x1 = 76, 492, 702
    rowh, head, wk = 62, 80, 50
    y1 = y0 + head + wk + 5 * rowh + 18
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=22,
            shadow=dict(offset=(0, 18), blur=30, alpha=130, color="#04140C"))
    c.shape("round", [x0, y0, x1, y0 + head], gradient=[C["forest"], C["emerald"]], angle=0,
            radius=22)
    c.shape("rect", [x0, y0 + head - 24, x1, y0 + head], fill=C["forest"])
    c.text((x0 + (x1 - x0) / 2, y0 + head / 2), p["month"], font("cairo", 30, 900),
           fill=C["ivory"], anchor="mm")

    cw = (x1 - x0 - 36) / 7
    cx0 = x1 - 18 - cw / 2                       # RTL: the week starts on the right
    for i, nm in enumerate(p["weekdays"]):
        c.text((cx0 - i * cw, y0 + head + wk / 2), nm, font("cairo", 20, 800), fill=C["muted"],
               anchor="mm")
    marks = {m["day"]: m for m in p["milestones"]}
    day = 1 - p["start_col"]
    for r in range(5):
        for i in range(7):
            n = day + r * 7 + i
            if n < 1 or n > p["days"]:
                continue
            x = cx0 - i * cw
            y = y0 + head + wk + r * rowh + rowh / 2
            if n in marks:
                c.shape("ellipse", [x - 25, y - 25, x + 25, y + 25], gradient=GOLD_SOFT, angle=45,
                        shadow=dict(offset=(0, 5), blur=9, alpha=70, color="#6B5C3A"))
                c.text((x, y + 1), str(n), font("cairo", 24, 900), fill=C["deep"], anchor="mm")
            else:
                c.text((x, y + 1), str(n), font("cairo", 22, 700), fill="#9AA79F", anchor="mm")

    f = font("cairo", 21, 800)
    for k, ms in enumerate(p["milestones"]):
        col, row = k % 2, k // 2
        bx1 = x1 - col * ((x1 - x0) / 2 + 6)
        bx0 = bx1 - ((x1 - x0) / 2 - 6)
        by = y1 + 22 + row * 74
        c.shape("round", [bx0, by, bx1, by + 62], fill=(255, 255, 255, 26), outline=C["gold"],
                width=2, radius=16)
        c.shape("ellipse", [bx1 - 54, by + 14, bx1 - 20, by + 48], gradient=GOLD_SOFT, angle=45)
        c.text((bx1 - 37, by + 32), str(ms["day"]), font("cairo", 19, 900), fill=C["deep"],
               anchor="mm")
        fs = 21
        while fs > 14 and measure(ms["t"], font("cairo", fs, 800))[0] > bx1 - bx0 - 84:
            fs -= 1
        c.text((bx1 - 66, by + 32), ms["t"], font("cairo", fs, 800), fill=C["ivory"], anchor="rm")

    c.photo(p["photo"], cx=896, bottom=1150, height=528)
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ C7 the free-consultation voucher
def pass_ticket(p):
    """A perforated voucher -- torn-ticket notches and all -- carrying the three first steps."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=156, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=150, size=76, subw=424)

    tw, th, perf = 626, 624, 196
    im, d, m = layer(tw, th)
    grad_rr(im, [m, m, m + tw * SS2, m + th * SS2], 26 * SS2, ["#FFFFFF", "#FBF6EA"], 90)
    grad_rr(im, [m, m, m + tw * SS2, m + perf * SS2], 26 * SS2, [C["forest"], C["emerald"]], 110)
    d.rectangle([m, m + (perf - 30) * SS2, m + tw * SS2, m + perf * SS2], fill=rgb(C["emerald"]))
    lt(d, (m + tw / 2 * SS2, m + 68 * SS2), p["stub1"], font("cairo", 28, 800), C["gold_lt"])
    lt(d, (m + tw / 2 * SS2, m + 132 * SS2), p["stub2"], font("cairo", 56, 900), C["ivory"])

    for i, st in enumerate(p["steps"]):
        yy = m + (286 + i * 112) * SS2
        cxd = m + (tw - 74) * SS2
        disc = Image.new("L", im.size, 0)
        ImageDraw.Draw(disc).ellipse([cxd - 38 * SS2, yy - 38 * SS2, cxd + 38 * SS2, yy + 38 * SS2],
                                     fill=255)
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        bb = disc.getbbox()
        g.paste(linear_gradient((bb[2] - bb[0], bb[3] - bb[1]), GOLD_SOFT, 45), bb[:2])
        im.paste(g, (0, 0), disc)
        lt(d, (cxd, yy + 2 * SS2), AR_DIGITS[i], font("cairo", 34, 900), C["deep"])
        lt(d, (cxd - 62 * SS2, yy - 20 * SS2), st["t"], font("cairo", 29, 900), C["forest"],
           anchor="rm")
        lt(d, (cxd - 62 * SS2, yy + 26 * SS2), st["d"], font("cairo", 22, 700), C["muted"],
           anchor="rm")

    for k in range(13):
        bx = m + (56 + k * 40) * SS2
        d.rounded_rectangle([bx, m + (th - 58) * SS2, bx + (9 if k % 3 else 17) * SS2,
                             m + (th - 24) * SS2], radius=4 * SS2, fill=rgb("#DCD1B6"))
    # the perforation, and the two notches torn out of the edges
    for k in range(16):
        dx = m + (38 + k * 36) * SS2
        d.rounded_rectangle([dx, m + (perf + 22) * SS2, dx + 20 * SS2, m + (perf + 26) * SS2],
                            radius=2 * SS2, fill=rgb("#D9CFB6"))
    for ex in (m, m + tw * SS2):
        d.ellipse([ex - 27 * SS2, m + (perf - 3) * SS2, ex + 27 * SS2, m + (perf + 51) * SS2],
                  fill=(0, 0, 0, 0))
    paste_rot(c, im, 390, 788, 0,
              shadow=dict(offset=(0, 18), blur=30, alpha=95, color="#6B5C3A"))

    c.photo(p["photo"], cx=892, bottom=1150, height=584)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "lens_focus": lens_focus,
    "method_fan": method_fan,
    "inflow_grid": inflow_grid,
    "scroll_findings": scroll_findings,
    "review_letter": review_letter,
    "calendar_plan": calendar_plan,
    "pass_ticket": pass_ticket,
})


# ======================================================== batch-04 templates (week 4)
# Week 3's heroes were physical objects with their own edge. This week the hero is an
# *instrument a researcher actually reads*: a conceptual model on a drafting sheet, a
# database search over a wall of journal spines, an abstract broken into its five moves,
# a column chart growing straight out of its own data table, and a reach constellation.
# Nothing from weeks 1-3 is reused. Two helpers are new: a left-pointing gold arrow (the
# direction an Arabic reader follows an effect) and a dashed gold connector.

def arrow_l(c, x_from, x_to, y, stops=GOLD, width=5, head=22):
    """A gold arrow running right-to-left -- the way an Arabic reader follows an effect."""
    c.shape("rect", [x_to + head - 2, y - width / 2, x_from, y + width / 2], gradient=stops, angle=0)
    c.shape("poly", [(x_to, y), (x_to + head, y - head * 0.62), (x_to + head, y + head * 0.62)],
            gradient=stops, angle=0)


def dashed(c, pts, color=None, width=3, dash=14, gap=10):
    """A dashed polyline, for a connector that is implied rather than measured."""
    col = color or C["gold"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        n = max(int(seg // (dash + gap)), 1)
        for i in range(n + 1):
            a = i * (dash + gap) / seg
            b = min(a + dash / seg, 1.0)
            if a >= 1:
                break
            c.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a),
                    (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], col, width)


def chip(c, cx, cy, text, f, fill=None, gradient=None, fg="#FFFFFF", padx=26, h=56,
         outline=None, ow=2, shadow=None):
    """A rounded label sized to its own text. Returns its half-width."""
    hw = measure(text, f)[0] / 2 + padx
    c.shape("round", [cx - hw, cy - h / 2, cx + hw, cy + h / 2], fill=fill, gradient=gradient,
            angle=0, radius=h / 2, outline=outline, width=ow, shadow=shadow)
    c.text((cx, cy + 1), text, f, fill=fg, anchor="mm")
    return hw


# ------------------------------------------------------------------ D1 the study's model
def model_board(p):
    """The conceptual model on a drafting sheet: three boxes, gold arrows carrying the
    numbered hypotheses, and the moderator hanging off the path it changes."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=24, cell=162, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=150, size=74, subw=760)

    bx0, by0, bx1, by1 = 64, 506, W - 64, 1124
    c.shape("round", [bx0, by0, bx1, by1], fill="#FFFFFF", radius=26,
            shadow=dict(offset=(0, 16), blur=30, alpha=90, color="#6B5C3A"))
    c.dots(bx0 + 30, by0 + 30, 29, 17, gap=32, r=1.8, color="#B6AB8E", alpha=130)
    c.shape("round", [bx0 + 14, by0 + 14, bx1 - 14, by1 - 14], outline=C["sand"], width=2, radius=18)

    nw, nh, ny = 230, 142, 600
    xs = [(715, 945), (425, 655), (135, 365)]          # independent, mediator, dependent
    looks = [dict(gradient=[C["emerald"], C["deep"]], fg=C["ivory"], sub=C["mint"]),
             dict(gradient=GOLD, fg=C["deep"], sub="#5C4714"),
             dict(gradient=[C["night"], C["forest"]], fg=C["ivory"], sub=C["mint"])]
    for (x0, x1), look, node in zip(xs, looks, p["nodes"]):
        c.shape("round", [x0, ny, x1, ny + nh], gradient=look["gradient"], angle=120, radius=20,
                shadow=dict(offset=(0, 10), blur=18, alpha=85, color="#6B5C3A"))
        c.shape("round", [x0 + 8, ny + 8, x1 - 8, ny + nh - 8], outline=C["gold_lt"], width=1.6, radius=14)
        fs = 32
        while fs > 22 and measure(node["role"], font("cairo", fs, 900))[0] > nw - 36:
            fs -= 1
        c.text(((x0 + x1) / 2, ny + 52), node["role"], font("cairo", fs, 900), fill=look["fg"], anchor="mm")
        fs = 24
        while fs > 17 and measure(node["example"], font("cairo", fs, 700))[0] > nw - 28:
            fs -= 1
        c.text(((x0 + x1) / 2, ny + 100), node["example"], font("cairo", fs, 700), fill=look["sub"], anchor="mm")

    fh = font("cairo", 25, 900)
    for xa, xb, lab in ((715, 655, p["h1"]), (425, 365, p["h2"])):
        arrow_l(c, xa - 2, xb + 2, ny + nh / 2)
        chip(c, (xa + xb) / 2, ny - 44, lab, fh, fill=C["ivory"], fg=C["gold_dk"],
             outline=C["gold"], ow=2, padx=18, h=48)

    mx0, mx1, my = 570, 800, 876
    c.shape("round", [mx0, my, mx1, my + 118], fill=C["cream"], radius=18,
            outline=C["gold"], width=2.4,
            shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))
    c.text(((mx0 + mx1) / 2, my + 40), p["mod"]["role"], font("cairo", 28, 900), fill=C["forest"], anchor="mm")
    fs = 22
    while fs > 16 and measure(p["mod"]["example"], font("cairo", fs, 700))[0] > 206:
        fs -= 1
    c.text(((mx0 + mx1) / 2, my + 80), p["mod"]["example"], font("cairo", fs, 700), fill=C["muted"], anchor="mm")
    dashed(c, [(685, my - 6), (685, ny + nh / 2 + 26)], width=3.4)
    c.diamond(685, ny + nh / 2 + 22, 9, gradient=GOLD_SOFT)
    chip(c, 766, my - 44, p["h3"], fh, fill=C["ivory"], fg=C["gold_dk"], outline=C["gold"], ow=2, padx=16, h=46)

    chip(c, 540, 1060, p["note"], font("cairo", 29, 800), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], h=62, padx=34, shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))

    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ D2 database search
def shelf_search(p):
    """A search field over a wall of journal spines: three come forward, the rest stay dim --
    what a database filter actually does to a reading list."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=26, cell=168)
    c.glow(700, 700, 360, C["jade"], 60)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=150, size=74, dark=True, subw=620)

    sx0, sx1, sy = 330, W - 64, 502
    c.shape("round", [sx0, sy, sx1, sy + 88], fill=C["ivory"], radius=44,
            shadow=dict(offset=(0, 12), blur=22, alpha=110, color="#04140C"))
    gx, gy = sx1 - 52, sy + 44
    c.ring(gx, gy, 19, 5, stops=GOLD, angle=40)
    c.line([(gx - 13, gy + 13), (gx - 24, gy + 24)], C["gold_dk"], 6)
    fs = 30
    while fs > 21 and measure(p["query"], font("cairo", fs, 800))[0] > sx1 - sx0 - 140:
        fs -= 1
    c.text((sx1 - 86, gy + 1), p["query"], font("cairo", fs, 800), fill=C["ink"], anchor="rm")

    shx0, shy1 = 352, 1010
    n = len(p["spines"])
    sw, gap = 52, 12
    total = n * sw + (n - 1) * gap
    start = shx0 + (sx1 - 10 - shx0 - total) / 2
    for i, sp in enumerate(p["spines"]):
        x0 = start + i * (sw + gap)
        hit = bool(sp)
        h = 330 if hit else 258
        lift = 26 if hit else 0
        y0 = shy1 - lift - h
        if hit:
            c.shape("round", [x0, y0, x0 + sw, shy1 - lift], gradient=GOLD, angle=110, radius=8,
                    shadow=dict(offset=(0, 10), blur=18, alpha=110, color="#04140C"))
            c.shape("round", [x0 + 6, y0 + 14, x0 + sw - 6, shy1 - lift - 14], outline=C["deep"], width=1.6, radius=4)
            c.shape("ellipse", [x0 + sw / 2 - 15, y0 - 38, x0 + sw / 2 + 15, y0 - 8], fill=C["jade"])
            c.text((x0 + sw / 2, y0 - 22), "✓", font("latin", 17), fill="#FFFFFF", anchor="mm")
        else:
            c.shape("round", [x0, y0, x0 + sw, shy1], fill=(251, 248, 241, 46), radius=8,
                    outline=(251, 248, 241, 110), width=1.6)
            c.shape("rect", [x0 + 10, y0 + 26, x0 + sw - 10, y0 + 30], fill=(251, 248, 241, 90))
    c.shape("round", [shx0 - 14, shy1 + 6, sx1 - 2, shy1 + 24], gradient=GOLD, angle=100, radius=8)

    fc = font("cairo", 25, 800)
    cy = 1082
    xr = sx1 - 4
    for t in p["filters"]:
        hw = measure(t, fc)[0] / 2 + 24
        chip(c, xr - hw, cy, t, fc, fill=(200, 160, 46, 46), fg=C["gold_lt"],
             outline=C["gold"], ow=1.8, padx=24, h=52)
        xr -= 2 * hw + 14

    c.photo(p["photo"], cx=168, bottom=1150, height=534)
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ D3 the abstract
def abstract_frame(p):
    """One page with five moves colour-coded down its margin: the only part of a thesis
    every reader reads, taken apart line by line."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=95)
    c.girih(alpha=26, cell=150, color=C["gold"])
    c.paper_noise(4)
    c.lockup(W - 66, 96, size=94)
    head_center(c, p, y0=146, size=62, dark=False, maxw=900)

    px0, py0, px1, py1 = 148, 452, 932, 1042
    c.shape("round", [px0, py0, px1, py1], fill="#FFFFFF", radius=20,
            shadow=dict(offset=(0, 16), blur=30, alpha=95, color="#6B5C3A"))
    c.shape("round", [px1 - 58, py0 + 14, px1 - 14, py1 - 14], gradient=GOLD, angle=120, radius=14)
    c.text((px1 - 94, py0 + 52), p["page_title"], font("cairo", 34, 900), fill=C["forest"], anchor="rm")
    c.shape("rect", [px0 + 36, py0 + 80, px1 - 94, py0 + 84], fill=C["sand"])

    cols = [C["red"], C["gold_dk"], C["jade"], C["emerald"], C["forest"]]
    fp = font("cairo", 26, 900)
    y = py0 + 118
    for i, part in enumerate(p["parts"]):
        col = cols[i % len(cols)]
        c.shape("ellipse", [px1 - 44, y + 14, px1 - 28, y + 30], fill=col)
        hw = measure(part["tag"], fp)[0] / 2 + 22
        c.shape("round", [px1 - 94 - 2 * hw, y, px1 - 94, y + 44], fill=col, radius=22)
        c.text((px1 - 94 - hw, y + 23), part["tag"], fp, fill="#FFFFFF", anchor="mm")
        fs = 25
        while fs > 17 and measure(part["line"], font("cairo", fs, 700))[0] > px1 - 118 - 2 * hw - px0 - 40:
            fs -= 1
        c.text((px1 - 110 - 2 * hw, y + 23), part["line"], font("cairo", fs, 700), fill=C["ink"], anchor="rm")
        y += 66

    c.shape("rect", [px0 + 36, y + 6, px1 - 36, y + 9], fill=C["sand"])
    fk = font("cairo", 24, 800)
    c.text((px1 - 40, y + 50), p["kw_label"], fk, fill=C["muted"], anchor="rm")
    xr = px1 - 40 - measure(p["kw_label"], fk)[0] - 22
    for t in p["keywords"]:
        hw = measure(t, fk)[0] / 2 + 20
        c.shape("round", [xr - 2 * hw, y + 28, xr, y + 72], fill=C["cream"],
                outline=C["gold"], width=1.8, radius=22)
        c.text((xr - hw, y + 51), t, fk, fill=C["gold_dk"], anchor="mm")
        xr -= 2 * hw + 12

    seal(c, 168, 1096, 62, p["seal1"], p["seal2"], light=True)
    chip(c, 540, 1100, p["note"], font("cairo", 28, 800), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], h=60, padx=32, shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ D4 secondary data
def ledger_chart(p):
    """A column chart growing straight out of the table it was computed from: the whole
    point of secondary data is that the numbers already exist."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["forest"]], angle=110)
    c.girih(alpha=24, cell=174)
    c.glow(720, 640, 340, C["jade"], 55)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=150, size=74, dark=True, subw=600)

    gx0, gx1, base = 338, W - 70, 772
    bars = p["bars"]
    n = len(bars)
    bw = (gx1 - gx0 - (n - 1) * 18) / n
    tops = []
    for i, v in enumerate(bars):
        x0 = gx0 + i * (bw + 18)
        h = 56 + v * 212
        y0 = base - h
        tops.append((x0 + bw / 2, y0))
        if i >= n - 3:
            c.shape("round", [x0, y0, x0 + bw, base], gradient=GOLD, angle=110, radius=8,
                    shadow=dict(offset=(0, 8), blur=14, alpha=110, color="#04140C"))
        else:
            c.shape("round", [x0, y0, x0 + bw, base], fill=(46, 139, 87, 115), radius=8,
                    outline=(200, 160, 46, 150), width=1.8)
    c.line([(x, y - 16) for x, y in tops], C["gold_lt"], 3)
    for x, y in tops:
        c.diamond(x, y - 16, 6, gradient=GOLD_SOFT)
    c.shape("rect", [gx0 - 12, base, gx1 + 4, base + 6], gradient=GOLD, angle=0)

    tx0, ty0, tx1, ty1 = 338, base + 26, W - 70, base + 212
    c.shape("round", [tx0, ty0, tx1, ty1], fill=C["ivory"], radius=14,
            shadow=dict(offset=(0, 10), blur=18, alpha=110, color="#04140C"))
    c.shape("round", [tx0, ty0, tx1, ty0 + 44], fill=C["sand"], radius=14)
    c.shape("rect", [tx0, ty0 + 30, tx1, ty0 + 44], fill=C["sand"])
    cw = (tx1 - tx0) / 4
    for k in range(1, 4):
        c.shape("rect", [tx0 + k * cw - 1, ty0, tx0 + k * cw + 1, ty1], fill="#E3DAC6")
    for k in range(4):
        c.shape("round", [tx1 - (k + 1) * cw + 18, ty0 + 14, tx1 - k * cw - 18, ty0 + 30],
                fill=C["gold_dk"], radius=8)
    for r in range(4):
        yy = ty0 + 62 + r * 32
        for k in range(4):
            wdt = (cw - 46) * (0.9 if (r + k) % 3 else 0.55)
            c.shape("round", [tx1 - k * cw - 22 - wdt, yy, tx1 - k * cw - 22, yy + 14],
                    fill="#CFC6B2", radius=7)

    fc = font("cairo", 24, 800)
    xr = tx1
    for t in p["sources"]:
        hw = measure(t, fc)[0] / 2 + 22
        chip(c, xr - hw, 1068, t, fc, fill=(200, 160, 46, 46), fg=C["gold_lt"],
             outline=C["gold"], ow=1.8, padx=22, h=50)
        xr -= 2 * hw + 12

    c.photo(p["photo"], cx=170, bottom=1150, height=560)
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ D5 reach constellation
def reach_map(p):
    """Eight capitals on one gold ring around the emblem: the academy is wherever the
    researcher is."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["emerald"], C["forest"], C["deep"]], angle=125)
    c.girih(alpha=28, cell=160)
    c.glow(540, 780, 420, C["jade"], 70)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=146, size=60, dark=True, maxw=900)

    cx, cy, R = 540, 778, 240
    for rr, al in ((R + 46, 60), (R, 110), (R - 52, 50)):
        c.ring(cx, cy, rr, 1.6, stops=[C["gold_dk"], C["gold"], C["gold_dk"]], angle=30)
    places = p["places"]
    fp = font("cairo", 27, 800)
    for i, name in enumerate(places):
        a = math.radians(-90 + i * (360 / len(places)))
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        dashed(c, [(cx + 132 * math.cos(a), cy + 132 * math.sin(a)),
                   (cx + (R - 36) * math.cos(a), cy + (R - 36) * math.sin(a))],
               color=C["gold_lt"], width=2.4, dash=10, gap=9)
        chip(c, px, py, name, fp, gradient=[C["ivory"], C["cream"]], fg=C["forest"], h=58, padx=24,
             shadow=dict(offset=(0, 8), blur=14, alpha=110, color="#04140C"))
        c.star8(px, py - 40, 9, gradient=GOLD_SOFT)

    c.shape("ellipse", [cx - 126, cy - 126, cx + 126, cy + 126], gradient=[C["night"], C["deep"]],
            angle=110, shadow=dict(offset=(0, 14), blur=26, alpha=130, color="#04140C"))
    c.ring(cx, cy, 126, 7, stops=GOLD, angle=35)
    c.logo(cx, cy - 34, 128)
    c.text((cx, cy + 62), p["core"], font("cairo", 32, 900), fill=C["gold_lt"], anchor="mm")

    chip(c, 540, 1098, p["note"], font("cairo", 29, 800), gradient=GOLD, fg=C["deep"], h=62, padx=34,
         shadow=dict(offset=(0, 8), blur=14, alpha=110, color="#04140C"))
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


TEMPLATES.update({
    "model_board": model_board,
    "shelf_search": shelf_search,
    "abstract_frame": abstract_frame,
    "ledger_chart": ledger_chart,
    "reach_map": reach_map,
})


# ======================================================== batch-05 templates (week 5)
# Week 4's heroes were instruments a researcher reads. This week every hero is a *threshold
# the work has to cross*: a title carved into a mihrab cartouche, three lit pillars holding
# a study up, a reliability scale with an accepted line on it, an interview waveform turning
# into themes, two journal gates (one gold, one flagged), a bound volume with its own index,
# and a closed revision loop. Nothing from weeks 1-4 is reused. Four helpers are new:
# a dot leader, a waveform, a ring arrow and a fluted column.

def leader(c, x_from, x_to, y, color=None, r=2.0, gap=14):
    """Dot leader between a table-of-contents entry and its page number."""
    col = color or C["sand"]
    x = min(x_from, x_to)
    while x <= max(x_from, x_to):
        c.shape("ellipse", [x - r, y - r, x + r, y + r], fill=col)
        x += gap


def waveform(c, x0, x1, cy, n=34, h_max=120, seed=5, lit=(10, 23)):
    """An audio waveform: bars of pseudo-random height, the coded stretch in gold foil.
    `lit` is the half-open bar range that reads as 'this part has been coded'."""
    step = (x1 - x0) / n
    bw = step * 0.52
    for i in range(n):
        q = (math.sin(i * 1.27 + seed) * 0.5 + math.sin(i * 0.41 + seed * 2) * 0.5)
        hh = h_max * (0.22 + 0.78 * abs(q))
        cx = x0 + step * (i + 0.5)
        on = lit[0] <= i < lit[1]
        c.shape("round", [cx - bw / 2, cy - hh / 2, cx + bw / 2, cy + hh / 2],
                gradient=GOLD if on else None, fill=None if on else C["sand"],
                angle=90, radius=bw / 2)


def ring_arrow(c, cx, cy, r, deg, size=20, stops=GOLD):
    """A triangular head sitting on a ring, pointing the way round."""
    a = math.radians(deg)
    px, py = cx + r * math.cos(a), cy + r * math.sin(a)
    t = a - math.pi / 2                      # tangent, anticlockwise -- the way Arabic turns
    tip = (px + size * math.cos(t), py + size * math.sin(t))
    b1 = (px + size * 0.62 * math.cos(t + 2.3), py + size * 0.62 * math.sin(t + 2.3))
    b2 = (px + size * 0.62 * math.cos(t - 2.3), py + size * 0.62 * math.sin(t - 2.3))
    c.shape("poly", [tip, b1, b2], gradient=stops, angle=30)


def column(c, cx, top, bottom, w=200, cap=46, dark=True):
    """A fluted column: gold capital, emerald shaft with foil flutes, gold foot."""
    hw = w / 2
    c.shape("round", [cx - hw - 16, top - cap, cx + hw + 16, top], gradient=GOLD, angle=0,
            radius=10, shadow=dict(offset=(0, 10), blur=18, alpha=90, color="#04140C"))
    c.shape("rect", [cx - hw, top, cx + hw, bottom],
            gradient=[C["emerald"], C["forest"], C["deep"]], angle=0)
    for k in range(5):
        fx = cx - hw + 22 + k * (w - 44) / 4
        c.shape("rect", [fx - 1.6, top + 16, fx + 1.6, bottom - 16], fill=C["gold_dk"], opacity=150)
    c.shape("round", [cx - hw - 20, bottom - 8, cx + hw + 20, bottom + 24], gradient=GOLD,
            angle=0, radius=8)


# ------------------------------------------------------------------ E1 the title, carved
def title_cartouche(p):
    """A vague title struck out on a paper strip, and the sharpened one carved inside a
    mihrab cartouche of gold foil -- the one object on the page that catches the light."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=158, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=138, size=64, maxw=940, subw=880)

    # the title as it arrives: wide, unsearchable, struck through
    sx0, sx1, sy = 70, 640, 428
    c.shape("round", [sx0, sy, sx1, sy + 78], fill=C["sand"], radius=16,
            shadow=dict(offset=(0, 6), blur=12, alpha=50, color="#6B5C3A"))
    fs = 27
    while fs > 17 and measure(p["vague"], font("cairo", fs, 700))[0] > sx1 - sx0 - 56:
        fs -= 1
    fv = font("cairo", fs, 700)
    c.text((sx1 - 26, sy + 40), p["vague"], fv, fill="#857E68", anchor="rm")
    vw = measure(p["vague"], fv)[0]
    c.shape("rect", [sx1 - 26 - vw, sy + 37, sx1 - 26, sy + 42], fill=C["red"])
    c.text((sx0 + 24, sy + 40), p["vague_tag"], font("cairo", 21, 800), fill=C["red"], anchor="lm")

    # the cartouche
    ax0, ax1, ay0, ay1 = 70, 640, 538, 1070
    c.shape("poly", arch_path(ax0 - 13, ay0 - 13, ax1 + 13, ay1), gradient=GOLD, angle=20,
            shadow=dict(offset=(0, 18), blur=32, alpha=90, color="#6B5C3A"))
    c.shape("poly", arch_path(ax0, ay0, ax1, ay1), gradient=[C["forest"], C["deep"]], angle=110)
    c.shape("poly", arch_path(ax0 + 15, ay0 + 16, ax1 - 15, ay1 - 15), outline=C["gold_lt"], width=1.6)
    mid = (ax0 + ax1) / 2
    c.star8(mid, ay0 + 112, 28, gradient=GOLD_SOFT)
    c.star8(mid, ay0 + 112, 11, fill=C["deep"])
    c.text((mid, ay0 + 184), p["carved_tag"], font("cairo", 24, 800), fill=C["gold_lt"], anchor="mm")

    y = ay0 + 238
    for i, line in enumerate(p["carved"]):
        fs = 39
        while fs > 22 and measure(line, font("cairo", fs, 900))[0] > ax1 - ax0 - 120:
            fs -= 1
        f = font("cairo", fs, 900)
        if i == 0:
            gold_text(c, (mid, y), line, f, anchor="ma", shadow=False)
        else:
            c.text((mid, y), line, f, fill=C["ivory"], anchor="ma")
        y += fs * 1.30

    fchip = font("cairo", 22, 800)
    xs = [mid + 176, mid, mid - 176]
    for x, tag in zip(xs, p["added"]):
        chip(c, x, ay1 - 48, tag, fchip, fill=C["gold_lt"], fg="#5C4714", padx=14, h=46)

    c.photo(p["photo"], cx=876, bottom=1152, height=556)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E2 what holds a study up
def justify_pillars(p):
    """Three lit columns on one plinth: the parts of chapter one that a committee actually
    weighs. The light falls on the capitals, so the eye lands on the three labels."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["forest"]], angle=108)
    c.girih(alpha=22, cell=172)
    c.glow(540, 760, 430, C["jade"], 80)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=152, size=62, dark=True, maxw=920)

    plinth_y = 1032
    xs = (808, 540, 272)          # RTL: the first pillar stands on the right
    tops = (626, 584, 642)
    for cx, top, pill in zip(xs, tops, p["pillars"]):
        c.glow(cx, top - 10, 118, C["gold_lt"], 54)
        column(c, cx, top, plinth_y, w=198, cap=46)
        fs = 26
        while fs > 18 and measure(pill["label"], font("cairo", fs, 900))[0] > 206:
            fs -= 1
        c.text((cx, top - 23), pill["label"], font("cairo", fs, 900), fill=C["deep"], anchor="mm")
        c.text((cx, top + 70), pill["num"], font("cairo", 60, 900), fill=C["gold_lt"], anchor="mm")
        c.shape("rect", [cx - 42, top + 116, cx + 42, top + 119], fill=C["gold_dk"])
        yy = top + 144
        for line in pill["lines"]:
            fs = 23
            while fs > 15 and measure(line, font("cairo", fs, 700))[0] > 172:
                fs -= 1
            c.text((cx, yy), line, font("cairo", fs, 700), fill=C["mint"], anchor="ma")
            yy += fs * 1.62

    c.shape("round", [78, plinth_y + 18, W - 78, plinth_y + 62], gradient=GOLD, angle=0, radius=10,
            shadow=dict(offset=(0, 10), blur=20, alpha=90, color="#04140C"))
    c.text((540, plinth_y + 40), p["plinth"], font("cairo", 27, 900), fill=C["deep"], anchor="mm")
    c.text((540, plinth_y + 94), p["note"], font("cairo", 25, 800), fill=C["gold_lt"], anchor="ma")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E3 the reliability line
def alpha_scale(p):
    """One long scale with the accepted line marked on it. The gold needle at 0.70 is the
    focal point: the single number that decides whether an instrument can be used at all."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=118)
    c.girih(alpha=24, cell=166)
    c.glow(540, 620, 360, C["jade"], 62)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=146, size=66, dark=True, maxw=930, subw=880)

    bx0, bx1, by = 92, 988, 592
    bh = 78
    stops = [(0.00, 0.33, C["red"], p["zones"][0]), (0.33, 0.50, C["gold_dk"], p["zones"][1]),
             (0.50, 0.67, C["jade"], p["zones"][2]), (0.67, 1.00, C["gold"], p["zones"][3])]
    c.shape("round", [bx0 - 5, by - bh / 2 - 5, bx1 + 5, by + bh / 2 + 5], gradient=GOLD, angle=0,
            radius=bh / 2 + 5, shadow=dict(offset=(0, 12), blur=22, alpha=95, color="#04140C"))
    for a, b, col, lab in stops:
        xa, xb = bx0 + (bx1 - bx0) * a, bx0 + (bx1 - bx0) * b
        c.shape("rect", [xa, by - bh / 2, xb, by + bh / 2], fill=col)
        fs = 24
        while fs > 15 and measure(lab, font("cairo", fs, 900))[0] > xb - xa - 18:
            fs -= 1
        c.text(((xa + xb) / 2, by + 2), lab, font("cairo", fs, 900),
               fill=C["deep"] if col in (C["gold"], C["jade"]) else C["ivory"], anchor="mm")
    # round the two outer ends back off
    c.shape("round", [bx0, by - bh / 2, bx1, by + bh / 2], outline=C["deep"], width=2,
            radius=bh / 2)
    for a, t in zip((0.0, 0.33, 0.50, 0.67, 1.0), p["ticks"]):
        x = bx0 + (bx1 - bx0) * a
        c.shape("rect", [x - 1.5, by + bh / 2 + 8, x + 1.5, by + bh / 2 + 24], fill=C["gold_lt"])
        c.text((x, by + bh / 2 + 32), t, font("latin", 21), fill=C["gold_lt"], anchor="ma")

    nx = bx0 + (bx1 - bx0) * 0.50
    chip(c, nx, by - 108, p["marker"], font("cairo", 26, 900), gradient=GOLD, fg=C["deep"],
         padx=26, h=58, shadow=dict(offset=(0, 8), blur=14, alpha=85, color="#04140C"))
    c.shape("poly", [(nx, by - bh / 2 - 8), (nx - 17, by - 72), (nx + 17, by - 72)],
            gradient=GOLD, angle=90)

    ty = 712
    for i, tile in enumerate(p["tiles"]):
        tx0 = 92 + (2 - i) * 302        # RTL: tile 1 on the right
        tx1 = tx0 + 296
        c.shape("round", [tx0, ty, tx1, ty + 168], fill=C["deep"], radius=20, opacity=225,
                outline=C["gold_dk"], width=1.8)
        c.shape("ellipse", [tx1 - 76, ty - 22, tx1 - 32, ty + 22], gradient=GOLD_SOFT, angle=45)
        c.text((tx1 - 54, ty + 2), tile["num"], font("cairo", 26, 900), fill=C["deep"], anchor="mm")
        fs = 27
        while fs > 18 and measure(tile["title"], font("cairo", fs, 900))[0] > 256:
            fs -= 1
        c.text((tx1 - 22, ty + 66), tile["title"], font("cairo", fs, 900), fill=C["gold_lt"], anchor="ra")
        fs = 21
        while fs > 14 and measure(tile["body"], font("cairo", fs, 700))[0] > 256:
            fs -= 1
        c.text((tx1 - 22, ty + 112), tile["body"], font("cairo", fs, 700), fill=C["mint"], anchor="ra")

    c.photo(p["photo"], box=(0, 898, W, 1150), cx=0.5, bottom=0.10, fade_top=0.34, shadow=False)
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E4 the interview, coded
def interview_wave(p):
    """A recorded interview drawn as its own waveform, the coded stretch picked out in gold
    foil, with the quote above it and the themes it produced listed below."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=96)
    c.girih(alpha=24, cell=154, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=136, size=62, maxw=940, subw=860)

    qx0, qx1, qy = 70, 646, 452
    c.shape("round", [qx0, qy, qx1, qy + 174], fill="#FFFFFF", radius=22,
            shadow=dict(offset=(0, 14), blur=26, alpha=80, color="#6B5C3A"))
    c.shape("rect", [qx1 - 8, qy + 16, qx1 - 2, qy + 158], gradient=GOLD, angle=90)
    c.text((qx1 - 34, qy + 6), "”", font("latin", 58), fill=C["gold"], anchor="ra")
    yy = qy + 58
    for line in p["quote"]:
        fs = 25
        while fs > 17 and measure(line, font("cairo", fs, 700))[0] > qx1 - qx0 - 76:
            fs -= 1
        c.text((qx1 - 34, yy), line, font("cairo", fs, 700), fill=C["ink"], anchor="ra")
        yy += fs * 1.5
    c.text((qx0 + 24, qy + 148), p["speaker"], font("cairo", 20, 800), fill=C["muted"], anchor="lm")

    wy = 722
    c.shape("rect", [78, wy - 1.4, 648, wy + 1.4], fill=C["sand"])
    waveform(c, 82, 644, wy, n=32, h_max=118, seed=4, lit=(9, 21))
    c.text((648, wy + 76), p["wave_tag"], font("cairo", 22, 800), fill=C["gold_dk"], anchor="ra")

    fy = font("cairo", 27, 800)
    for i, step in enumerate(p["steps"]):
        bullet_row(c, 646, 866 + i * 64, step, fy, C["forest"], gap=46)

    chip(c, 358, 1062, p["pill"], font("cairo", 29, 900), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], padx=32, h=64, shadow=dict(offset=(0, 10), blur=18, alpha=70, color="#6B5C3A"))

    c.photo(p["photo"], cx=880, bottom=1152, height=566)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E5 two gates
def journal_gate(p):
    """Two doorways: the flagged one on the left, and on the right -- where an Arabic reader
    looks first -- the gold mihrab with the four Scopus quartiles set inside it."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=104)
    c.girih(alpha=22, cell=176)
    c.glow(786, 760, 330, C["gold"], 54)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=146, size=60, dark=True, maxw=920)

    ay0, ay1 = 492, 1080
    # the flagged journal, left
    lx0, lx1 = 70, 500
    c.shape("poly", arch_path(lx0, ay0, lx1, ay1), fill="#0A2115")
    c.shape("poly", arch_path(lx0, ay0, lx1, ay1), outline=C["red"], width=3)
    c.text(((lx0 + lx1) / 2, ay0 + 108), "✕", font("latin", 58), fill=C["red"], anchor="mm")
    chip(c, (lx0 + lx1) / 2, 462, p["bad_tag"], font("cairo", 25, 900), fill=C["red"],
         fg="#FFFFFF", padx=24, h=54)
    yy = ay0 + 232
    for line in p["bad"]:
        fs = 23
        while fs > 15 and measure(line, font("cairo", fs, 800))[0] > lx1 - lx0 - 70:
            fs -= 1
        c.text(((lx0 + lx1) / 2, yy), line, font("cairo", fs, 800), fill=C["red_lt"], anchor="ma")
        yy += fs * 2.35
    c.text(((lx0 + lx1) / 2, ay1 - 98), p["bad_note"], font("cairo", 23, 800),
           fill="#9A7070", anchor="ma")

    # the indexed journal, right
    rx0, rx1 = 580, 1010
    c.shape("poly", arch_path(rx0 - 13, ay0 - 13, rx1 + 13, ay1), gradient=GOLD, angle=20,
            shadow=dict(offset=(0, 18), blur=34, alpha=95, color="#04140C"))
    c.shape("poly", arch_path(rx0, ay0, rx1, ay1), gradient=[C["forest"], C["deep"]], angle=112)
    c.shape("poly", arch_path(rx0 + 14, ay0 + 15, rx1 - 14, ay1 - 14), outline=C["gold_lt"], width=1.6)
    chip(c, (rx0 + rx1) / 2, 462, p["good_tag"], font("cairo", 25, 900), gradient=GOLD,
         fg=C["deep"], padx=24, h=54)
    mid = (rx0 + rx1) / 2
    c.star8(mid, ay0 + 104, 26, gradient=GOLD_SOFT)
    c.text((mid, ay0 + 176), p["index_label"], font("latin", 26), fill=C["gold_lt"], anchor="ma")
    for i, q in enumerate(p["quartiles"]):
        qx = mid + (96 if i % 2 == 0 else -96)
        qy = ay0 + 288 + (i // 2) * 128
        c.shape("round", [qx - 62, qy - 46, qx + 62, qy + 46], gradient=GOLD_SOFT, angle=40,
                radius=16, shadow=dict(offset=(0, 8), blur=14, alpha=80, color="#04140C"))
        c.text((qx, qy + 2), q, font("latin", 38), fill=C["deep"], anchor="mm")
    c.text((mid, ay1 - 96), p["index_note"], font("cairo", 23, 800), fill=C["mint"], anchor="ma")

    chip(c, 540, 1128, p["pill"], font("cairo", 28, 900), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], padx=30, h=60, outline=C["gold"], ow=1.8)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E6 the bound volume
def binding_spine(p):
    """The thesis as the committee receives it: bound, gold-spined, and opened on its own
    index with the dot leaders running to the page numbers."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=122)
    c.girih(alpha=24, cell=168)
    c.glow(380, 760, 340, C["jade"], 58)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=142, size=66, dark=True, maxw=940, subw=880)

    px0, px1, py0, py1 = 118, 648, 448, 1074
    c.shape("round", [px0 - 10, py0 + 10, px1, py1], fill="#CFC3A4", radius=10)   # page stack
    c.shape("round", [px0 - 5, py0 + 5, px1, py1 - 5], fill="#E6DCC2", radius=10)
    c.shape("round", [px0, py0, px1, py1], fill=C["ivory"], radius=10,
            shadow=dict(offset=(0, 18), blur=32, alpha=100, color="#04140C"))
    # the bound edge: gold foil spine on the right, the way an Arabic book is bound
    c.shape("rect", [px1 - 64, py0, px1, py1], gradient=[C["gold_dk"], C["gold"], C["gold_lt"]],
            angle=0)
    for yy in (py0 + 110, (py0 + py1) / 2, py1 - 110):
        c.shape("rect", [px1 - 60, yy - 3, px1 - 4, yy + 3], fill=C["deep"], opacity=150)
    c.shape("rect", [px1 - 66, py0, px1 - 62, py1], fill="#6B5C3A", opacity=170)

    c.text((px1 - 94, py0 + 34), p["page_title"], font("cairo", 31, 900), fill=C["forest"], anchor="ra")
    c.shape("rect", [px0 + 34, py0 + 92, px1 - 94, py0 + 95], fill=C["sand"])
    fe = font("cairo", 24, 800)
    fn = font("latin", 22)
    for i, row in enumerate(p["index"]):
        ry = py0 + 146 + i * 76
        c.text((px1 - 94, ry), row["t"], fe, fill=C["ink"], anchor="rm")
        tw = measure(row["t"], fe)[0]
        c.text((px0 + 36, ry), row["p"], fn, fill=C["gold_dk"], anchor="lm")
        nw = measure(row["p"], fn)[0]
        leader(c, px0 + 46 + nw, px1 - 104 - tw, ry + 2)
    yy = py0 + 146 + len(p["index"]) * 76 + 26
    for line in p["extras"]:
        bullet_row(c, px1 - 94, yy, line, font("cairo", 23, 800), C["forest"], gap=40)
        yy += 58

    c.photo(p["photo"], cx=882, bottom=1152, height=548)
    chip(c, 268, 1114, p["pill"], font("cairo", 26, 900), gradient=GOLD, fg=C["deep"],
         padx=26, h=56, shadow=dict(offset=(0, 8), blur=14, alpha=80, color="#04140C"))
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E7 the revision loop
def feedback_loop(p):
    """Supervisor notes drawn as a closed circuit: four stations on one gold ring, arrows
    showing which way it turns, and the approved copy sealed in the middle."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=104)
    c.girih(alpha=26, cell=150, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_center(c, p, y0=138, size=58, dark=False, maxw=900)

    cx, cy, r = 540, 760, 230
    c.ring(cx, cy, r, 11, stops=GOLD, angle=40, shadow=False)
    for d in (315, 45, 135, 225):
        ring_arrow(c, cx, cy, r, d, size=23)

    for i, (deg, st) in enumerate(zip((270, 180, 90, 0), p["stations"])):
        a = math.radians(deg)
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        c.shape("ellipse", [sx - 88, sy - 88, sx + 88, sy + 88], gradient=GOLD, angle=40,
                shadow=dict(offset=(0, 12), blur=22, alpha=80, color="#6B5C3A"))
        c.shape("ellipse", [sx - 79, sy - 79, sx + 79, sy + 79],
                gradient=[C["emerald"], C["deep"]], angle=120)
        c.shape("ellipse", [sx - 70, sy - 70, sx + 70, sy + 70], outline=C["gold_lt"], width=1.5)
        c.text((sx, sy - 44), st["num"], font("cairo", 27, 900), fill=C["gold_lt"], anchor="mm")
        yy = sy - 18
        for line in st["lines"]:
            fs = 25
            while fs > 15 and measure(line, font("cairo", fs, 900))[0] > 136:
                fs -= 1
            c.text((sx, yy), line, font("cairo", fs, 900), fill=C["ivory"], anchor="ma")
            yy += fs * 1.42

    seal(c, cx, cy, 94, p["seal1"], p["seal2"], light=True)
    c.text((540, 1100), p["note"], font("cairo", 27, 800), fill=C["forest"], anchor="ma")
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "title_cartouche": title_cartouche,
    "justify_pillars": justify_pillars,
    "alpha_scale": alpha_scale,
    "interview_wave": interview_wave,
    "journal_gate": journal_gate,
    "binding_spine": binding_spine,
    "feedback_loop": feedback_loop,
})


# ======================================================== batch-06 templates (week 6)
# Weeks 1-5 worked the writing itself. Week 6 is everything *after* the last chapter is
# written -- the stage where the work is examined, corrected, defended, translated and
# filed -- so every hero here is an instrument that inspects or delivers the finished
# thesis: a synthesis matrix, a lectern under its own projected slide, a gold fingerprint
# being scanned, a proof-marked page, a live training screen, a promotion dossier with
# tabs, and two bound abstracts joined by a certification ribbon. Nothing from weeks 1-5
# is reused. New helpers: a fitted font, a table rule, a ridge print and a tilted page.

def fit(text, maxw, size, wght=800, lo=15, step=1):
    """The largest Cairo font at `wght` that keeps `text` inside `maxw`."""
    fs = size
    while fs > lo and measure(text, font("cairo", fs, wght))[0] > maxw:
        fs -= step
    return font("cairo", fs, wght)


def hrule(c, x0, x1, y, color=None, width=1.6, opacity=255):
    c.shape("rect", [x0, y - width / 2, x1, y + width / 2], fill=color or C["sand"], opacity=opacity)


def ridge_print(c, cx, cy, rx, ry, rings=13, seed=3, color="#C8A02E", light="#EED9A0"):
    """A fingerprint: nested elliptical ridges with breaks, drawn on a free layer so the
    arcs can be elliptical (the kit's arc_band is circular, and circles read as a target)."""
    pad = 40
    w, h = int(rx * 2 + pad * 2), int(ry * 2 + pad * 2)
    im = Image.new("RGBA", (w * SS2, h * SS2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    mx, my = w * SS2 / 2, h * SS2 / 2
    for i in range(rings):
        t = (i + 1) / rings
        ex, ey = rx * t * SS2, ry * t * SS2
        off = math.sin(i * 1.7 + seed) * 7 * SS2          # ridges drift, they are not concentric
        box = [mx - ex, my - ey + off, mx + ex, my + ey + off]
        a0 = -250 + (i * 43 + seed * 17) % 55
        a1 = a0 + 300 - (i * 29 + seed * 11) % 85
        col = rgb(light if i % 3 == 1 else color)[:3] + (255 if i % 3 else 215,)
        d.arc(box, a0, a1, fill=col, width=int(4.4 * SS2))
        if i > 3 and i % 2 == 0:                           # a short counter-ridge, as prints have
            b0 = a1 + 18
            d.arc(box, b0, b0 + 44, fill=rgb(color)[:3] + (190,), width=int(3.4 * SS2))
    d.ellipse([mx - 13 * SS2, my - 20 * SS2, mx + 13 * SS2, my + 20 * SS2],
              outline=rgb(light), width=int(4.4 * SS2))
    paste_rot(c, im, cx, cy)


def tilt_page(c, cx, cy, w, h, rot, lines, title=None, ltr=False, bar=None):
    """A sheet of paper lying at an angle, with a heading and ruled text lines."""
    im, d, pad = layer(w, h, 46)
    box = [pad, pad, pad + w * SS2, pad + h * SS2]
    d.rounded_rectangle(box, radius=9 * SS2, fill=rgb(C["ivory"]))
    d.rounded_rectangle(box, radius=9 * SS2, outline=rgb(C["sand"]), width=int(2 * SS2))
    if bar:
        d.rectangle([box[0], box[1], box[2], box[1] + 13 * SS2], fill=rgb(bar))
    y = box[1] + 54 * SS2
    if title:
        f = font("cairo", 27, 900) if not ltr else font("latin", 24)
        lt(d, ((box[2] - 32 * SS2) if not ltr else (box[0] + 32 * SS2), y), title, f,
           C["forest"], anchor="rm" if not ltr else "lm")
        y += 30 * SS2
        d.rectangle([box[0] + 32 * SS2, y, box[2] - 32 * SS2, y + 2 * SS2], fill=rgb(C["sand"]))
        y += 30 * SS2
    for frac in lines:
        ln = (w - 64) * frac * SS2
        x0 = (box[2] - 32 * SS2 - ln) if not ltr else (box[0] + 32 * SS2)
        d.rounded_rectangle([x0, y, x0 + ln, y + 11 * SS2], radius=5 * SS2, fill=rgb(C["sand"]))
        y += 30 * SS2
    paste_rot(c, im, cx, cy, rot, shadow=dict(offset=(0, 16), blur=28, alpha=95, color="#6B5C3A"))


# ------------------------------------------------------------------ F1 the synthesis matrix
def synthesis_matrix(p):
    """The previous-studies chapter as the committee wants it: not a list of summaries but
    one table that lines the studies up facet by facet, so the empty cell at the end --
    the gap -- is the thing the eye lands on."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=158, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=140, size=62, maxw=940, subw=880)

    x0, x1, y0 = 60, 1020, 452
    cols = p["cols"]                     # right -> left, the way the table is read
    edges = [1020, 700, 490, 280, 60]
    rowh = 102
    y1 = y0 + 62 + rowh * len(p["rows"]) + 96
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=20,
            shadow=dict(offset=(0, 18), blur=32, alpha=90, color="#6B5C3A"))
    # header band
    c.shape("round", [x0, y0, x1, y0 + 62], gradient=[C["forest"], C["emerald"]], angle=0, radius=20)
    c.shape("rect", [x0, y0 + 42, x1, y0 + 62], fill=C["emerald"])
    for i, lab in enumerate(cols):
        mid = (edges[i] + edges[i + 1]) / 2
        c.text((mid, y0 + 32), lab, fit(lab, edges[i] - edges[i + 1] - 22, 24, 900),
               fill=C["gold_lt"], anchor="mm")

    for r, row in enumerate(p["rows"]):
        ry = y0 + 62 + r * rowh
        if r % 2:
            c.shape("rect", [x0 + 2, ry, x1 - 2, ry + rowh], fill=C["cream"])
        hrule(c, x0 + 16, x1 - 16, ry, color=C["sand"])
        for i, cell in enumerate(row):
            mid = (edges[i] + edges[i + 1]) / 2
            wmax = edges[i] - edges[i + 1] - 26
            col = C["forest"] if i == 0 else C["ink"]
            wt = 900 if i == 0 else 700
            c.text((mid, ry + rowh / 2), cell, fit(cell, wmax, 23 if i == 0 else 22, wt),
                   fill=col, anchor="mm")
    # the gap row: the empty cell the whole table exists to expose
    gy = y0 + 62 + rowh * len(p["rows"])
    c.shape("round", [x0 + 10, gy + 6, x1 - 10, gy + 84], gradient=GOLD, angle=0, radius=14,
            shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))
    c.text((x1 - 42, gy + 45), p["gap_label"], fit(p["gap_label"], 300, 25, 900),
           fill=C["deep"], anchor="rm")
    c.text((edges[3] + 26, gy + 45), p["gap_text"], fit(p["gap_text"], 600, 24, 800),
           fill=C["deep"], anchor="lm")

    chip(c, 540, y1 + 56, p["pill"], font("cairo", 27, 900), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], padx=30, h=60, outline=C["gold"], ow=1.8)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F2 the defence lectern
def defense_podium(p):
    """The viva as a stage: the slide already projected, the lectern lit, and the question
    the committee always asks hanging in the air beside the researcher."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=118)
    c.girih(alpha=22, cell=170)
    c.glow(350, 690, 330, C["jade"], 62)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=58, dark=True, maxw=940, subw=520)

    # the projected slide
    sx0, sy0, sx1, sy1 = 74, 430, 630, 800
    c.shape("round", [sx0 - 9, sy0 - 9, sx1 + 9, sy1 + 9], gradient=GOLD, angle=25, radius=18,
            shadow=dict(offset=(0, 16), blur=30, alpha=95, color="#04140C"))
    c.shape("round", [sx0, sy0, sx1, sy1], gradient=[C["deep"], "#0A2518"], angle=110, radius=12)
    c.text((sx1 - 28, sy0 + 42), p["slide_title"], fit(p["slide_title"], sx1 - sx0 - 56, 29, 900),
           fill=C["gold_lt"], anchor="rm")
    hrule(c, sx0 + 28, sx1 - 28, sy0 + 72, color=C["gold_dk"], width=2)
    for i, ln in enumerate(p["slide_lines"]):
        ly = sy0 + 118 + i * 54
        c.diamond(sx1 - 34, ly, 8, gradient=GOLD_SOFT)
        c.text((sx1 - 58, ly), ln, fit(ln, sx1 - sx0 - 100, 25, 700), fill=C["mint"], anchor="rm")
    # a small bar figure on the slide, so it reads as a results slide
    for i, hh in enumerate((34, 58, 44, 72)):
        bx = sx0 + 56 + i * 44
        c.shape("round", [bx, sy1 - 42 - hh, bx + 26, sy1 - 42], gradient=GOLD_SOFT, angle=90,
                radius=5)
    c.text((sx0 + 28, sy1 - 24), p["slide_no"], font("latin", 19), fill=C["gold_dk"], anchor="lm")

    # the lectern
    lcx, ltop, lbot = 330, 866, 1096
    c.shape("poly", [(lcx - 148, ltop), (lcx + 148, ltop), (lcx + 128, ltop + 34), (lcx - 128, ltop + 34)],
            gradient=GOLD, angle=90, shadow=dict(offset=(0, 12), blur=22, alpha=95, color="#04140C"))
    c.shape("poly", [(lcx - 112, ltop + 34), (lcx + 112, ltop + 34), (lcx + 74, lbot), (lcx - 74, lbot)],
            gradient=[C["emerald"], C["forest"], C["deep"]], angle=0)
    c.star8(lcx, ltop + 128, 34, outline=C["gold"], width=2)
    c.star8(lcx, ltop + 128, 13, gradient=GOLD_SOFT)
    c.shape("rect", [lcx - 86, lbot, lcx + 86, lbot + 14], gradient=GOLD, angle=0)

    c.photo(p["photo"], cx=840, bottom=1150, height=560)

    # the question the committee asks -- drawn after the figure so it sits in front
    qx, qy = 790, 508
    qw, qh = 306, 170
    c.shape("round", [qx - qw / 2, qy - qh / 2, qx + qw / 2, qy + qh / 2], fill=C["ivory"],
            radius=20, shadow=dict(offset=(0, 12), blur=22, alpha=95, color="#04140C"))
    c.shape("poly", [(qx - 34, qy + qh / 2 - 2), (qx - 6, qy + qh / 2 - 2), (qx - 30, qy + qh / 2 + 32)],
            fill=C["ivory"])
    c.text((qx, qy - 46), p["q_tag"], font("cairo", 21, 800), fill=C["red"], anchor="mm")
    yy = qy - 12
    for ln in p["question"]:
        c.text((qx, yy), ln, fit(ln, qw - 44, 26, 900), fill=C["ink"], anchor="ma")
        yy += 38

    chip(c, 330, 1122, p["pill"], font("cairo", 26, 900), gradient=GOLD, fg=C["deep"],
         padx=26, h=56, shadow=dict(offset=(0, 8), blur=14, alpha=80, color="#04140C"))
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F3 the similarity scan
def fingerprint_scan(p):
    """Originality drawn as what it actually is -- a print that belongs to one person.
    The gold ridges are the hero; a scan bar crosses them and the three honest-quoting
    rules sit under it as chips."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=104)
    c.girih(alpha=20, cell=176)
    c.glow(540, 700, 340, C["gold"], 56)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=146, size=58, dark=True, maxw=920)

    cx, cy = 540, 740
    chip(c, cx, 478, p["scan_tag"], font("cairo", 22, 900), fill="#0A2619", fg=C["gold_lt"],
         padx=26, h=48, outline=C["gold_dk"], ow=1.5)
    ridge_print(c, cx, cy, 186, 212)
    # the scan bar
    sy = p.get("scan_y", 766)
    c.shape("rect", [cx - 268, sy - 2.4, cx + 268, sy + 2.4], gradient=["#C8A02E", "#F7E7B4", "#C8A02E"],
            angle=0)
    for side in (-1, 1):
        c.shape("poly", [(cx + side * 268, sy - 16), (cx + side * 290, sy), (cx + side * 268, sy + 16)],
                gradient=GOLD, angle=0)

    chip(c, cx, 986, p["verdict"], fit(p["verdict"], 760, 29, 900), gradient=GOLD, fg=C["deep"],
         padx=30, h=64, shadow=dict(offset=(0, 10), blur=18, alpha=90, color="#04140C"))

    rules = p["rules"]
    bw = 300
    for i, r in enumerate(rules):
        bx = 540 + (i - 1) * (bw + 16)
        c.shape("round", [bx - bw / 2, 1038, bx + bw / 2, 1152], fill="#0A2619", radius=14,
                outline=C["gold_dk"], width=1.4)
        c.text((bx, 1058), r["n"], font("cairo", 20, 900), fill=C["gold"], anchor="ma")
        yy = 1088
        for ln in r["lines"]:
            c.text((bx, yy), ln, fit(ln, bw - 30, 21, 800), fill=C["mint"], anchor="ma")
            yy += 26
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F4 the proof-marked page
def proof_marks(p):
    """What a language edit actually looks like: the sentence as it was written, struck in
    red, and the academic form of it underneath in emerald -- three times over, on a page
    with the corrector's marks still in the margin."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=152, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=140, size=62, maxw=940, subw=430)

    x0, x1, y0 = 56, 686, 440
    y1 = y0 + 86 + len(p["pairs"]) * 182
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=16,
            shadow=dict(offset=(0, 18), blur=32, alpha=90, color="#6B5C3A"))
    c.shape("rect", [x1 - 58, y0 + 8, x1 - 55, y1 - 8], fill=C["red"], opacity=90)   # margin rule
    c.text((x1 - 84, y0 + 44), p["page_title"], font("cairo", 27, 900), fill=C["forest"], anchor="rm")
    hrule(c, x0 + 28, x1 - 84, y0 + 72, color=C["sand"])

    for i, pr in enumerate(p["pairs"]):
        ry = y0 + 118 + i * 182
        # the margin mark
        c.text((x1 - 30, ry + 6), pr["mark"], font("latin", 26), fill=C["red"], anchor="mm")
        fb = fit(pr["before"], x1 - x0 - 150, 25, 700)
        c.text((x1 - 84, ry), pr["before"], fb, fill=C["muted"], anchor="rm")
        bw = measure(pr["before"], fb)[0]
        c.shape("rect", [x1 - 84 - bw, ry - 1.6, x1 - 84, ry + 1.6], fill=C["red"])   # struck
        # the arrow down to the corrected line
        c.shape("poly", [(x1 - 100, ry + 56), (x1 - 112, ry + 34), (x1 - 88, ry + 34)], fill=C["gold"])
        fa = fit(pr["after"], x1 - x0 - 150, 26, 900)
        c.text((x1 - 84, ry + 84), pr["after"], fa, fill=C["forest"], anchor="rm")
        c.text((x1 - 84, ry + 126), pr["why"], fit(pr["why"], x1 - x0 - 150, 20, 700),
               fill=C["gold_dk"], anchor="rm")
        if i < len(p["pairs"]) - 1:
            hrule(c, x0 + 40, x1 - 84, ry + 152, color=C["sand"], opacity=160)

    c.photo(p["photo"], cx=876, bottom=1150, height=580)
    chip(c, 300, y1 + 38, p["pill"], font("cairo", 26, 900), gradient=GOLD, fg=C["deep"],
         padx=26, h=56, shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F5 the live training screen
def live_session(p):
    """A training session as the student joins it: a shared screen with real output on it,
    a live dot, the people in the room along the bottom edge, and the three courses as
    tiles underneath."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=22, cell=168)
    c.glow(370, 650, 320, C["jade"], 60)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=60, dark=True, maxw=940, subw=520)

    sx0, sy0, sx1, sy1 = 58, 432, 700, 806
    c.shape("round", [sx0 - 7, sy0 - 7, sx1 + 7, sy1 + 7], gradient=GOLD, angle=25, radius=20,
            shadow=dict(offset=(0, 18), blur=32, alpha=95, color="#04140C"))
    c.shape("round", [sx0, sy0, sx1, sy1], fill="#07200F", radius=14)
    # window chrome
    c.shape("round", [sx0, sy0, sx1, sy0 + 54], fill="#0B2E1E", radius=14)
    c.shape("rect", [sx0, sy0 + 36, sx1, sy0 + 54], fill="#0B2E1E")
    c.text((sx1 - 24, sy0 + 27), p["screen_title"], fit(p["screen_title"], 320, 22, 800),
           fill=C["mint"], anchor="rm")
    c.shape("ellipse", [sx0 + 22, sy0 + 20, sx0 + 36, sy0 + 34], fill=C["red"])
    c.text((sx0 + 48, sy0 + 28), p["live"], font("cairo", 19, 900), fill=C["red_lt"], anchor="lm")
    # the shared output table
    ty = sy0 + 86
    hrule(c, sx0 + 26, sx1 - 26, ty, color=C["gold_dk"], width=2)
    for i, row in enumerate(p["output"]):
        ry = ty + 34 + i * 54
        c.text((sx1 - 30, ry), row["t"], fit(row["t"], 360, 22, 800), fill=C["mint"], anchor="rm")
        c.text((sx0 + 30, ry), row["v"], font("latin", 22), fill=C["gold_lt"], anchor="lm")
        hrule(c, sx0 + 26, sx1 - 26, ry + 24, color=C["gold_dk"], width=1, opacity=110)
    c.text((sx1 - 30, sy1 - 40), p["screen_note"], fit(p["screen_note"], 520, 21, 700),
           fill=C["gold_lt"], anchor="rm")
    # the people in the room
    for i in range(5):
        ax = sx0 + 46 + i * 52
        c.shape("ellipse", [ax - 23, sy1 - 23, ax + 23, sy1 + 23], gradient=GOLD_SOFT, angle=40)
        c.shape("ellipse", [ax - 19, sy1 - 19, ax + 19, sy1 + 19], fill=C["deep"])
        c.shape("ellipse", [ax - 7, sy1 - 10, ax + 7, sy1 + 4], fill=C["gold_lt"])
        c.shape("poly", [(ax - 13, sy1 + 16), (ax - 8, sy1 + 4), (ax + 8, sy1 + 4), (ax + 13, sy1 + 16)],
                fill=C["gold_lt"])

    # the three courses
    for i, t in enumerate(p["tiles"]):
        tx0 = 58 + i * 198
        c.shape("round", [tx0, 862, tx0 + 186, 1012], fill="#0A2619", radius=16,
                outline=C["gold_dk"], width=1.5)
        c.shape("round", [tx0, 862, tx0 + 186, 870], gradient=GOLD, angle=0, radius=4)
        c.text((tx0 + 93, 900), t["name"], fit(t["name"], 164, 25, 900), fill=C["gold_lt"], anchor="ma")
        yy = 940
        for ln in t["lines"]:
            c.text((tx0 + 93, yy), ln, fit(ln, 164, 20, 700), fill=C["mint"], anchor="ma")
            yy += 26

    c.photo(p["photo"], cx=902, bottom=1150, height=620)
    chip(c, 340, 1078, p["pill"], font("cairo", 26, 900), gradient=GOLD, fg=C["deep"],
         padx=26, h=56, shadow=dict(offset=(0, 8), blur=14, alpha=80, color="#04140C"))
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F6 the promotion dossier
def dossier_tabs(p):
    """The promotion file as the committee opens it: tabs along the top, each published
    item on its own line with the index it counts for, and the rank being applied for
    on a plaque at the foot."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=106)
    c.girih(alpha=20, cell=174)
    c.glow(360, 760, 330, C["gold"], 50)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=58, dark=True, maxw=940, subw=520)

    fx0, fx1, fy0, fy1 = 56, 686, 470, 1000
    # tabs, right to left
    tw = (fx1 - fx0 - 18) / len(p["tabs"])
    for i, tb in enumerate(p["tabs"]):
        tx1 = fx1 - i * tw
        tx0 = tx1 - tw + 8
        on = i == 0
        c.shape("round", [tx0, fy0 - 56, tx1, fy0 + 22], radius=12,
                gradient=GOLD if on else None, fill=None if on else "#0C2A1B",
                angle=30, outline=None if on else C["gold_dk"], width=0 if on else 1.4)
        c.text(((tx0 + tx1) / 2, fy0 - 20), tb, fit(tb, tw - 20, 22, 900),
               fill=C["deep"] if on else C["gold_lt"], anchor="mm")
    c.shape("round", [fx0, fy0, fx1, fy1], fill=C["ivory"], radius=16,
            shadow=dict(offset=(0, 18), blur=34, alpha=100, color="#04140C"))
    c.shape("rect", [fx0, fy0, fx1, fy0 + 10], gradient=GOLD, angle=0)

    c.text((fx1 - 30, fy0 + 54), p["file_title"], font("cairo", 27, 900), fill=C["forest"], anchor="rm")
    hrule(c, fx0 + 28, fx1 - 28, fy0 + 84, color=C["sand"])
    for i, it in enumerate(p["items"]):
        ry = fy0 + 130 + i * 104
        done = it.get("done", True)
        c.shape("ellipse", [fx1 - 54, ry - 15, fx1 - 24, ry + 15],
                gradient=GOLD_SOFT if done else None, fill=None if done else C["cream"], angle=40,
                outline=None if done else C["sand"], width=0 if done else 2)
        c.text((fx1 - 39, ry + 1), "✓" if done else "…", font("latin", 17),
               fill=C["deep"] if done else C["muted"], anchor="mm")
        c.text((fx1 - 74, ry - 12), it["t"], fit(it["t"], fx1 - fx0 - 150, 25, 900),
               fill=C["ink"], anchor="rm")
        c.text((fx1 - 74, ry + 20), it["d"], fit(it["d"], fx1 - fx0 - 150, 20, 700),
               fill=C["muted"], anchor="rm")
        chip(c, fx0 + 84, ry + 2, it["tag"], fit(it["tag"], 108, 19, 900),
             fill=C["forest"] if done else C["sand"], fg=C["gold_lt"] if done else C["muted"],
             padx=14, h=40)
        if i < len(p["items"]) - 1:
            hrule(c, fx0 + 36, fx1 - 36, ry + 54, color=C["sand"], opacity=150)

    # the rank plaque
    px, py = 876, 982
    c.shape("round", [px - 164, py - 54, px + 164, py + 54], gradient=GOLD, angle=35, radius=14,
            shadow=dict(offset=(0, 12), blur=22, alpha=95, color="#04140C"))
    c.shape("round", [px - 154, py - 44, px + 154, py + 44], outline=C["deep"], width=2, radius=10)
    c.text((px, py - 16), p["rank_label"], font("cairo", 19, 800), fill=C["deep"], anchor="mm")
    c.text((px, py + 18), p["rank"], fit(p["rank"], 280, 31, 900), fill=C["deep"], anchor="mm")

    c.photo(p["photo"], box=(730, 450, 1022, 900), mask=("round", 18), cx=0.5, bottom=0.08)
    c.shape("round", [730, 450, 1022, 900], outline=GOLD, width=3, radius=18)
    chip(c, 372, 1072, p["pill"], fit(p["pill"], 560, 26, 900), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], padx=22, h=52, outline=C["gold"], ow=1.6)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F7 the certified pair
def bilingual_ribbon(p):
    """The abstract in two languages, lying side by side the way a certified translation is
    submitted -- the Arabic on the right where the reader starts, the English mirrored on
    the left, and the translator's seal holding the two together."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=98)
    c.girih(alpha=26, cell=156, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_center(c, p, y0=142, size=58, dark=False, maxw=900)

    tilt_page(c, 770, 742, 360, 464, -4.5, [1.0, 0.92, 1.0, 0.84, 0.96, 0.7],
              title=p["ar_title"], bar=C["emerald"])
    tilt_page(c, 322, 754, 360, 464, 4.0, [0.96, 1.0, 0.88, 1.0, 0.78, 0.92],
              title=p["en_title"], ltr=True, bar=C["gold_dk"])

    # the ribbon that joins them
    c.shape("poly", [(360, 852), (540, 778), (720, 852), (720, 898), (540, 824), (360, 898)],
            gradient=["#9A2F2F", C["red"], "#7E2525"], angle=0,
            shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#6B5C3A"))
    seal(c, 540, 808, 86, p["seal1"], p["seal2"], light=True)

    c.text((770, 1010), p["ar_tag"], fit(p["ar_tag"], 320, 24, 900), fill=C["forest"], anchor="ma")
    c.text((322, 1010), p["en_tag"], font("latin", 22), fill=C["gold_dk"], anchor="ma")

    chip(c, 540, 1086, p["pill"], fit(p["pill"], 800, 28, 900), gradient=[C["emerald"], C["forest"]],
         fg=C["ivory"], padx=30, h=60, outline=C["gold"], ow=1.8)
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "synthesis_matrix": synthesis_matrix,
    "defense_podium": defense_podium,
    "fingerprint_scan": fingerprint_scan,
    "proof_marks": proof_marks,
    "live_session": live_session,
    "dossier_tabs": dossier_tabs,
    "bilingual_ribbon": bilingual_ribbon,
})


# ======================================================== batch-07 templates (week 7)
# Weeks 1-5 worked the writing, week 6 the examination of the finished thesis. Week 7 is
# the week of *technical decisions settled by a criterion rather than by habit*: which
# statistical test, which quartile, what a thesis becomes once it is a paper, how a table
# is set, how a reference is formed, how a questionnaire item is written, and how far a
# doctorate must go beyond a master's. So every hero here is an instrument of selection or
# measurement -- a locked criteria panel, a quartile tower, a sliced thesis beside the
# paper cut from it, one correctly set APA table, a citation press, a live form, and two
# cores drilled to different depths. No template, helper or layout from weeks 1-6 is used.
# New helpers: a criterion track, a verdict plate, a ruled APA rule and a drilled core.

def crit_track(c, y, name, values, pick, label_x=972, x0=118, x1=520):
    """One criterion of a selection panel: its name on the right, the value it is locked on
    in a gold chip beside it, and the track it was chosen from running away to the left --
    the settings not taken stay visible under their own ticks, greyed."""
    c.text((label_x, y), name, fit(name, 232, 26, 900), fill=C["forest"], anchor="rm")
    chip(c, 646, y, values[pick], fit(values[pick], 150, 22, 900), gradient=GOLD,
         fg=C["deep"], padx=16, h=46, shadow=dict(offset=(0, 5), blur=10, alpha=65, color="#6B5C3A"))
    c.shape("round", [x0, y - 5, x1, y + 5], fill=C["sand"], radius=5)
    n = len(values)
    step = (x1 - x0) / (n - 1)
    px = x1 - pick * step
    c.shape("round", [px, y - 5, x1, y + 5], gradient=GOLD_SOFT, angle=0, radius=5)
    for i, v in enumerate(values):
        if i == pick:
            continue
        tx = x1 - i * step
        c.shape("ellipse", [tx - 7, y - 7, tx + 7, y + 7], fill=C["cream"],
                outline=C["sand"], width=2)
        c.text((tx, y + 20), v, fit(v, step - 16, 18, 700), fill=C["muted"], anchor="ma")
    c.shape("ellipse", [px - 17, y - 17, px + 17, y + 17], gradient=GOLD, angle=60,
            shadow=dict(offset=(0, 5), blur=10, alpha=75, color="#6B5C3A"))
    c.shape("ellipse", [px - 7, y - 7, px + 7, y + 7], fill=C["deep"])


def plate(c, box, lines, radius=20, dark_plate=True):
    """The verdict: a gold-rimmed plate carrying one answer and nothing else.
    `lines` is a list of (text, font, colour, dy) measured from the plate's top."""
    x0, y0, x1, y1 = box
    c.shape("round", [x0 - 8, y0 - 8, x1 + 8, y1 + 8], gradient=GOLD, angle=28, radius=radius + 6,
            shadow=dict(offset=(0, 14), blur=30, alpha=95, color="#6B5C3A"))
    fill = [C["forest"], C["emerald"], C["deep"]] if dark_plate else [C["ivory"], C["cream"]]
    c.shape("round", [x0, y0, x1, y1], gradient=fill, angle=112, radius=radius)
    for txt, f, col, dy in lines:
        c.text(((x0 + x1) / 2, y0 + dy), txt, f, fill=col, anchor="mm")


def apa_rule(c, x0, x1, y, thick=2.4, color=None):
    """An APA table rule: horizontal, full width of the table, and the only kind there is."""
    c.shape("rect", [x0, y - thick / 2, x1, y + thick / 2], fill=color or C["ink"])


def core(c, x0, x1, top, bottom, bands, cap, cap_col, lit=False):
    """A drilled core: a shaft sunk from the ground line, banded stratum by stratum, with
    its label capped on the surface. The deeper core is the one that had to go further."""
    c.shape("round", [x0 - 6, top - 4, x1 + 6, bottom + 8], gradient=GOLD if lit else GOLD_SOFT,
            angle=20, radius=12, shadow=dict(offset=(0, 14), blur=28, alpha=85, color="#6B5C3A"))
    c.shape("round", [x0, top, x1, bottom], fill=C["deep"] if lit else "#2C3B33", radius=8)
    n = len(bands)
    h = (bottom - top - 16) / n
    for i, b in enumerate(bands):
        by = top + 8 + i * h
        tone = ["#0F5236", "#164A2F", "#0B2E1E"][i % 3] if lit else ["#3A4C42", "#33443B", "#2C3B33"][i % 3]
        c.shape("rect", [x0 + 8, by, x1 - 8, by + h - 6], fill=tone)
        c.text(((x0 + x1) / 2, by + h / 2 - 3), b, fit(b, x1 - x0 - 34, 23, 800),
               fill=C["gold_lt"] if lit else C["mint"], anchor="mm")
    chip(c, (x0 + x1) / 2, top - 48, cap, fit(cap, x1 - x0 - 10, 28, 900),
         gradient=GOLD if lit else None, fill=None if lit else C["forest"],
         fg=C["deep"] if lit else cap_col, padx=26, h=58,
         shadow=dict(offset=(0, 8), blur=16, alpha=70, color="#6B5C3A"))


# ------------------------------------------------------------------ G1 the test selector
def test_selector(p):
    """Choosing a statistical test is not a matter of taste: three properties of the data
    decide it. The panel locks each one, and the plate below reads out the single test
    those three settings allow -- the alternatives sit underneath, ruled out."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=96)
    c.girih(alpha=24, cell=164, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=140, size=58, maxw=940, subw=900)

    py0, py1 = 424, 752
    c.shape("round", [70, py0, 1010, py1], fill="#FFFFFF", radius=22,
            shadow=dict(offset=(0, 18), blur=34, alpha=90, color="#6B5C3A"))
    c.shape("round", [80, py0 + 10, 1000, py1 - 10], outline=C["sand"], width=1.6, radius=14)
    c.text((972, py0 + 46), p["panel_title"], font("cairo", 24, 900), fill=C["gold_dk"], anchor="rm")
    apa_rule(c, 110, 972, py0 + 66, thick=1.4, color=C["sand"])
    for i, r in enumerate(p["rows"]):
        crit_track(c, py0 + 104 + i * 80, r["name"], r["values"], r["pick"])

    plate(c, [150, 800, 930, 988], [
        (p["plate_latin"], font("latin", 38), C["gold_lt"], 64),
        (p["plate_ar"], fit(p["plate_ar"], 700, 28, 800), C["mint"], 132),
    ])
    c.text((972, 1046), p["alts_label"], font("cairo", 22, 800), fill=C["muted"], anchor="rm")
    for i, a in enumerate(p["alts"]):
        cx = 652 - i * 212
        chip(c, cx, 1046, a, fit(a, 170, 21, 800), fill=C["cream"], fg=C["muted"],
             padx=16, h=46, outline=C["sand"], ow=1.6)
    c.text((540, 1108), p["note"], fit(p["note"], 900, 24, 800), fill=C["forest"], anchor="mm")
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ G2 the quartile tower
def quartile_tower(p):
    """A journal's quartile is not a badge it prints on its own site -- it is a position in
    Scopus, and the tower makes the position literal: four tiers, the target one lit and
    raised, with Arcif beside it for the Arabic journals."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=116)
    c.girih(alpha=22, cell=168)
    c.glow(392, 820, 330, C["jade"], 58)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=56, dark=True, maxw=940, subw=540)

    # Arcif card, right: the Arabic index that sits beside Scopus, not under it
    ax0, ay0, ax1, ay1 = 700, 412, 1014, 572
    c.shape("round", [ax0, ay0, ax1, ay1], fill="#0A2619", radius=18, outline=C["gold_dk"],
            width=1.6, shadow=dict(offset=(0, 12), blur=24, alpha=90, color="#04140C"))
    c.text(((ax0 + ax1) / 2, ay0 + 44), "Arcif", font("latin", 34), fill=C["gold"], anchor="mm")
    yy = ay0 + 82
    for ln in p["arcif"]:
        c.text(((ax0 + ax1) / 2, yy), ln, fit(ln, ax1 - ax0 - 34, 21, 800), fill=C["mint"], anchor="ma")
        yy += 30

    chip(c, 330, 606, p["pill"], fit(p["pill"], 470, 27, 900), gradient=GOLD, fg=C["deep"],
         padx=28, h=58, shadow=dict(offset=(0, 8), blur=16, alpha=85, color="#04140C"))

    cx, base, th, gap = 392, 1116, 100, 14
    for i, t in enumerate(p["tiers"]):            # i = 0 is Q4, the widest, on the ground
        wpx = 430 - i * 62
        y1 = base - i * (th + gap)
        y0 = y1 - th
        lit = (i == p["target"])
        if lit:
            c.shape("round", [cx - wpx / 2 - 8, y0 - 8, cx + wpx / 2 + 8, y1 + 8], gradient=GOLD,
                    angle=20, radius=16, shadow=dict(offset=(0, 12), blur=26, alpha=95, color="#04140C"))
        c.shape("round", [cx - wpx / 2, y0, cx + wpx / 2, y1],
                gradient=(GOLD_SOFT if lit else ["#0E3A26", "#0A2A1C"]), angle=102, radius=12,
                outline=None if lit else C["gold_dk"], width=0 if lit else 1.5)
        c.text((cx - wpx / 2 + 26, (y0 + y1) / 2), t["q"], font("latin", 38),
               fill=C["deep"] if lit else C["gold"], anchor="lm")
        c.text((cx + wpx / 2 - 24, (y0 + y1) / 2), t["label"],
               fit(t["label"], wpx - 120, 23, 800), fill=C["deep"] if lit else C["mint"], anchor="rm")
        if lit:
            c.diamond(cx - wpx / 2 - 26, (y0 + y1) / 2, 11, gradient=GOLD)

    c.photo(p["photo"], cx=862, bottom=1150, height=540)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ G3 the paper cut from it
def paper_cut(p):
    """A finished thesis is not a published paper, and the difference is a cut: four
    chapters on the right, the article assembled on the left band for band, with the gold
    cut-line between them. Nothing is added -- the thesis already holds the paper."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=104)
    c.girih(alpha=20, cell=172)
    c.glow(270, 700, 320, C["gold"], 44)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=56, dark=True, maxw=940, subw=600)

    rows = list(zip(p["chapters"], p["sections"]))
    ys = [530 + i * 96 for i in range(len(rows))]

    # the thesis, sliced
    sx0, sx1 = 500, 760
    chip(c, (sx0 + sx1) / 2, 452, p["thesis_label"], fit(p["thesis_label"], sx1 - sx0 - 8, 24, 900),
         fill="#0A2619", fg=C["gold_lt"], padx=18, h=50, outline=C["gold_dk"], ow=1.5)
    for y, (ch, _) in zip(ys, rows):
        c.shape("round", [sx0, y - 43, sx1, y + 43], gradient=["#124430", "#0C3020"], angle=100,
                radius=9, outline=C["gold_dk"], width=1.4,
                shadow=dict(offset=(0, 8), blur=16, alpha=80, color="#04140C"))
        c.shape("rect", [sx1 - 9, y - 43, sx1, y + 43], gradient=GOLD_SOFT, angle=90)
        c.text((sx1 - 24, y), ch, fit(ch, sx1 - sx0 - 50, 23, 800), fill=C["mint"], anchor="rm")

    # the cut line, and a chevron at every band
    dashed(c, [(470, 466), (470, 1000)], color=C["gold_dk"], width=2, dash=12, gap=10)
    for y in ys:
        c.shape("poly", [(456, y), (478, y - 13), (478, y + 13)], gradient=GOLD, angle=0)

    # the article, assembled
    ax0, ax1 = 70, 440
    c.shape("round", [ax0, 430, ax1, 1000], fill=C["ivory"], radius=12,
            shadow=dict(offset=(0, 16), blur=32, alpha=100, color="#04140C"))
    c.shape("round", [ax0, 430, ax1, 492], gradient=GOLD, angle=0, radius=12)
    c.shape("rect", [ax0, 474, ax1, 492], gradient=GOLD_SOFT, angle=0)
    c.text(((ax0 + ax1) / 2, 458), p["paper_kicker"], font("latin", 21), fill=C["deep"], anchor="mm")
    for y, (_, sec) in zip(ys, rows):
        c.text((ax0 + 26, y - 18), sec["en"], font("latin", 22), fill=C["forest"], anchor="lm")
        c.text((ax1 - 26, y + 14), sec["ar"], fit(sec["ar"], ax1 - ax0 - 52, 21, 700),
               fill=C["muted"], anchor="rm")
        apa_rule(c, ax0 + 26, ax1 - 26, y + 40, thick=1.4, color=C["sand"])
    c.text(((ax0 + ax1) / 2, 952), p["paper_note"], fit(p["paper_note"], ax1 - ax0 - 44, 22, 800),
           fill=C["gold_dk"], anchor="mm")

    c.photo(p["photo"], cx=935, bottom=1150, height=460)
    chip(c, 420, 1066, p["pill"], fit(p["pill"], 620, 28, 900), gradient=GOLD, fg=C["deep"],
         padx=28, h=60, shadow=dict(offset=(0, 8), blur=16, alpha=85, color="#04140C"))
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ G4 one table, set right
def apa_table(p):
    """The whole rule of an APA table in one object: the number and the title above it, no
    vertical rules anywhere, three horizontal ones, and the note underneath. The gridded
    version the researcher usually hands in is the small struck-out thumbnail."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=102)
    c.girih(alpha=22, cell=158, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=140, size=58, maxw=940, subw=900)

    tx0, tx1 = 104, 976
    c.shape("round", [tx0 - 24, 418, tx1 + 24, 880], fill="#FFFFFF", radius=16,
            shadow=dict(offset=(0, 18), blur=36, alpha=90, color="#6B5C3A"))
    c.text((tx1, 452), p["table_no"], font("cairo", 25, 900), fill=C["forest"], anchor="rm")
    c.text((tx1, 492), p["table_title"], fit(p["table_title"], tx1 - tx0, 26, 700),
           fill=C["ink"], anchor="rm")

    edges = p["edges"]                  # right -> left column boundaries
    hy = 536
    apa_rule(c, tx0, tx1, hy)
    for i, h in enumerate(p["cols"]):
        mid = (edges[i] + edges[i + 1]) / 2
        c.text((mid, hy + 36), h, fit(h, edges[i] - edges[i + 1] - 20, 23, 900),
               fill=C["forest"], anchor="mm")
    apa_rule(c, tx0, tx1, hy + 68, thick=1.6)
    for r, row in enumerate(p["rows"]):
        ry = hy + 68 + 54 + r * 62
        for i, cell in enumerate(row):
            mid = (edges[i] + edges[i + 1]) / 2
            ltr = i > 0 and all(ch.isascii() for ch in cell)
            f = font("latin", 22) if ltr else fit(cell, edges[i] - edges[i + 1] - 24, 22, 700)
            c.text((mid, ry), cell, f, fill=C["ink"], anchor="mm")
    by = hy + 68 + 54 + len(p["rows"]) * 62 - 22
    apa_rule(c, tx0, tx1, by)
    c.text((tx1, by + 34), p["note"], fit(p["note"], tx1 - tx0, 21, 700), fill=C["muted"], anchor="rm")

    # the gridded version, struck out
    im, d, pad = layer(300, 196, 40)
    box = [pad, pad, pad + 300 * SS2, pad + 196 * SS2]
    d.rounded_rectangle(box, radius=8 * SS2, fill=rgb(C["ivory"]), outline=rgb(C["red"]),
                        width=int(2 * SS2))
    for k in range(1, 4):                                  # the vertical rules that must not be
        vx = box[0] + k * (300 * SS2) / 4
        d.line([(vx, box[1] + 12 * SS2), (vx, box[3] - 12 * SS2)], fill=rgb(C["red"]),
               width=int(1.8 * SS2))
    for k in range(1, 5):
        hyy = box[1] + k * (196 * SS2) / 6
        d.line([(box[0] + 14 * SS2, hyy), (box[2] - 14 * SS2, hyy)], fill=rgb(C["sand"]),
               width=int(1.6 * SS2))
    d.line([(box[0] + 18 * SS2, box[1] + 18 * SS2), (box[2] - 18 * SS2, box[3] - 18 * SS2)],
           fill=rgb(C["red"])[:3] + (210,), width=int(5 * SS2))
    d.line([(box[2] - 18 * SS2, box[1] + 18 * SS2), (box[0] + 18 * SS2, box[3] - 18 * SS2)],
           fill=rgb(C["red"])[:3] + (210,), width=int(5 * SS2))
    paste_rot(c, im, 258, 1002, -3.5,
              shadow=dict(offset=(0, 14), blur=26, alpha=90, color="#6B5C3A"))
    chip(c, 258, 1104, p["bad_tag"], fit(p["bad_tag"], 280, 23, 900), fill=C["red"],
         fg=C["ivory"], padx=22, h=50)

    for i, r in enumerate(p["rules"]):
        ry = 936 + i * 62
        c.diamond(962, ry, 10, gradient=GOLD_SOFT)
        c.text((936, ry), r, fit(r, 460, 24, 800), fill=C["forest"], anchor="rm")
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ G5 the citation press
def ref_engine(p):
    """References are not typed, they are formed. Loose citations go in on the right, the
    press in the middle holds one style, and what comes out on the left is a list that is
    alphabetical, hanging-indented and identical in shape from first entry to last."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=22, cell=166)
    c.glow(600, 660, 300, C["gold"], 50)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=56, dark=True, maxw=940, subw=520)

    # the loose citations
    for i, sl in enumerate(p["messy"]):
        sx, sy, rot = [(910, 496, 7.0), (908, 640, -6.0), (912, 784, 4.0)][i]
        im, d, pad = layer(198, 104, 34)
        box = [pad, pad, pad + 198 * SS2, pad + 104 * SS2]
        d.rounded_rectangle(box, radius=8 * SS2, fill=rgb(C["ivory"]))
        lt(d, ((box[0] + box[2]) / 2, box[1] + 30 * SS2), sl["tag"], font("cairo", 20, 900),
           C["red"], anchor="mm")
        for k, frac in enumerate(sl["lines"]):
            ln = 150 * frac * SS2
            yy = box[1] + (56 + k * 22) * SS2
            d.rounded_rectangle([box[2] - 24 * SS2 - ln, yy, box[2] - 24 * SS2, yy + 9 * SS2],
                                radius=4 * SS2, fill=rgb(C["sand"]))
        paste_rot(c, im, sx, sy, rot,
                  shadow=dict(offset=(0, 12), blur=22, alpha=90, color="#04140C"))

    arrow_l(c, 798, 726, 640, stops=GOLD, width=6, head=22)

    # the press
    dx, dy, dr = 600, 640, 112
    c.shape("ellipse", [dx - dr - 10, dy - dr - 10, dx + dr + 10, dy + dr + 10], gradient=GOLD,
            angle=40, shadow=dict(offset=(0, 14), blur=30, alpha=95, color="#04140C"))
    c.shape("ellipse", [dx - dr, dy - dr, dx + dr, dy + dr], gradient=[C["deep"], C["forest"]],
            angle=110)
    c.ring(dx, dy, dr - 22, 5, stops=GOLD_SOFT, angle=50)
    for k in range(12):
        a = math.radians(k * 30)
        tx, ty = dx + (dr + 22) * math.cos(a), dy + (dr + 22) * math.sin(a)
        c.shape("round", [tx - 9, ty - 9, tx + 9, ty + 9], gradient=GOLD_SOFT, angle=0, radius=3)
    c.text((dx, dy - 22), p["drum_label"], font("latin", 40), fill=C["gold_lt"], anchor="mm")
    c.text((dx, dy + 30), p["drum_sub"], fit(p["drum_sub"], 180, 23, 800), fill=C["mint"], anchor="mm")

    arrow_l(c, 482, 436, 640, stops=GOLD, width=6, head=20)

    # the formed list
    ox0, ox1 = 70, 426
    c.shape("round", [ox0, 448, ox1, 868], fill=C["ivory"], radius=12,
            shadow=dict(offset=(0, 16), blur=32, alpha=100, color="#04140C"))
    c.shape("rect", [ox0, 448, ox1, 456], gradient=GOLD, angle=0)
    c.text(((ox0 + ox1) / 2, 486), p["out_title"], fit(p["out_title"], ox1 - ox0 - 36, 24, 900),
           fill=C["forest"], anchor="mm")
    apa_rule(c, ox0 + 22, ox1 - 22, 510, thick=1.4, color=C["sand"])
    yy = 540
    for ref in p["refs"]:
        c.text((ox0 + 20, yy), ref[0], font("latin", 15), fill=C["ink"], anchor="lm")
        c.text((ox0 + 44, yy + 24), ref[1], font("latin", 15), fill=C["ink"], anchor="lm")
        yy += 66
    apa_rule(c, ox0 + 22, ox1 - 22, 806, thick=1.4, color=C["sand"])
    c.text(((ox0 + ox1) / 2, 834), p["out_note"], fit(p["out_note"], ox1 - ox0 - 36, 20, 800),
           fill=C["muted"], anchor="mm")
    chip(c, 580, 962, p["pill"], fit(p["pill"], 700, 28, 900), gradient=GOLD, fg=C["deep"],
         padx=28, h=60, shadow=dict(offset=(0, 8), blur=16, alpha=85, color="#04140C"))
    c.text((580, 1048), p["note"], fit(p["note"], 820, 25, 800), fill=C["mint"], anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ G6 the live form
def form_screen(p):
    """What the respondent actually sees. One item per idea, a balanced five-point scale
    with both ends written out, no leading wording -- and a progress bar, because a form
    that never ends is a form that is never finished."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=20, cell=174)
    c.glow(380, 700, 320, C["jade"], 56)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=140, size=54, dark=True, maxw=940, subw=520)

    fx0, fx1, fy0, fy1 = 70, 700, 424, 1000
    c.shape("round", [fx0 - 8, fy0 - 8, fx1 + 8, fy1 + 8], gradient=GOLD, angle=25, radius=26,
            shadow=dict(offset=(0, 18), blur=34, alpha=100, color="#04140C"))
    c.shape("round", [fx0, fy0, fx1, fy1], fill=C["ivory"], radius=20)
    # header band
    c.shape("round", [fx0, fy0, fx1, fy0 + 78], gradient=[C["forest"], C["emerald"]], angle=0,
            radius=20)
    c.shape("rect", [fx0, fy0 + 58, fx1, fy0 + 78], fill=C["emerald"])
    c.text((fx1 - 26, fy0 + 40), p["screen_title"], fit(p["screen_title"], fx1 - fx0 - 150, 26, 900),
           fill=C["gold_lt"], anchor="rm")
    c.text((fx0 + 26, fy0 + 40), p["screen_page"], font("latin", 19), fill=C["gold"], anchor="lm")

    # the item
    iy = fy0 + 120
    chip(c, fx1 - 72, iy, p["item_no"], font("latin", 20), fill=C["cream"], fg=C["forest"],
         padx=16, h=44, outline=C["sand"], ow=1.4)
    yy = iy - 10
    for ln in p["stem"]:
        c.text((fx1 - 136, yy), ln, fit(ln, fx1 - fx0 - 200, 27, 800), fill=C["ink"], anchor="ra")
        yy += 40
    # the balanced scale
    sy = iy + 118
    n = len(p["scale"])
    span = fx1 - fx0 - 120
    for i, lab in enumerate(p["scale"]):
        px = fx1 - 60 - i * (span / (n - 1))
        on = (i == p["checked"])
        c.shape("ellipse", [px - 22, sy - 22, px + 22, sy + 22],
                gradient=GOLD if on else None, fill=None if on else C["cream"],
                angle=40, outline=None if on else C["sand"], width=0 if on else 2)
        if on:
            c.shape("ellipse", [px - 9, sy - 9, px + 9, sy + 9], fill=C["deep"])
        c.text((px, sy + 46), lab, fit(lab, span / (n - 1) + 8, 18, 800),
               fill=C["forest"] if on else C["muted"], anchor="ma")
    apa_rule(c, fx0 + 30, fx1 - 30, sy + 100, thick=1.4, color=C["sand"])
    # the next item, half-shown, so it reads as a real form
    yy = sy + 136
    c.text((fx1 - 36, yy), p["next_item"], fit(p["next_item"], fx1 - fx0 - 90, 24, 800),
           fill=C["muted"], anchor="rm")
    for k in range(5):
        px = fx1 - 60 - k * (span / 4)
        c.shape("ellipse", [px - 16, yy + 48 - 16, px + 16, yy + 48 + 16], fill=C["cream"],
                outline=C["sand"], width=2)
    # progress
    py = fy1 - 46
    c.shape("round", [fx0 + 40, py - 9, fx1 - 40, py + 9], fill=C["sand"], radius=9)
    c.shape("round", [fx1 - 40 - (fx1 - fx0 - 80) * p["progress"], py - 9, fx1 - 40, py + 9],
            gradient=GOLD_SOFT, angle=0, radius=9)
    c.text((fx0 + 40, py + 1), p["progress_label"], font("cairo", 19, 800), fill=C["muted"],
           anchor="lm")

    c.photo(p["photo"], cx=900, bottom=1150, height=500)

    for i, r in enumerate(p["rules"]):
        cx = 600 - i * 215
        c.shape("round", [cx - 100, 1038, cx + 100, 1134], fill="#0A2619", radius=14,
                outline=C["gold_dk"], width=1.4)
        c.text((cx, 1058), r["n"], font("cairo", 19, 900), fill=C["gold"], anchor="ma")
        c.text((cx, 1090), r["t"], fit(r["t"], 180, 21, 800), fill=C["mint"], anchor="ma")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ G7 the two depths
def depth_gauge(p):
    """A doctorate is not a longer master's. Two cores are sunk from the same ground: one
    stops where a question has been answered soundly, the other has to keep going until it
    strikes a seam nobody has cut before -- and that seam is what the examiners look for."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=94)
    c.girih(alpha=24, cell=160, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=136, size=54, maxw=940, subw=900)

    gy = 508
    c.shape("rect", [60, gy - 5, 1020, gy + 5], gradient=GOLD, angle=0)
    for k in range(26):
        hx = 64 + k * 37
        c.line([(hx, gy + 8), (hx - 13, gy + 26)], C["sand"], 3)
    c.text((1014, gy - 26), p["ground"], font("cairo", 23, 800), fill=C["muted"], anchor="rm")

    a, b = p["shallow"], p["deep"]
    core(c, 420, 640, gy, gy + a["depth"], a["bands"], a["cap"], C["gold_lt"], lit=False)
    core(c, 170, 390, gy, gy + b["depth"], b["bands"], b["cap"], C["gold_lt"], lit=True)

    # the seam only the deeper core reaches
    sy = gy + b["depth"] + 16
    c.shape("round", [164, sy, 396, sy + 68], gradient=GOLD, angle=30, radius=12,
            shadow=dict(offset=(0, 10), blur=20, alpha=85, color="#6B5C3A"))
    c.text((280, sy + 34), p["seam"], fit(p["seam"], 210, 24, 900), fill=C["deep"], anchor="mm")

    # where the shallower core stops, written under its own shaft
    dashed(c, [(420, gy + a["depth"] + 16), (640, gy + a["depth"] + 16)], color=C["sand"],
           width=2, dash=10, gap=8)
    c.text((530, gy + a["depth"] + 32), a["depth_label"], fit(a["depth_label"], 250, 23, 800),
           fill=C["muted"], anchor="ma")

    c.photo(p["photo"], cx=860, bottom=1150, height=500)
    chip(c, 380, 1104, p["pill"], fit(p["pill"], 500, 27, 900), gradient=GOLD, fg=C["deep"],
         padx=26, h=56, shadow=dict(offset=(0, 8), blur=16, alpha=75, color="#6B5C3A"))
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "test_selector": test_selector,
    "quartile_tower": quartile_tower,
    "paper_cut": paper_cut,
    "apa_table": apa_table,
    "ref_engine": ref_engine,
    "form_screen": form_screen,
    "depth_gauge": depth_gauge,
})


# ======================================================== batch-08 templates (week 8)
# Seven compositions written this week, none of them a week-7 layout. Each one is built
# around a single drawn instrument that carries the idea on its own: a tangle of notes
# resolving into one question, a population disc with its sample lifted out, two hinged
# hypothesis plates, a search query narrowing itself, a finding with the literature in
# orbit around it, a thesis pressed into one page, and a graduation-project board.

def _rng(seed):
    import random
    return random.Random(seed)


def tangle(c, cx, cy, r, seed=11, color=None, loops=19, alpha=165):
    """A ball of scribbled thread: overlapping rotated ellipse outlines, plus loose ends.
    Reads as 'many scattered notes' at thumbnail size without ever leaving its circle."""
    g = _rng(seed)
    col = rgb(color or C["muted"])[:3] + (alpha,)
    for _ in range(loops):
        a = g.uniform(0, math.pi)
        ra = g.uniform(0.42, 0.99) * r
        rb = g.uniform(0.14, 0.52) * r
        ox, oy = g.uniform(-0.12, 0.12) * r, g.uniform(-0.12, 0.12) * r
        pts = []
        for k in range(49):
            th = k / 48 * 2 * math.pi
            px, py = ra * math.cos(th), rb * math.sin(th)
            pts.append((cx + ox + px * math.cos(a) - py * math.sin(a),
                        cy + oy + px * math.sin(a) + py * math.cos(a)))
        c.line(pts, col, 2.2)
    for k in range(5):                      # loose ends poking out of the ball
        a = g.uniform(0, 2 * math.pi)
        x0, y0 = cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a)
        x1, y1 = cx + r * 1.17 * math.cos(a), cy + r * 1.16 * math.sin(a)
        c.line([(x0, y0), ((x0 + x1) / 2 + g.uniform(-9, 9), (y0 + y1) / 2 + g.uniform(-9, 9)),
                (x1, y1)], col, 2.2)


# ------------------------------------------------------------------ E1 notes -> one question
def problem_knot(p):
    """The research problem: a ball of scattered reading pulled through one criterion and coming
    out as a single researchable question."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=165, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, size=80, subw=940)

    # the tangle, top left
    cx, cy, r = 300, 628, 110
    c.glow(cx, cy, 146, C["sand"], 120)
    tangle(c, cx, cy, r, seed=p.get("seed", 11), loops=22, alpha=195)
    chip(c, cx, 766, p["mess"], fit(p["mess"], 380, 26, 800), fill=C["sand"], fg=C["ink"], padx=22, h=50)

    # the criterion it is pulled through
    ry = 866
    dashed(c, [(cx, 796), (cx, ry - 58)], color=C["gold_dk"], width=3, dash=11, gap=8)
    c.ring(cx, ry, 56, 9, stops=GOLD, angle=40, shadow=True)
    c.star8(cx, ry, 24, gradient=GOLD_SOFT)
    c.star8(cx, ry, 9, fill=C["ivory"])
    c.text((cx + 78, ry), p["filter"], fit(p["filter"], 300, 27, 900), fill=C["gold_dk"], anchor="lm")

    # the single question that comes out
    c.line([(cx, ry + 54), (cx, 940)], C["gold"], 7)
    c.shape("round", [70, 944, 620, 1070], gradient=[C["forest"], C["emerald"]], angle=20, radius=20,
            shadow=dict(offset=(0, 14), blur=26, alpha=90, color="#6B5C3A"))
    c.text((596, 978), p["q_label"], font("cairo", 24, 800), fill=C["gold_lt"], anchor="ra")
    c.text((596, 1018), p["question"], fit(p["question"], 500, 30, 900), fill=C["ivory"], anchor="ra")

    # the three tests a problem has to pass, right column under the head
    for i, t in enumerate(p["tests"]):
        yy = 530 + i * 74
        c.star8(1006, yy, 13, gradient=GOLD_SOFT)
        c.text((976, yy), t, fit(t, 400, 28, 800), fill=C["ink"], anchor="rm")

    c.photo(p["photo"], cx=886, bottom=1150, height=404)
    chip(c, 300, 1112, p["pill"], fit(p["pill"], 440, 27, 900), gradient=GOLD, fg=C["deep"],
         padx=24, h=56, shadow=dict(offset=(0, 8), blur=16, alpha=75, color="#6B5C3A"))
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E2 population -> sample
def sample_wedge(p):
    """The whole population as a disc of respondents, with one wedge lifted clear of it:
    the sample is a slice that carries the same mix, not a handful off the top."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=22, cell=170)
    c.glow(400, 760, 330, C["jade"], 85)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, size=76, dark=True, subw=940)

    cx, cy, r = 388, 764, 228
    a0, a1 = -78, -18                     # the wedge: up and to the right of the disc
    mid = math.radians((a0 + a1) / 2)
    ox, oy = 34 * math.cos(mid), 34 * math.sin(mid)

    # the population: a hex field of small dots, the wedge's own dots lifted with it
    def in_wedge(ang):
        return a0 <= ang <= a1

    step = 25.5
    row = 0
    yy = cy - r + 10
    while yy <= cy + r - 8:
        xx = cx - r + 10 + (step / 2 if row % 2 else 0)
        while xx <= cx + r - 8:
            dx, dy = xx - cx, yy - cy
            if dx * dx + dy * dy <= (r - 13) ** 2 and not in_wedge(math.degrees(math.atan2(dy, dx))):
                c.shape("ellipse", [xx - 4.6, yy - 4.6, xx + 4.6, yy + 4.6],
                        fill=(255, 255, 255, 120))
            xx += step
        yy += step * 0.866
        row += 1

    # the disc outline, with the wedge's bite taken out of it
    c.arc_band(cx, cy, r, r - 3, a1, a0 + 360, fill=(255, 255, 255, 90))
    c.line([(cx, cy), (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))],
           (255, 255, 255, 70), 2)
    c.line([(cx, cy), (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))],
           (255, 255, 255, 70), 2)

    # the lifted wedge itself
    c.arc_band(cx + ox, cy + oy, r, 0, a0, a1, gradient=GOLD, angle=40,
               shadow=dict(offset=(6, 12), blur=24, alpha=120, color="#000000"))
    # the sample's own respondents, drawn on top of the foil so the slice is a slice of
    # the same field rather than a blank wedge
    row, yy = 0, cy - r + 10
    while yy <= cy + r - 8:
        xx = cx - r + 10 + (step / 2 if row % 2 else 0)
        while xx <= cx + r - 8:
            dx, dy = xx - cx, yy - cy
            if dx * dx + dy * dy <= (r - 13) ** 2 and in_wedge(math.degrees(math.atan2(dy, dx))):
                c.shape("ellipse", [xx + ox - 5, yy + oy - 5, xx + ox + 5, yy + oy + 5],
                        fill=C["deep"], opacity=190)
            xx += step
        yy += step * 0.866
        row += 1

    lx = cx + ox + r * 0.60 * math.cos(mid)
    ly = cy + oy + r * 0.60 * math.sin(mid)
    chip(c, lx, ly, p["wedge"], fit(p["wedge"], 180, 30, 900), fill=C["deep"], fg=C["gold_lt"],
         padx=22, h=58, shadow=dict(offset=(0, 6), blur=12, alpha=90, color="#000000"))

    chip(c, 300, 1038, p["disc"], fit(p["disc"], 360, 27, 900), fill=(255, 255, 255, 30),
         fg=C["ivory"], padx=24, h=56, outline=C["gold"], ow=2)

    c.photo(p["photo"], cx=862, bottom=1150, height=556)

    # the sampling methods, as one row of chips under the disc, laid out right to left
    fw = font("cairo", 24, 800)
    widths = [measure(t, fw)[0] + 38 for t in p["ways"]]
    total = sum(widths) + 14 * (len(widths) - 1)
    x = 60 + total
    for t, wdt in zip(p["ways"], widths):
        chip(c, x - wdt / 2, 1098, t, fw, fill=C["deep"], fg=C["gold_lt"], padx=19, h=50,
             outline=C["gold_dk"], ow=1.6)
        x -= wdt + 14

    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E3 the two hypotheses
def hypo_mirror(p):
    """One question, two hinged plates: the null on the right, the alternative on the left,
    and a gold axis between them. What decides is the significance value, not a preference."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=22, cell=168)
    c.glow(540, 700, 380, C["jade"], 80)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=162, size=62, maxw=940)

    # the question both plates answer
    c.shape("round", [230, 452, 850, 572], fill=(255, 255, 255, 26), radius=18,
            outline=C["gold_dk"], width=2)
    c.text((818, 484), p["q_label"], font("cairo", 23, 800), fill=C["gold_lt"], anchor="ra")
    c.text((818, 524), p["question"], fit(p["question"], 550, 29, 800), fill=C["ivory"], anchor="ra")

    # the axis the two plates hang on
    c.line([(540, 580), (540, 998)], C["gold_dk"], 4)
    c.diamond(540, 612, 13, gradient=GOLD_SOFT)
    c.diamond(540, 998, 9, fill=C["gold_dk"])

    plates = [
        dict(box=(566, 640, 1012, 944), lit=False, d=p["null"]),      # right: H0
        dict(box=(68, 640, 514, 944), lit=True, d=p["alt"]),          # left: H1
    ]
    for pl in plates:            # the hinge arms first, so they run behind the plates
        x0, y0, x1, y1 = pl["box"]
        c.line([(x1 if pl["lit"] else x0, (y0 + y1) / 2), (540, (y0 + y1) / 2)], C["gold_dk"], 3)
    for pl in plates:
        x0, y0, x1, y1 = pl["box"]
        d = pl["d"]
        if pl["lit"]:
            c.shape("round", [x0, y0, x1, y1], gradient=GOLD, angle=35, radius=20,
                    shadow=dict(offset=(0, 14), blur=28, alpha=130, color="#000000"))
            tag_fg, head_fg, body_fg = C["gold_lt"], C["deep"], C["deep"]
            tag_bg, reads_fg = C["deep"], C["deep"]
        else:
            c.shape("round", [x0, y0, x1, y1], fill=(255, 255, 255, 20), radius=20,
                    outline=C["gold_dk"], width=2)
            tag_fg, head_fg, body_fg = C["deep"], C["gold_lt"], C["mint"]
            tag_bg, reads_fg = C["gold_lt"], C["gold"]
        cxp = (x0 + x1) / 2
        chip(c, cxp, y0 + 44, d["code"], font("latin", 26), fill=tag_bg, fg=tag_fg, padx=24, h=54)
        c.text((cxp, y0 + 104), d["name"], fit(d["name"], 380, 31, 900), fill=head_fg, anchor="ma")
        yy = y0 + 156
        for ln in d["lines"]:
            c.text((cxp, yy), ln, fit(ln, 390, 26, 700), fill=body_fg, anchor="ma")
            yy += 40
        hrule(c, x0 + 46, x1 - 46, yy + 10, color=reads_fg, width=1.4, opacity=130)
        c.text((cxp, yy + 24), d["reads"], fit(d["reads"], 376, 23, 800), fill=reads_fg, anchor="ma")

    c.shape("round", [150, 1020, 930, 1104], fill=(255, 255, 255, 18), radius=16,
            outline=C["gold_dk"], width=1.6)
    c.text((540, 1062), p["decides"], fit(p["decides"], 700, 28, 800), fill=C["gold_lt"], anchor="mm")
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E4 the search itself
def query_builder(p):
    """The literature search as an instrument: one query line with its operators in gold,
    and the result count narrowing from a field nobody can read to a set that can be."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=95)
    c.girih(alpha=24, cell=160, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, size=76, subw=940)

    # the query field
    x0, y0, x1, y1 = 70, 514, 1010, 636
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=20,
            shadow=dict(offset=(0, 14), blur=26, alpha=85, color="#6B5C3A"))
    c.shape("round", [x0, y0, x1, y1], outline=GOLD, width=2.4, radius=20, angle=20)
    # magnifier at the reading end (right, the way Arabic starts)
    gx, gy = x1 - 62, (y0 + y1) / 2
    c.ring(gx, gy, 25, 6, stops=GOLD, angle=40)
    c.line([(gx - 17, gy + 17), (gx - 32, gy + 32)], C["gold_dk"], 7)
    # the query, token by token, laid right to left
    fq = font("cairo", 27, 800)
    fo = font("latin", 24)
    x = x1 - 108
    for tok in p["query"]:
        if tok["kind"] == "op":
            w = measure(tok["t"], fo)[0] + 30
            c.shape("round", [x - w, gy - 24, x, gy + 24], fill=C["gold_dk"], radius=10)
            c.text((x - w / 2, gy + 1), tok["t"], fo, fill=C["ivory"], anchor="mm")
        else:
            w = measure(tok["t"], fq)[0] + 34
            c.shape("round", [x - w, gy - 27, x, gy + 27], fill=C["sand"], radius=12)
            c.text((x - w / 2, gy + 1), tok["t"], fq, fill=C["ink"], anchor="mm")
        x -= w + 12

    # what the query does to the count
    c.text((1010, 684), p["count_from"], font("cairo", 27, 800), fill=C["muted"], anchor="rm")
    c.line([(690, 684), (610, 684)], C["gold"], 4)
    c.tri(598, 684, 12, color=C["gold"], rot=180)
    c.text((566, 684), p["count_to"], font("cairo", 31, 900), fill=C["forest"], anchor="rm")

    # the three operators, each with what it does to the set
    for i, op in enumerate(p["ops"]):
        yy = 744 + i * 88
        c.shape("round", [70, yy - 34, 620, yy + 34], fill="#FFFFFF", radius=14,
                shadow=dict(offset=(0, 6), blur=12, alpha=55, color="#6B5C3A"))
        chip(c, 548, yy, op["t"], font("latin", 21), fill=C["forest"], fg=C["gold_lt"], padx=18, h=44)
        c.text((468, yy), op["does"], fit(op["does"], 360, 26, 800), fill=C["ink"], anchor="rm")

    # the databases the query is run against
    fdb = font("latin", 22)
    x = 620
    for db in p["dbs"]:
        w = measure(db, fdb)[0] + 36
        c.shape("round", [x - w, 970, x, 1024], fill=C["sand"], radius=16, outline=C["gold_dk"], width=1.4)
        c.text((x - w / 2, 998), db, fdb, fill=C["gold_dk"], anchor="mm")
        x -= w + 12

    c.photo(p["photo"], cx=862, bottom=1150, height=430)
    chip(c, 340, 1088, p["pill"], fit(p["pill"], 470, 27, 900), gradient=GOLD, fg=C["deep"],
         padx=24, h=56, shadow=dict(offset=(0, 8), blur=16, alpha=75, color="#6B5C3A"))
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E5 the finding in orbit
def finding_orbit(p):
    """Your result at the centre, the earlier studies in orbit around it. Agreeing,
    disagreeing and untouched are three different jobs -- all three need an explanation."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=115)
    c.girih(alpha=22, cell=172)
    c.glow(540, 744, 360, C["jade"], 90)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=166, size=62, maxw=940)

    ccx, ccy, rx, ry = 540, 744, 300, 250
    # the orbit the studies sit on -- an ellipse, so the one below the finding still clears
    # the pill and the gold rule at the foot of the design
    c.shape("ellipse", [ccx - rx, ccy - ry, ccx + rx, ccy + ry],
            outline=[C["gold_dk"], C["gold"], C["gold_dk"]], width=2, angle=30)

    # the three earlier-study cards, each wired back to the centre
    for s in p["studies"]:
        a = math.radians(s["ang"])
        sx, sy = ccx + rx * math.cos(a), ccy + ry * math.sin(a)
        c.line([(ccx + 176 * math.cos(a), ccy + 118 * math.sin(a)), (sx, sy)], C["gold_dk"], 3)
        wdt, hgt = 316, 128
        bx0, by0 = sx - wdt / 2, sy - hgt / 2
        bx0 = min(max(bx0, 66), W - 66 - wdt)
        c.shape("round", [bx0, by0, bx0 + wdt, by0 + hgt], fill=(255, 255, 255, 26), radius=16,
                outline=C["gold_dk"], width=2,
                shadow=dict(offset=(0, 10), blur=20, alpha=100, color="#000000"))
        c.text((bx0 + wdt - 22, by0 + 40), s["t"], fit(s["t"], 268, 27, 900), fill=C["ivory"], anchor="rm")
        c.text((bx0 + wdt - 22, by0 + 88), s["job"], fit(s["job"], 268, 23, 700), fill=C["mint"], anchor="rm")
        chip(c, bx0 + 42, by0 + 8, s["tag"], font("cairo", 20, 900), gradient=GOLD_SOFT, fg=C["deep"],
             padx=16, h=40)

    # the finding itself
    c.shape("ellipse", [ccx - 182, ccy - 124, ccx + 182, ccy + 124], gradient=GOLD_SOFT, angle=40,
            shadow=dict(offset=(0, 16), blur=30, alpha=140, color="#000000"))
    c.shape("ellipse", [ccx - 166, ccy - 108, ccx + 166, ccy + 108], outline=C["deep"], width=3)
    c.text((ccx, ccy - 32), p["centre"], fit(p["centre"], 280, 44, 900), fill=C["deep"], anchor="mm")
    hrule(c, ccx - 118, ccx + 118, ccy + 12, color=C["gold_dk"], width=1.6, opacity=150)
    c.text((ccx, ccy + 44), p["centre_sub"], fit(p["centre_sub"], 290, 23, 800), fill=C["deep"],
           anchor="mm")

    chip(c, 540, 1098, p["pill"], fit(p["pill"], 740, 28, 900), gradient=GOLD, fg=C["deep"],
         padx=28, h=58, shadow=dict(offset=(0, 8), blur=16, alpha=100, color="#000000"))
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E6 the thesis pressed flat
def abstract_press(p):
    """Two hundred pages under a gold press, coming out as one page. What survives the
    pressing is exactly the five things an abstract has to carry."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["forest"]], angle=105)
    c.girih(alpha=20, cell=175)
    c.glow(300, 700, 300, C["jade"], 70)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, size=72, dark=True, subw=940)

    # the press plate, bearing down
    c.shape("round", [96, 544, 508, 590], gradient=GOLD, angle=0, radius=10,
            shadow=dict(offset=(0, 12), blur=22, alpha=130, color="#000000"))
    for x in (168, 302, 436):
        c.shape("rect", [x - 7, 504, x + 7, 544], fill=C["gold_dk"])
        c.tri(x, 608, 13, color=C["gold"], rot=90)

    # the thesis: a squeezed stack of sheets
    top, sheets = 628, 13
    for i in range(sheets):
        yy = top + i * 12
        inset = 10 + abs(i - sheets / 2) * 0.8
        c.shape("rect", [132 + inset, yy, 472 - inset, yy + 9], fill=(251, 248, 241, 230 - i * 4))
    c.text((472, top + sheets * 12 + 24), p["stack_label"], fit(p["stack_label"], 330, 25, 800),
           fill=C["mint"], anchor="ra")

    # what comes out: one page
    py0 = 846
    c.shape("round", [132, py0, 472, py0 + 178], fill=C["ivory"], radius=12,
            shadow=dict(offset=(0, 14), blur=26, alpha=130, color="#000000"))
    c.shape("rect", [132, py0, 472, py0 + 8], gradient=GOLD, angle=0)
    c.text((448, py0 + 48), p["page_title"], fit(p["page_title"], 290, 26, 900), fill=C["forest"],
           anchor="ra")
    for i in range(5):
        yy = py0 + 86 + i * 20
        c.shape("rect", [156 + (0 if i < 4 else 90), yy, 448, yy + 6], fill=C["sand"])
    chip(c, 302, py0 + 216, p["one_page"], fit(p["one_page"], 320, 26, 900), gradient=GOLD,
         fg=C["deep"], padx=24, h=54)

    # the five things that must survive the pressing
    for i, t in enumerate(p["parts"]):
        yy = 544 + i * 104
        c.shape("round", [556, yy - 40, 1012, yy + 40], fill=(255, 255, 255, 22), radius=15,
                outline=C["gold_dk"], width=1.6)
        c.shape("ellipse", [954, yy - 24, 1002, yy + 24], gradient=GOLD_SOFT, angle=45)
        c.text((978, yy + 1), str(i + 1), font("latin", 24), fill=C["deep"], anchor="mm")
        c.text((934, yy + 1), t, fit(t, 350, 27, 800), fill=C["ivory"], anchor="rm")

    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ E7 the project board
def project_easel(p):
    """The graduation project as the board it is defended from: three panels on an easel,
    and the student standing beside the work rather than behind it."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=162, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, size=74, subw=940)

    bx0, by0, bx1, by1 = 70, 516, 644, 1032
    # the easel legs, behind the board
    for (lx0, lx1) in ((150, 108), (564, 606)):
        c.line([(lx0, by1 - 40), (lx1, 1136)], C["gold_dk"], 9)
    c.line([(140, 1078), (574, 1078)], C["gold_dk"], 7)

    c.shape("round", [bx0, by0, bx1, by1], fill=C["cream"], radius=16,
            shadow=dict(offset=(0, 18), blur=32, alpha=95, color="#6B5C3A"))
    c.gold_frame([bx0 + 10, by0 + 10, bx1 - 10, by1 - 10], radius=12, inset=11, corners=True)
    c.shape("round", [bx0 + 34, by0 + 34, bx1 - 34, by0 + 106], gradient=[C["forest"], C["emerald"]],
            angle=0, radius=12)
    c.text(((bx0 + bx1) / 2, by0 + 70), p["board"], fit(p["board"], 460, 30, 900), fill=C["gold_lt"],
           anchor="mm")

    for i, s in enumerate(p["panels"]):
        yy = by0 + 150 + i * 122
        c.shape("round", [bx0 + 34, yy, bx1 - 34, yy + 104], fill="#FFFFFF", radius=12,
                shadow=dict(offset=(0, 5), blur=11, alpha=50, color="#6B5C3A"))
        c.shape("ellipse", [bx1 - 96, yy + 26, bx1 - 44, yy + 78], gradient=GOLD_SOFT, angle=45)
        c.text((bx1 - 70, yy + 53), str(i + 1), font("latin", 25), fill=C["deep"], anchor="mm")
        c.text((bx1 - 116, yy + 40), s["t"], fit(s["t"], 360, 27, 900), fill=C["forest"], anchor="rm")
        c.text((bx1 - 116, yy + 78), s["d"], fit(s["d"], 380, 22, 700), fill=C["muted"], anchor="rm")

    c.photo(p["photo"], cx=856, bottom=1150, height=596)
    chip(c, 330, 1102, p["pill"], fit(p["pill"], 470, 27, 900), gradient=GOLD, fg=C["deep"],
         padx=24, h=56, shadow=dict(offset=(0, 8), blur=16, alpha=75, color="#6B5C3A"))
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({
    "problem_knot": problem_knot,
    "sample_wedge": sample_wedge,
    "hypo_mirror": hypo_mirror,
    "query_builder": query_builder,
    "finding_orbit": finding_orbit,
    "abstract_press": abstract_press,
    "project_easel": project_easel,
})


# ====================================================================== week 9 (20 Dec 2026)
# Seven compositions built around objects this library has never drawn: a load-bearing
# column of theory, a vernier caliper clamped on a questionnaire, four ribbons braided into
# one cord, a baited hook under a publishing invitation, a column of verdict lamps, a chain
# of result-to-recommendation links, and a page seen with its rulers and margin guides.
# New helpers: a bevelled stone block, a measuring scale and a lamp.

def block(c, box, radius=10, light=False, lit=False):
    """A bevelled masonry block: body, a lit top edge and a shaded foot."""
    x0, y0, x1, y1 = box
    if lit:
        c.shape("round", box, gradient=GOLD, angle=30, radius=radius,
                shadow=dict(offset=(0, 10), blur=20, alpha=110, color="#04140C"))
        return C["deep"], C["deep"]
    body = [C["cream"], C["sand"]] if light else [C["forest"], C["deep"]]
    c.shape("round", box, gradient=body, angle=100, radius=radius,
            shadow=dict(offset=(0, 9), blur=18, alpha=90 if light else 110,
                        color="#6B5C3A" if light else "#04140C"))
    c.shape("round", [x0 + 5, y0 + 4, x1 - 5, y0 + 9], fill="#FFFFFF" if light else C["gold_lt"],
            radius=3, opacity=70)
    c.shape("round", [x0 + 5, y1 - 9, x1 - 5, y1 - 4], fill="#000000", radius=3, opacity=55)
    return (C["forest"], C["muted"]) if light else (C["ivory"], C["mint"])


def scale_ticks(c, x0, x1, y, n=22, color=None, up=True, long_every=5):
    """A measuring scale: evenly spaced ticks, every fifth one long."""
    col = color or C["gold_dk"]
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        ln = 20 if i % long_every == 0 else 10
        c.line([(x, y), (x, y - ln if up else y + ln)], col, 2.4 if i % long_every == 0 else 1.6)


def lamp(c, cx, cy, r, lit, face, ring=None):
    """One lamp in a verdict column: housing, glass and, when lit, its own glow."""
    if lit:
        c.glow(cx, cy, r * 1.55, face, 150)
    c.shape("ellipse", [cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9],
            gradient=GOLD if lit else GOLD_SOFT, angle=40,
            shadow=dict(offset=(0, 8), blur=16, alpha=90, color="#04140C"))
    if lit:
        c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], fill=face)
    else:                                   # unlit, but still showing which colour it is
        c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], fill="#17241E")
        c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], fill=face, opacity=62)
    if lit:
        c.shape("ellipse", [cx - r * 0.62, cy - r * 0.70, cx + r * 0.12, cy - r * 0.14],
                fill="#FFFFFF", opacity=90)
    if ring:
        c.shape("ellipse", [cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], outline=ring, width=2)


# ------------------------------------------------------------------ F1 the load-bearing column
def pillar_build(p):
    """The theoretical framework as the column the later chapters stand on: a lintel carried
    by a capital, four stacked drums (what the framework is actually made of) and a base of
    references. Pull one drum out and everything above it leans."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=22, cell=168, color=C["gold"])
    c.glow(300, 740, 400, C["jade"], 70)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=146, size=64, dark=True, subw=880)

    cx0, cx1 = 104, 470
    # the lintel the column carries, resting on the capital
    c.shape("round", [72, 436, 540, 506], gradient=GOLD, angle=25, radius=10,
            shadow=dict(offset=(0, 12), blur=24, alpha=120, color="#04140C"))
    c.text((306, 472), p["carries"], fit(p["carries"], 420, 28, 900), fill=C["deep"], anchor="mm")
    c.shape("poly", [(cx0 - 22, 514), (cx1 + 22, 514), (cx1, 568), (cx0, 568)],
            gradient=GOLD_SOFT, angle=90)
    # the shaft's own fluting, behind the drums, so the stack reads as one column
    for fx in (cx0 + 16, cx1 - 16):
        c.shape("rect", [fx - 2, 568, fx + 2, 1040], fill=C["gold_dk"], opacity=150)

    ys = 584
    for i, d in enumerate(p["drums"]):
        y0 = ys + i * 112
        fg, sub = block(c, [cx0, y0, cx1, y0 + 100], radius=9)
        c.text((cx1 - 26, y0 + 38), d["t"], fit(d["t"], 300, 28, 900), fill=fg, anchor="rm")
        c.text((cx1 - 26, y0 + 72), d["d"], fit(d["d"], 310, 21, 700), fill=sub, anchor="rm")
        c.diamond(cx0 + 22, y0 + 50, 9, gradient=GOLD_SOFT)

    base_y = ys + len(p["drums"]) * 112 + 4
    c.shape("poly", [(cx0, base_y), (cx1, base_y), (cx1 + 26, base_y + 54), (cx0 - 26, base_y + 54)],
            gradient=GOLD_SOFT, angle=90)
    c.text(((cx0 + cx1) / 2, base_y + 27), p["base"], fit(p["base"], 360, 24, 900),
           fill=C["deep"], anchor="mm")

    c.photo(p["photo"], cx=812, bottom=1150, height=624)
    chip(c, 306, 1118, p["pill"], fit(p["pill"], 400, 25, 900), fill=C["red"], fg="#FFFFFF",
         padx=22, h=52, shadow=dict(offset=(0, 8), blur=16, alpha=100, color="#04140C"))
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F2 the caliper
def caliper_check(p):
    """Validity and reliability as the two jaws of one instrument: the questionnaire is held
    between them, and neither reading means anything without the other."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=26, cell=160, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=146, size=64, subw=900)

    beam_y = 962
    jx0, jx1 = 150, 838
    c.shape("round", [jx0 + 46, 524, jx1 - 46, 942], fill="#FFFFFF", radius=14,
            shadow=dict(offset=(0, 14), blur=26, alpha=80, color="#6B5C3A"))
    c.shape("round", [jx0 + 46, 524, jx1 - 46, 600], gradient=[C["forest"], C["emerald"]],
            angle=0, radius=14)
    c.text(((jx0 + jx1) / 2, 562), p["card"], fit(p["card"], 540, 29, 900), fill=C["gold_lt"],
           anchor="mm")
    for i, it in enumerate(p["items"]):
        yy = 636 + i * 96
        c.shape("round", [jx0 + 72, yy, jx1 - 72, yy + 74], fill=C["cream"], radius=10,
                outline=C["sand"], width=1.4)
        c.text((jx1 - 96, yy + 37), it, fit(it, 420, 25, 700), fill=C["ink"], anchor="rm")
        for k in range(5):                      # the five-point scale each item is answered on
            dx = jx0 + 104 + k * 28
            c.shape("ellipse", [dx - 8, yy + 29, dx + 8, yy + 45],
                    fill=C["gold"] if k < 3 else None, outline=C["gold_dk"], width=1.4)

    c.shape("round", [96, beam_y, 992, beam_y + 40], gradient=[C["sand"], C["cream"], C["sand"]],
            angle=100, radius=8, outline=C["gold_dk"], width=1.8,
            shadow=dict(offset=(0, 10), blur=20, alpha=85, color="#6B5C3A"))
    scale_ticks(c, 128, 960, beam_y + 36, n=28, up=True)

    for x, lab in ((jx0, p["jaw_a"]["t"]), (jx1, p["jaw_b"]["t"])):
        c.shape("round", [x - 21, 490, x + 21, beam_y + 14], gradient=GOLD, angle=0, radius=10,
                shadow=dict(offset=(0, 9), blur=18, alpha=90, color="#6B5C3A"))
        c.shape("round", [x - 15, 496, x + 15, 522], fill=C["deep"], radius=6)
        chip(c, x, 452, lab, fit(lab, 300, 27, 900), gradient=GOLD, fg=C["deep"], padx=22, h=54,
             shadow=dict(offset=(0, 7), blur=14, alpha=80, color="#6B5C3A"))

    # what each jaw actually reads, kept clear of the left edge and of the figure
    for i, jw in enumerate((p["jaw_a"], p["jaw_b"])):
        yy = 1026 + i * 42
        line = jw["t"] + ": " + jw["d"]
        c.diamond(792, yy, 8, gradient=GOLD_SOFT)
        c.text((770, yy), line, fit(line, 520, 23, 800), fill=C["forest"], anchor="rm")

    c.photo(p["photo"], cx=946, bottom=1150, height=470)
    chip(c, 330, 1122, p["pill"], fit(p["pill"], 440, 25, 900), gradient=GOLD, fg=C["deep"],
         padx=24, h=50, shadow=dict(offset=(0, 8), blur=16, alpha=80, color="#6B5C3A"))
    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F3 four ribbons, one cord
def braid_align(p):
    """Methodological consistency drawn as four ribbons braided into a single cord: objective,
    question, hypothesis and tool are one strand each, and a loose strand unravels the rope."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=20, cell=172, color=C["gold"])
    c.glow(540, 760, 400, C["jade"], 70)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=156, size=60, maxw=930)

    top, bot = 466, 836
    n = len(p["strands"])
    gapw = 940 / n
    for i, st in enumerate(p["strands"]):
        rx = 1010 - i * gapw                      # right to left, the way the row is read
        x0, x1 = rx - gapw + 16, rx
        c.shape("round", [x0, top, x1, bot], gradient=[C["gold_lt"], C["gold"], C["gold_dk"]],
                angle=100, radius=18,
                shadow=dict(offset=(0, 12), blur=24, alpha=110, color="#04140C"))
        cxs = (x0 + x1) / 2
        c.shape("round", [x0 + 12, top + 12, x1 - 12, top + 78], fill=C["deep"], radius=12)
        c.text((cxs, top + 45), st["t"], fit(st["t"], gapw - 52, 27, 900), fill=C["gold_lt"],
               anchor="mm")
        yy = top + 106
        for ln in st["lines"]:
            c.text((cxs, yy), ln, fit(ln, gapw - 44, 24, 800), fill=C["deep"], anchor="ma")
            yy += 42
        # the break this strand causes when it is the one that comes loose
        c.shape("round", [x0 + 16, bot - 136, x1 - 16, bot - 72], fill=C["deep"], radius=11)
        c.text((cxs, bot - 104), st["warn"], fit(st["warn"], gapw - 64, 21, 800),
               fill=C["red_lt"], anchor="mm")
        c.text((cxs, bot - 54), st["key"], fit(st["key"], gapw - 50, 22, 900), fill="#5A4310",
               anchor="ma")
        # the taper that pulls this strand into the cord below
        c.shape("poly", [(x0 + 6, bot), (x1 - 6, bot), (500 + (cxs - 500) * 0.16, bot + 68)],
                gradient=GOLD_SOFT, angle=90, opacity=205)

    c.shape("round", [212, bot + 64, 788, bot + 148], gradient=GOLD, angle=20, radius=42,
            shadow=dict(offset=(0, 12), blur=24, alpha=120, color="#04140C"))
    c.text((500, bot + 106), p["cord"], fit(p["cord"], 470, 32, 900), fill=C["deep"], anchor="mm")
    for dx in (-256, 256):
        c.diamond(500 + dx, bot + 106, 13, fill=C["deep"])
    c.photo(p["photo"], cx=900, bottom=1150, height=304)
    c.text((470, 1052), p["pill"], fit(p["pill"], 740, 26, 800), fill=C["gold_lt"], anchor="ma")
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F4 the baited hook
def bait_hook(p):
    """The publishing invitation nobody asked for: a gold hook with the message hung on it as
    bait, the marks that give the journal away, and the researcher who stopped to look."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=20, cell=168, color=C["gold"])
    c.glow(330, 760, 340, C["red"], 58)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=146, size=64, dark=True, subw=880)

    # the line, the J of the hook, and its barb -- drawn before the card, which hangs on it
    hx, hy, hr = 318, 498, 58
    c.line([(hx - hr, 420), (hx - hr, hy)], C["gold_dk"], 6)
    arc = [(hx + hr * math.cos(math.radians(a)), hy + hr * math.sin(math.radians(a)))
           for a in range(0, 181, 5)]
    c.line(arc, C["gold"], 11)                       # the bend of the J, opening upward
    tipx = hx + hr
    c.line([(tipx, hy), (tipx, hy - 44)], C["gold"], 11)
    c.shape("poly", [(tipx, hy - 58), (tipx + 15, hy - 22), (tipx - 15, hy - 22)],
            gradient=GOLD, angle=0)
    c.line([(hx, hy + hr), (hx, 564)], C["gold_dk"], 4)   # the bait hangs off the bend

    # the message dangling from it
    mx0, my0, mx1, my1 = 64, 564, 556, 884
    c.shape("round", [mx0, my0, mx1, my1], fill=C["cream"], radius=14,
            shadow=dict(offset=(0, 16), blur=30, alpha=130, color="#04140C"))
    c.shape("round", [mx0, my0, mx1, my0 + 50], gradient=[C["red"], "#8E2B2B"], angle=0, radius=14)
    c.text((mx1 - 20, my0 + 26), p["mail_from"], fit(p["mail_from"], 430, 22, 800), fill="#FFEFEF",
           anchor="rm")
    c.text((mx1 - 20, my0 + 88), p["mail_subject"], fit(p["mail_subject"], 440, 29, 900),
           fill=C["ink"], anchor="rm")
    hrule(c, mx0 + 20, mx1 - 20, my0 + 116, color=C["sand"], width=1.6)
    yy = my0 + 142
    for ln in p["mail_lines"]:
        c.text((mx1 - 20, yy), ln, fit(ln, 440, 22, 700), fill=C["muted"], anchor="ra")
        yy += 40
    chip(c, (mx0 + mx1) / 2, my1 - 38, p["mail_cta"], fit(p["mail_cta"], 360, 23, 900),
         fill=C["red"], fg="#FFFFFF", padx=22, h=48)

    # what gives it away, under the bait
    c.text((556, 918), p["flags_head"], fit(p["flags_head"], 330, 27, 900), fill=C["gold_lt"],
           anchor="ra")
    for i, fl in enumerate(p["flags"]):
        yy = 968 + i * 44
        c.shape("poly", [(548, yy - 14), (548, yy + 14), (518, yy)], fill=C["red"])
        c.text((506, yy), fl, fit(fl, 440, 23, 800), fill=C["ivory"], anchor="rm")

    c.photo(p["photo"], cx=812, bottom=1150, height=612)
    chip(c, 790, 1092, p["rule"], fit(p["rule"], 420, 25, 900), gradient=GOLD, fg=C["deep"],
         padx=24, h=56, shadow=dict(offset=(0, 10), blur=20, alpha=120, color="#04140C"))
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F5 the verdict lamps
def verdict_lamps(p):
    """The four decisions a journal or a committee can return, as a column of lamps: only one
    is lit at a time, and each one asks for a different reply."""
    c = Canvas(C["ivory"])
    c.gradient_bg([C["ivory"], C["cream"], C["sand"]], angle=100)
    c.girih(alpha=24, cell=158, color=C["gold"])
    c.lockup(W - 66, 96, size=94)
    head_block(c, p, y0=146, size=64, subw=880)

    hx0, hx1 = 104, 288
    c.shape("round", [hx0, 452, hx1, 1108], gradient=[C["deep"], C["forest"], C["night"]],
            angle=110, radius=34, shadow=dict(offset=(0, 16), blur=30, alpha=100, color="#6B5C3A"))
    c.shape("round", [hx0 + 9, 461, hx1 - 9, 1099], outline=C["gold_dk"], width=1.6, radius=27)

    for i, v in enumerate(p["verdicts"]):
        cy = 532 + i * 160
        lamp(c, (hx0 + hx1) / 2, cy, 52, v.get("lit", False), v.get("face", C["jade"]),
             ring=C["gold_dk"])
        x1 = 1012
        lit = v.get("lit", False)
        c.shape("round", [328, cy - 66, x1, cy + 66], fill="#FFFFFF" if lit else C["cream"],
                radius=16, outline=C["gold"] if lit else C["sand"], width=2.6 if lit else 1.4,
                shadow=dict(offset=(0, 8), blur=16, alpha=70, color="#6B5C3A") if lit else None)
        c.text((x1 - 26, cy - 34), v["t"], fit(v["t"], 620, 30, 900), fill=C["forest"], anchor="rm")
        c.text((x1 - 26, cy + 2), v["d"], fit(v["d"], 620, 22, 700), fill=C["muted"], anchor="rm")
        fdo = fit(v["do"], 420, 21, 900)
        chip(c, x1 - 26 - measure(v["do"], fdo)[0] / 2 - 18, cy + 42, v["do"], fdo,
             fill=C["forest"], fg=C["gold_lt"], padx=18, h=38)

    gold_rule(c)
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F6 result -> recommendation
def link_rows(p):
    """Every recommendation hangs off a result by a gold ring; a recommendation with nothing
    on the other side of the ring is a wish, and the committee cuts it."""
    c = Canvas(C["emerald"])
    c.gradient_bg([C["forest"], C["emerald"], C["deep"]], angle=120)
    c.girih(alpha=20, cell=172, color=C["gold"])
    c.glow(540, 800, 380, C["jade"], 65)
    c.lockup(W - 66, 96, size=94, dark=True)
    head_center(c, p, y0=156, size=60, maxw=930)

    c.text((944, 462), p["col_a"], font("cairo", 26, 900), fill=C["gold_lt"], anchor="ma")
    c.text((280, 462), p["col_b"], font("cairo", 26, 900), fill=C["gold_lt"], anchor="ma")

    for i, r in enumerate(p["links"]):
        cy = 552 + i * 134
        broken = r.get("broken", False)
        for side, (x0, x1) in (("a", (588, 1012)), ("b", (68, 492))):
            txt = r["a"] if side == "a" else r["b"]
            f = fit(txt, x1 - x0 - 48, 25, 800)
            if broken:                     # an orphan recommendation: both halves struck out
                c.shape("round", [x0, cy - 52, x1, cy + 52], fill=(255, 255, 255, 12), radius=14,
                        outline=C["red"], width=2)
                c.text(((x0 + x1) / 2, cy), txt, f, fill=C["red_lt"], anchor="mm")
            elif side == "b":
                c.shape("round", [x0, cy - 52, x1, cy + 52], gradient=[C["gold_lt"], C["gold"]],
                        angle=100, radius=14,
                        shadow=dict(offset=(0, 8), blur=16, alpha=90, color="#04140C"))
                c.text(((x0 + x1) / 2, cy), txt, f, fill=C["deep"], anchor="mm")
            else:
                c.shape("round", [x0, cy - 52, x1, cy + 52], fill=(255, 255, 255, 22), radius=14,
                        outline=C["gold_dk"], width=1.8)
                c.text(((x0 + x1) / 2, cy), txt, f, fill=C["ivory"], anchor="mm")
        if broken:
            c.line([(504, cy - 22), (576, cy + 22)], C["red"], 5)
            c.line([(504, cy + 22), (576, cy - 22)], C["red"], 5)
        else:
            c.ring(540, cy, 42, 11, stops=GOLD, angle=40, shadow=True)
            c.ring(506, cy, 28, 9, stops=GOLD_SOFT, angle=40)
            c.ring(574, cy, 28, 9, stops=GOLD_SOFT, angle=40)

    chip(c, 540, 1096, p["pill"], fit(p["pill"], 700, 27, 900), gradient=GOLD, fg=C["deep"],
         padx=28, h=58, shadow=dict(offset=(0, 9), blur=18, alpha=110, color="#04140C"))
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ F7 the page with its rulers
def page_rulers(p):
    """Formatting seen the way the page itself sees it: rulers on two edges, gold margin
    guides, a styles panel on the right and a table of contents that builds itself."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], C["deep"], C["emerald"]], angle=100)
    c.girih(alpha=20, cell=168, color=C["gold"])
    c.lockup(W - 66, 96, size=94, dark=True)
    head_block(c, p, y0=146, size=64, dark=True, subw=880)

    px0, py0, px1, py1 = 112, 504, 640, 1110
    c.shape("round", [px0, py0 - 44, px1, py0 - 8], fill=C["sand"], radius=6)
    scale_ticks(c, px0 + 14, px1 - 14, py0 - 12, n=20, color=C["gold_dk"], up=True, long_every=4)
    c.shape("round", [px0 - 44, py0, px0 - 8, py1], fill=C["sand"], radius=6)
    for i in range(17):
        yy = py0 + 16 + i * ((py1 - py0 - 32) / 16)
        c.line([(px0 - 38 if i % 4 else px0 - 42, yy), (px0 - 14, yy)], C["gold_dk"],
               2.4 if i % 4 == 0 else 1.6)

    c.shape("round", [px0, py0, px1, py1], fill="#FFFFFF", radius=6,
            shadow=dict(offset=(0, 16), blur=30, alpha=130, color="#04140C"))
    mg = p["margin"]
    for (xa, ya, xb, yb) in ((px0 + mg["r"], py0, px0 + mg["r"], py1),
                             (px1 - mg["l"], py0, px1 - mg["l"], py1),
                             (px0, py0 + mg["t"], px1, py0 + mg["t"]),
                             (px0, py1 - mg["b"], px1, py1 - mg["b"])):
        dashed(c, [(xa, ya), (xb, yb)], color=C["gold"], width=2, dash=12, gap=9)

    yy = py0 + mg["t"] + 18
    for ln in p["page_lines"]:
        if ln["k"] == "h":
            f = fit(ln["t"], 320, 26, 900)
            c.text((px1 - mg["l"] - 14, yy), ln["t"], f, fill=C["forest"], anchor="ra")
            c.shape("rect", [px1 - mg["l"] - 14 - measure(ln["t"], f)[0], yy + 38,
                             px1 - mg["l"] - 14, yy + 41], fill=C["gold"])
            yy += 62
        else:
            n = ln.get("n", 3)
            for k in range(n):
                c.shape("round", [px0 + mg["r"] + 14, yy + k * 22,
                                  px1 - mg["l"] - 14 - (0 if k < n - 1 else 130),
                                  yy + k * 22 + 11], fill=C["sand"], radius=5)
            yy += n * 22 + 20

    # the styles panel: what the headings are actually made of
    sx0, sx1 = 688, 1012
    c.shape("round", [sx0, py0, sx1, 866], fill=(255, 255, 255, 20), radius=16,
            outline=C["gold_dk"], width=1.8)
    c.text((sx1 - 22, py0 + 22), p["styles_head"], fit(p["styles_head"], 270, 25, 900),
           fill=C["gold_lt"], anchor="ra")
    hrule(c, sx0 + 20, sx1 - 20, py0 + 68, color=C["gold_dk"], width=1.4, opacity=150)
    for i, st in enumerate(p["styles"]):
        yy = py0 + 92 + i * 62
        c.shape("round", [sx0 + 18, yy, sx1 - 18, yy + 50],
                fill=C["forest"] if i == 0 else (255, 255, 255, 14), radius=10)
        c.text((sx1 - 36, yy + 25), st["t"], fit(st["t"], 170, 24, 900), fill=C["ivory"], anchor="rm")
        c.text((sx0 + 36, yy + 25), st["v"], font("latin", 17), fill=C["gold_lt"], anchor="lm")

    # the contents that writes itself from those styles
    c.shape("round", [sx0, 892, sx1, 1110], gradient=GOLD, angle=25, radius=16,
            shadow=dict(offset=(0, 10), blur=20, alpha=110, color="#04140C"))
    c.text((sx1 - 22, 916), p["toc_head"], fit(p["toc_head"], 258, 25, 900), fill=C["deep"],
           anchor="ra")
    for i, t in enumerate(p["toc"]):
        yy = 982 + i * 42
        c.text((sx1 - 22, yy), t, fit(t, 240, 22, 800), fill=C["deep"], anchor="rm")
        c.diamond(sx0 + 28, yy, 6, fill="#5A4310")
    gold_rule(c)
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


TEMPLATES.update({
    "pillar_build": pillar_build,
    "caliper_check": caliper_check,
    "braid_align": braid_align,
    "bait_hook": bait_hook,
    "verdict_lamps": verdict_lamps,
    "link_rows": link_rows,
    "page_rulers": page_rulers,
})
