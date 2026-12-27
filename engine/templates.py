"""
Post layouts for المنهجية. Each template takes a content dict (from a batch's
content.json) and returns a finished Canvas. Templates are reused week to week
with new copy, so the brand stays consistent while each post looks different.
"""
import math

from kit import (C, RING, WARM, W, H, Canvas, font, measure)


def check_bullet(c, x_right, y, text, f, color, dot_fill=None, gap=58):
    """RTL bullet with a gradient check circle on the right."""
    r = 19
    cx = x_right - r
    if dot_fill:
        c.shape("ellipse", [cx - r, y - r, cx + r, y + r], fill=dot_fill)
    else:
        c.shape("ellipse", [cx - r, y - r, cx + r, y + r], gradient=WARM, angle=45)
    c.text((cx, y + 1), "✓", font("latin", 22), fill="#FFFFFF", anchor="mm")
    c.text((x_right - gap, y), text, f, fill=color, anchor="rm")


# ------------------------------------------------------------------ 1
def spotlight_dark(p):
    """Dark premium: big headline, a row of 4 badges, 3 bullets."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["plum"]], angle=115)
    c.glow(930, 230, 420, C["purple"], 150)
    c.glow(120, 1120, 320, C["pink"], 70)
    c.dots(70, 80, 7, 4, gap=24, color="#FFFFFF", alpha=70)
    c.plus(470, 120, color="#FFFFFF")
    c.plus(95, 560, size=18, thick=6, color=C["gold"])
    c.tri(70, 1080, 22, color="#FFFFFF", rot=0)

    c.logo(W - 165, 125, 185)

    # kicker
    kf = font("almarai-xb", 26)
    kw, _ = measure(p["kicker"], kf)
    x1 = W - 70
    c.shape("round", [x1 - kw - 44, 262, x1, 312], fill=(255, 255, 255, 0),
            outline=C["gold"], width=2.5, radius=25)
    c.text((x1 - 22, 288), p["kicker"], kf, fill=C["gold"], anchor="rm")

    c.text((W - 66, 340), p["title1"], font("kufi", 98, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 66, 470), p["title2"], font("kufi", 80, 900), gradient=list(reversed(WARM)), angle=0)

    # badges row (RTL: first badge on the right)
    n = len(p["badges"])
    bw, gap = 188, 28
    total = n * bw + (n - 1) * gap
    x_start = (W + total) / 2
    y0, y1 = 640, 640 + bw
    for i, b in enumerate(p["badges"]):
        x_r = x_start - i * (bw + gap)
        box = [x_r - bw, y0, x_r, y1]
        if i == 0:
            c.shape("round", box, gradient=RING, angle=60, radius=36,
                    shadow=dict(offset=(0, 16), blur=26, alpha=110, color="#000000"))
        else:
            c.shape("round", box, fill=(255, 255, 255, 26), radius=36,
                    outline=list(RING), width=3, angle=60)
        cx = x_r - bw / 2
        c.text((cx, y0 + bw / 2 - 10), b, font("latin", 70), fill="#FFFFFF", anchor="mm")
        c.text((cx, y1 - 30), p.get("badge_label", ""), font("almarai-bold", 22),
               fill="#FFFFFF" if i == 0 else "#D9C6E6", anchor="mm")

    y = 912
    for t in p["bullets"]:
        check_bullet(c, W - 70, y, t, font("almarai-bold", 33), "#FFFFFF")
        y += 68

    c.footer(dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 2
def steps_light(p):
    """Light background, diagonal purple header, numbered journey cards."""
    c = Canvas(C["paper"])
    c.shape("poly", [(0, 0), (W, 0), (W, 360), (0, 470)], gradient=[C["violet"], C["purple"], C["magenta"]], angle=20)
    c.dots(80, 300, 6, 3, gap=24, color="#FFFFFF", alpha=110)
    c.plus(300, 300, color="#FFFFFF")
    c.plus(1030, 470, color=C["ink"])
    c.dots(860, 1100, 6, 3, gap=22, color=C["purple"], alpha=90)

    c.logo(165, 128, 175)
    c.text((W - 66, 62), p["title1"], font("kufi", 74, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=80, color="#2A0F3A"))
    c.text((W - 66, 172), p["title2"], font("kufi", 74, 900), fill=C["gold"], anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=80, color="#2A0F3A"))
    c.text((W - 70, 296), p["subtitle"], font("almarai-bold", 30), fill="#F3E8FA", anchor="ra")

    steps = p["steps"]
    top, row_h, gap = 512, 104, 18
    xr = W - 112
    # connector line
    c.shape("rect", [xr - 3, top + row_h / 2, xr + 3, top + (len(steps) - 1) * (row_h + gap) + row_h / 2],
            gradient=RING, angle=90)
    for i, (title, desc) in enumerate(steps):
        y0 = top + i * (row_h + gap)
        cy = y0 + row_h / 2
        c.shape("round", [70, y0, xr, y0 + row_h], fill="#FFFFFF", radius=26,
                shadow=dict(offset=(0, 8), blur=16, alpha=28))
        c.shape("ellipse", [xr - 42, cy - 42, xr + 42, cy + 42], gradient=RING, angle=60 + i * 12,
                shadow=dict(offset=(0, 6), blur=12, alpha=60))
        c.text((xr, cy + 2), str(i + 1), font("latin", 38), fill="#FFFFFF", anchor="mm")
        c.text((xr - 66, cy - 18), title, font("kufi", 31, 800), fill=C["ink"], anchor="rm")
        c.text((xr - 66, cy + 24), desc, font("almarai", 24), fill=C["muted"], anchor="rm")

    c.footer(dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 3
def chart_gradient(p):
    """Vivid purple background, white card with a chart illustration, pill list."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], C["violet"], C["plum"]], angle=125)
    c.glow(90, 1180, 330, C["pink"], 90)
    c.glow(1000, 120, 300, "#C86BF0", 80)
    c.dots(860, 70, 6, 4, gap=24, color="#FFFFFF", alpha=80)
    c.plus(110, 300, color="#FFFFFF")
    c.tri(1018, 640, 22, color="#FFFFFF", rot=180)

    c.logo(165, 120, 170)
    c.text((W - 66, 240), p["title1"], font("kufi", 92, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=16, alpha=90, color="#1A0624"))
    c.text((W - 66, 400), p["title2"], font("almarai-xb", 40), fill=C["gold"], anchor="ra")

    # chart card
    x0, y0, x1, y1 = 110, 490, 970, 870
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=40,
            shadow=dict(offset=(0, 22), blur=34, alpha=110, color="#14031C"))
    # axes
    ax0, ay1 = x0 + 90, y1 - 70
    c.shape("rect", [ax0, y0 + 100, ax0 + 4, ay1], fill="#D9CFE0")
    c.shape("rect", [ax0, ay1 - 4, x1 - 60, ay1], fill="#D9CFE0")
    for k in range(1, 4):
        gy = ay1 - k * 75
        c.shape("rect", [ax0 + 4, gy - 1, x1 - 60, gy + 1], fill="#F0EAF4")
    heights = [0.34, 0.52, 0.44, 0.68, 0.6, 0.86]
    n = len(heights)
    span = (x1 - 60) - (ax0 + 30)
    bw = span / n * 0.56
    pts = []
    for i, hgt in enumerate(heights):
        bx = ax0 + 30 + i * span / n + (span / n - bw) / 2
        by = ay1 - hgt * 280
        c.shape("round", [bx, by, bx + bw, ay1 - 4], gradient=[C["gold"], C["orange"], C["pink"], C["purple"]],
                angle=90, radius=12)
        pts.append((bx + bw / 2, by - 34))
    c.line(pts, C["plum"], 5)
    for (px, py) in pts:
        c.shape("ellipse", [px - 10, py - 10, px + 10, py + 10], fill="#FFFFFF", outline=C["plum"], width=4)
    # small stat chip on the card
    cf = font("almarai-xb", 24)
    label = p.get("card_label", "")
    if label:
        lw, _ = measure(label, cf)
        c.shape("round", [x0 + 30, y0 + 28, x0 + lw + 74, y0 + 78], gradient=RING, angle=0, radius=25)
        c.text((x0 + 52 + lw, y0 + 53), label, cf, fill="#FFFFFF", anchor="rm")

    # pills
    y = 930
    pf = font("almarai-xb", 30)
    for t in p["bullets"]:
        tw, _ = measure(t, pf)
        pw = tw + 110
        xr = W / 2 + pw / 2
        c.shape("round", [xr - pw, y - 32, xr, y + 32], fill=(255, 255, 255, 34), radius=32,
                outline="#FFFFFF", width=1.5)
        check_bullet(c, xr - 14, y, t, pf, "#FFFFFF", gap=56)
        y += 78

    c.footer(dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 4
def question_type(p):
    """Typographic hook: a big question, a highlighted answer and an offer pill."""
    c = Canvas("#FFFFFF")
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.ring(165, 285, 185, 22, stops=RING, angle=45)
    c.text((165, 285), "؟", font("kufi", 230, 900), gradient=list(reversed(RING)), angle=90, anchor="mm")
    c.dots(60, 600, 5, 5, gap=22, color=C["purple"], alpha=110)
    c.plus(480, 130, color=C["ink"])
    c.plus(95, 1090, size=18, thick=6, color=C["purple"])
    c.tri(990, 1095, 24, color=C["ink"], rot=0)
    c.shape("poly", [(W, 960), (W, 1350), (690, 1350)], gradient=[C["mist"], "#E4D6EE"], angle=90)

    c.logo(W - 150, 110, 160)

    c.text((W - 66, 240), p["title1"], font("kufi", 112, 900), fill=C["ink"], anchor="ra")
    c.text((W - 66, 400), p["title2"], font("kufi", 84, 900), fill=C["purple"], anchor="ra")

    hf = font("almarai-xb", 48)
    c.highlight((W - 70, 590), p["line1"], hf, color="#FFE08A")
    c.text((W - 70, 590), p["line1"], hf, fill=C["ink"], anchor="ra")
    c.text((W - 70, 672), p["line2"], font("almarai-bold", 38), fill=C["muted"], anchor="ra")

    # offer pill
    of = font("kufi", 42, 800)
    ow, _ = measure(p["offer"], of)
    xr = W - 70
    c.shape("round", [xr - ow - 90, 780, xr, 866], gradient=RING, angle=0, radius=43,
            shadow=dict(offset=(0, 14), blur=22, alpha=80, color="#5B1A78"))
    c.text((xr - 45, 823), p["offer"], of, fill="#FFFFFF", anchor="rm")

    yy = 945
    for t in p["howto"]:
        c.text((W - 70, yy), t, font("almarai-bold", 32), fill=C["ink"], anchor="ra")
        yy += 52

    c.footer(dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 5
def grid_cards(p):
    """Purple header band and a 2x3 grid of service cards with icons."""
    c = Canvas(C["paper"])
    c.shape("poly", [(0, 0), (W, 0), (W, 440), (0, 340)], gradient=[C["magenta"], C["purple"], C["violet"]], angle=160)
    c.dots(860, 330, 6, 3, gap=22, color="#FFFFFF", alpha=100)
    c.plus(330, 300, color="#FFFFFF")

    c.logo(160, 120, 165)
    c.text((W - 66, 62), p["title1"], font("kufi", 76, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=80, color="#2A0F3A"))
    c.text((W - 66, 176), p["title2"], font("kufi", 60, 900), fill=C["gold"], anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=80, color="#2A0F3A"))

    cards = p["cards"]
    cols, rows = 2, (len(cards) + 1) // 2
    gx0, gx1, gy0, gy1 = 70, W - 70, 470, 1112
    gap = 26
    cw = (gx1 - gx0 - gap) / cols
    ch = (gy1 - gy0 - (rows - 1) * gap) / rows
    for i, (icon, title, desc) in enumerate(cards):
        col = i % cols          # 0 = right column (RTL)
        row = i // cols
        xr = gx1 - col * (cw + gap)
        y0 = gy0 + row * (ch + gap)
        c.shape("round", [xr - cw, y0, xr, y0 + ch], fill="#FFFFFF", radius=30,
                shadow=dict(offset=(0, 10), blur=18, alpha=30))
        icx, icy = xr - 62, y0 + ch / 2
        c.shape("ellipse", [icx - 40, icy - 40, icx + 40, icy + 40], gradient=RING, angle=45 + i * 15)
        c.text((icx, icy + 2), icon, font("latin", 36), fill="#FFFFFF", anchor="mm")
        c.text((xr - 122, icy - 20), title, font("kufi", 27, 800), fill=C["ink"], anchor="rm")
        c.text((xr - 122, icy + 24), desc, font("almarai", 23), fill=C["muted"], anchor="rm")

    c.footer(dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 6 (batch-02)
def _squiggle(c, x0, x1, y, color, amp=5, step=14, width=3.5):
    import math as _m
    pts, x = [], x0
    while x <= x1:
        pts.append((x, y + amp * _m.sin((x - x0) / step * _m.pi)))
        x += 4
    c.line(pts, color, width)


def myth_fact(p):
    """Dark: a crossed-out myth card and an overlapping bright fact card (myth vs. fact)."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#2E0D3D", C["plum"]], angle=100)
    c.glow(880, 760, 420, C["purple"], 140)
    c.glow(140, 330, 300, C["pink"], 60)
    c.dots(70, 1102, 6, 2, gap=22, color="#FFFFFF", alpha=70)
    c.plus(330, 225, color=C["gold"])
    c.tri(1030, 300, 20, color="#FFFFFF", rot=0)

    c.logo(160, 118, 160)
    c.text((W - 66, 52), p["title1"], font("kufi", 74, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=90, color="#000000"))
    c.text((W - 66, 170), p["subtitle"], font("almarai-xb", 34), fill=C["gold"], anchor="ra")

    # --- myth card (muted, struck through)
    mx0, my0, mx1, my1 = 70, 268, W - 70, 548
    c.shape("round", [mx0, my0, mx1, my1], fill=(255, 255, 255, 22), radius=34,
            outline=C["pink"], width=2.5)
    tf = font("almarai-xb", 28)
    tw, _ = measure(p["myth_tag"], tf)
    c.shape("round", [mx1 - tw - 64, my0 - 26, mx1 - 30, my0 + 26], fill=C["pink"], radius=26)
    c.text((mx1 - 47, my0 + 1), p["myth_tag"], tf, fill="#FFFFFF", anchor="rm")
    mf = font("kufi", 46, 800)
    y = my0 + 62
    for line in p["myth"]:
        lw, lh = measure(line, mf)
        c.text((mx1 - 50, y), line, mf, fill="#CDB9D8", anchor="ra")
        sy = y + 46
        c.line([(mx1 - 50 - lw - 10, sy + 6), (mx1 - 40, sy - 6)], C["pink"], 7)
        y += 92
    # big X seal
    cx, cy, r = mx0 + 110, (my0 + my1) / 2 + 6, 74
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], fill=C["pink"],
            shadow=dict(offset=(0, 12), blur=20, alpha=110, color="#000000"))
    c.line([(cx - 30, cy - 30), (cx + 30, cy + 30)], "#FFFFFF", 14)
    c.line([(cx - 30, cy + 30), (cx + 30, cy - 30)], "#FFFFFF", 14)

    # --- fact card (bright, overlapping the myth card)
    fx0, fy0, fx1, fy1 = 70, 590, W - 70, 975
    c.shape("round", [fx0, fy0, fx1, fy1], fill="#FFFFFF", radius=40,
            shadow=dict(offset=(0, 26), blur=36, alpha=150, color="#0B0110"))
    c.shape("round", [fx0, fy0, fx0 + 16, fy1], gradient=RING, angle=90, radius=8)
    tw, _ = measure(p["fact_tag"], tf)
    c.shape("round", [fx1 - tw - 64, fy0 - 26, fx1 - 30, fy0 + 26], gradient=RING, angle=0, radius=26,
            shadow=dict(offset=(0, 8), blur=14, alpha=80, color="#2A0F3A"))
    c.text((fx1 - 47, fy0 + 1), p["fact_tag"], tf, fill="#FFFFFF", anchor="rm")
    c.text((fx1 - 50, fy0 + 52), p["fact"][0], font("kufi", 70, 900), gradient=[C["magenta"], C["purple"], C["violet"]],
           angle=0, anchor="ra")
    c.text((fx1 - 50, fy0 + 172), p["fact"][1], font("kufi", 44, 800), fill=C["ink"], anchor="ra")
    c.text((fx1 - 50, fy0 + 262), p["fact"][2], font("almarai-bold", 32), fill=C["muted"], anchor="ra")
    cx, cy, r = fx0 + 120, fy0 + 175, 80
    c.ring(cx, cy, r, 14, stops=RING, angle=45)
    c.text((cx, cy + 4), "✓", font("latin", 84), gradient=list(reversed(RING)), angle=90, anchor="mm")

    # chips
    cf = font("almarai-xb", 27)
    n = len(p["chips"])
    gap = 18
    cw = (W - 140 - gap * (n - 1)) / n
    for i, t in enumerate(p["chips"]):
        xr = W - 70 - i * (cw + gap)
        c.shape("round", [xr - cw, 1012, xr, 1080], fill=(255, 255, 255, 30), radius=34,
                outline=C["gold"], width=2)
        c.text((xr - cw / 2, 1046), t, cf, fill="#FFFFFF", anchor="mm")

    c.footer(dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 7 (batch-02)
def _bubble(c, side, y, lines, fill, ink, f, screen, tail=True):
    x0s, x1s = screen
    pad, lh = 26, 46
    w = max(measure(l, f)[0] for l in lines) + pad * 2
    h = lh * len(lines) + pad * 1.2
    if side == "right":
        bx1 = x1s - 22
        bx0 = bx1 - w
    else:
        bx0 = x0s + 22
        bx1 = bx0 + w
    c.shape("round", [bx0, y, bx1, y + h], fill=fill, radius=24,
            shadow=dict(offset=(0, 4), blur=6, alpha=30, color="#2A0F3A"))
    if tail:
        if side == "right":
            c.shape("poly", [(bx1 - 20, y), (bx1 + 14, y), (bx1 - 4, y + 22)], fill=fill)
        else:
            c.shape("poly", [(bx0 + 20, y), (bx0 - 14, y), (bx0 + 4, y + 22)], fill=fill)
    yy = y + pad * 0.6 + lh / 2
    for l in lines:
        c.text((bx1 - pad, yy), l, f, fill=ink, anchor="rm")
        yy += lh
    return y + h


def chat_phone(p):
    """Vivid purple: a phone mock-up with a WhatsApp-style chat as the focal point, plus floating stickers."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["magenta"], C["purple"], C["violet"]], angle=140)
    c.glow(540, 760, 460, "#E08BFF", 110)
    c.glow(1000, 1200, 280, C["orange"], 70)
    c.dots(60, 420, 5, 6, gap=24, color="#FFFFFF", alpha=90)
    c.plus(1010, 330, color="#FFFFFF")
    c.plus(70, 1000, size=18, thick=6, color=C["gold"])

    c.logo(160, 118, 160)
    c.text((W - 66, 40), p["title1"], font("kufi", 80, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=90, color="#2A0F3A"))
    c.text((W - 66, 150), p["title2"], font("kufi", 80, 900), fill=C["gold"], anchor="ra",
           shadow=dict(offset=(0, 6), blur=14, alpha=90, color="#2A0F3A"))

    # phone body
    px0, py0, px1, py1 = 245, 300, 835, 1135
    c.shape("round", [px0, py0, px1, py1], fill=C["night"], radius=72,
            shadow=dict(offset=(0, 30), blur=40, alpha=150, color="#14031C"))
    sx0, sy0, sx1, sy1 = px0 + 18, py0 + 18, px1 - 18, py1 - 18
    c.shape("round", [sx0, sy0, sx1, sy1], fill="#EFE6F3", radius=56)
    # chat header
    c.shape("round", [sx0, sy0, sx1, sy0 + 120], fill=C["violet"], radius=56)
    c.shape("rect", [sx0, sy0 + 70, sx1, sy0 + 120], fill=C["violet"])
    c.shape("round", [(sx0 + sx1) / 2 - 60, sy0 + 12, (sx0 + sx1) / 2 + 60, sy0 + 30], fill=C["night"], radius=9)
    ax = sx1 - 70
    c.shape("ellipse", [ax - 32, sy0 + 50, ax + 32, sy0 + 114], fill="#FFFFFF")
    c.logo(ax, sy0 + 82, 44, badge=False)
    c.text((ax - 48, sy0 + 66), "المنهجية", font("almarai-xb", 30), fill="#FFFFFF", anchor="rm")
    c.text((ax - 48, sy0 + 102), "متصل الآن", font("almarai", 22), fill="#E2C9F0", anchor="rm")

    bf = font("almarai-bold", 29)
    y = sy0 + 152
    y = _bubble(c, "right", y, p["student"], "#D9FDD3", C["ink"], bf, (sx0, sx1)) + 26
    for msg in p["replies"]:
        y = _bubble(c, "left", y, msg, "#FFFFFF", C["ink"], bf, (sx0, sx1)) + 20
    # typing indicator
    c.shape("round", [sx0 + 22, y, sx0 + 132, y + 56], fill="#FFFFFF", radius=28)
    for k in range(3):
        cx = sx0 + 50 + k * 27
        c.shape("ellipse", [cx - 8, y + 20, cx + 8, y + 36], fill=[C["purple"], C["magenta"], C["pink"]][k])
    # input bar
    c.shape("round", [sx0 + 18, sy1 - 82, sx1 - 96, sy1 - 22], fill="#FFFFFF", radius=30)
    c.text((sx1 - 120, sy1 - 52), "اكتب رسالتك…", font("almarai", 24), fill=C["muted"], anchor="rm")
    c.shape("ellipse", [sx1 - 84, sy1 - 84, sx1 - 20, sy1 - 20], fill=C["green"])
    c.shape("poly", [(sx1 - 66, sy1 - 66), (sx1 - 34, sy1 - 52), (sx1 - 66, sy1 - 38)], fill="#FFFFFF")

    # floating stickers overlapping the phone edges
    sf = font("kufi", 34, 900)
    t = p["sticker1"]
    tw, _ = measure(t, sf)
    c.shape("round", [W - 40 - tw - 70, 300, W - 40, 380], gradient=list(reversed(WARM)), angle=0, radius=40,
            shadow=dict(offset=(0, 14), blur=20, alpha=110, color="#2A0F3A"))
    c.text((W - 40 - 35, 338), t, sf, fill=C["ink"], anchor="rm")
    t = p["sticker2"]
    tw, _ = measure(t, sf)
    c.shape("round", [40, 960, 40 + tw + 70, 1040], fill="#FFFFFF", radius=40,
            shadow=dict(offset=(0, 14), blur=20, alpha=110, color="#2A0F3A"))
    c.text((40 + tw + 35, 998), t, sf, fill=C["purple"], anchor="rm")

    c.footer(dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ 8 (batch-02)
def before_after(p):
    """Light: the same page before (marked up, messy) and after (structured, ticked), side by side."""
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.shape("poly", [(0, 1350), (0, 1010), (420, 1350)], gradient=[C["mist"], "#E4D6EE"], angle=90)
    c.dots(70, 1010, 5, 3, gap=22, color=C["purple"], alpha=90)
    c.plus(500, 200, color=C["ink"])
    c.tri(1020, 300, 20, color=C["purple"], rot=0)

    c.logo(160, 118, 160)
    c.text((W - 66, 40), p["title1"], font("kufi", 84, 900), fill=C["ink"], anchor="ra")
    hf = font("kufi", 84, 900)
    c.text((W - 66, 160), p["title2"], hf, gradient=[C["magenta"], C["purple"], C["violet"]], angle=0, anchor="ra")

    top, bot = 340, 990
    # BEFORE (right side, read first in RTL)
    bx0, bx1 = 590, 1020
    c.shape("round", [bx0, top, bx1, bot], fill="#F2EEF4", radius=30, outline="#D5CBDC", width=2,
            shadow=dict(offset=(0, 10), blur=18, alpha=30))
    lf = font("almarai-xb", 28)
    c.shape("round", [bx1 - 150, top - 28, bx1 - 30, top + 28], fill="#8E8496", radius=28)
    c.text((bx1 - 90, top + 1), p["before_tag"], lf, fill="#FFFFFF", anchor="mm")
    y = top + 80
    widths = [0.9, 0.75, 0.95, 0.6, 0.85, 0.7, 0.92, 0.55, 0.8, 0.88]
    for i, wv in enumerate(widths):
        x1 = bx1 - 40
        x0 = x1 - (bx1 - bx0 - 80) * wv
        c.shape("round", [x0, y, x1, y + 14], fill="#CFC5D6", radius=7)
        if i in (1, 4, 7):
            _squiggle(c, x0, x1, y + 26, "#E0245E", amp=4, step=10, width=3)
        y += 52
    # red margin notes
    nf = font("almarai-xb", 26)
    for (ny, note) in zip((450, 640, 830), p["notes"]):
        nw, _ = measure(note, nf)
        c.shape("round", [bx0 + 40, ny, bx0 + nw + 76, ny + 48], fill="#FFE3EA", radius=12, outline="#E0245E", width=2)
        c.text((bx0 + nw + 58, ny + 24), note, nf, fill="#C21A50", anchor="rm")

    # AFTER (left side)
    ax0, ax1 = 60, 490
    c.shape("round", [ax0, top, ax1, bot], fill="#FFFFFF", radius=30,
            shadow=dict(offset=(0, 22), blur=30, alpha=70, color="#4B1A5E"))
    c.shape("round", [ax0, top, ax1, top + 92], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0, radius=30)
    c.shape("rect", [ax0, top + 60, ax1, top + 92], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0)
    c.shape("round", [ax1 - 150, top - 28, ax1 - 30, top + 28], gradient=list(reversed(WARM)), angle=0, radius=28,
            shadow=dict(offset=(0, 8), blur=14, alpha=70, color="#5B1A78"))
    c.text((ax1 - 90, top + 1), p["after_tag"], lf, fill=C["ink"], anchor="mm")
    c.text(((ax0 + ax1) / 2, top + 58), p["after_title"], font("kufi", 32, 800), fill="#FFFFFF", anchor="mm")
    y = top + 140
    sf = font("kufi", 31, 800)
    for i, sec in enumerate(p["sections"]):
        cy = y + i * 92
        r = 22
        cx = ax1 - 50
        c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=RING, angle=45 + i * 20)
        c.text((cx, cy + 1), "✓", font("latin", 24), fill="#FFFFFF", anchor="mm")
        c.text((cx - 40, cy), sec, sf, fill=C["ink"], anchor="rm")
        c.shape("round", [ax0 + 34, cy + 30, cx - 40, cy + 36], fill="#EFE6F5", radius=3)

    # arrow disc between the two pages
    cx, cy, r = 540, 665, 62
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=RING, angle=45,
            shadow=dict(offset=(0, 12), blur=20, alpha=100, color="#5B1A78"))
    c.shape("poly", [(cx - 30, cy), (cx + 4, cy - 30), (cx + 4, cy - 12), (cx + 30, cy - 12),
                     (cx + 30, cy + 12), (cx + 4, cy + 12), (cx + 4, cy + 30)], fill="#FFFFFF")

    bl = font("almarai-xb", 36)
    c.highlight((W / 2, 1030), p["line"], bl, color="#FFE08A", anchor="ma")
    c.text((W / 2, 1030), p["line"], bl, fill=C["ink"], anchor="ma")

    c.footer(dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-03
def ticker_board(p):
    """Dark: a trading-terminal panel (candles + a financial-items sheet being ticked) as the focal point."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#2E0D3D", C["plum"]], angle=100)
    c.glow(880, 640, 420, C["purple"], 120)
    c.glow(140, 300, 260, C["pink"], 60)
    c.dots(870, 1095, 7, 3, gap=22, color="#FFFFFF", alpha=60)
    c.plus(470, 110, color="#FFFFFF")
    c.plus(80, 1000, size=18, thick=6, color=C["gold"])

    c.logo(150, 112, 150)
    kf = font("almarai-xb", 26)
    kw, _ = measure(p["kicker"], kf)
    x1 = W - 66
    c.shape("round", [x1 - kw - 44, 52, x1, 102], outline=C["gold"], width=2.5, radius=25)
    c.text((x1 - 22, 78), p["kicker"], kf, fill=C["gold"], anchor="rm")
    c.text((W - 62, 128), p["title1"], font("kufi", 78, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 62, 242), p["title2"], font("kufi", 76, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")

    # terminal panel
    x0, y0, x1p, y1 = 60, 400, 1020, 960
    c.shape("round", [x0, y0, x1p, y1], fill="#1A0723", radius=34, outline="#5E2C78", width=2,
            shadow=dict(offset=(0, 24), blur=34, alpha=120, color="#000000"))
    c.shape("round", [x0, y0, x1p, y0 + 70], fill="#2B0E3A", radius=34)
    c.shape("rect", [x0, y0 + 40, x1p, y0 + 70], fill="#2B0E3A")
    for i, col in enumerate([C["pink"], C["gold"], C["green"]]):
        cx = x0 + 44 + i * 30
        c.shape("ellipse", [cx - 9, y0 + 26, cx + 9, y0 + 44], fill=col)
    c.text((x1p - 34, y0 + 36), p["panel_label"], font("latin", 22), fill="#CDB6DD", anchor="rm")

    # candles (left half): abstract, no values
    gx0, gx1, gy0, gy1 = x0 + 40, 500, y0 + 110, y1 - 60
    for k in range(1, 4):
        yy = gy0 + k * (gy1 - gy0) / 4
        c.shape("rect", [gx0, yy, gx1, yy + 1.5], fill="#3B1850")
    import math as _m
    n = 9
    prev = 0.35
    cw = (gx1 - gx0) / n
    pts = []
    for i in range(n):
        v = 0.30 + 0.05 * i + 0.09 * _m.sin(i * 1.7)
        o, cl = prev, v
        hi, lo = max(o, cl) + 0.07, min(o, cl) - 0.06
        cx = gx0 + cw * (i + 0.5)
        Y = lambda q: gy1 - q * (gy1 - gy0)
        up = cl >= o
        col = C["green"] if up else C["pink"]
        c.shape("rect", [cx - 2, Y(hi), cx + 2, Y(lo)], fill=col)
        c.shape("round", [cx - cw * 0.3, Y(max(o, cl)), cx + cw * 0.3, Y(min(o, cl)) + 4], fill=col, radius=4)
        pts.append((cx, Y(cl)))
        prev = cl
    c.line(pts, C["gold"], 4)
    for (px, py) in pts[-1:]:
        c.shape("ellipse", [px - 11, py - 11, px + 11, py + 11], fill=C["gold"])

    # financial items sheet (right half), ticked
    sx0, sx1 = 540, x1p - 36
    c.shape("round", [sx0, y0 + 100, sx1, y1 - 40], fill="#FFFFFF", radius=24)
    c.shape("round", [sx0, y0 + 100, sx1, y0 + 170], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0, radius=24)
    c.shape("rect", [sx0, y0 + 140, sx1, y0 + 170], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0)
    c.text((sx1 - 26, y0 + 136), p["sheet_title"], font("almarai-xb", 28), fill="#FFFFFF", anchor="rm")
    rf = font("almarai-bold", 27)
    for i, item in enumerate(p["items"]):
        cy = y0 + 215 + i * 66
        c.text((sx1 - 26, cy), item, rf, fill=C["ink"], anchor="rm")
        r = 17
        ccx = sx0 + 40
        c.shape("ellipse", [ccx - r, cy - r, ccx + r, cy + r], gradient=WARM, angle=45)
        c.text((ccx, cy + 1), "✓", font("latin", 19), fill="#FFFFFF", anchor="mm")
        c.shape("round", [ccx + 30, cy - 4, ccx + 120, cy + 4], fill="#EFE6F5", radius=4)
        if i < len(p["items"]) - 1:
            c.shape("rect", [sx0 + 20, cy + 33, sx1 - 20, cy + 34.5], fill="#EEE7F3")

    # bullets as a row of chips
    bf = font("almarai-xb", 27)
    y = 1010
    widths = [measure(b, bf)[0] + 56 for b in p["chips"]]
    gap = 14
    total = sum(widths) + gap * (len(widths) - 1)
    xr = W / 2 + total / 2
    for b, wv in zip(p["chips"], widths):
        c.shape("round", [xr - wv, y, xr, y + 56], fill=(255, 255, 255, 30), outline="#FFFFFF", width=1.5, radius=28)
        c.text((xr - wv / 2, y + 28), b, bf, fill="#FFFFFF", anchor="mm")
        xr -= wv + gap

    c.footer(dark=True, cta=p["cta"])
    return c


def clipboard_check(p):
    """Vivid purple: a giant gradient tick slashes behind a clipboard checklist (the 'before you submit' list)."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["violet"], C["purple"], C["magenta"]], angle=120)
    c.glow(250, 900, 420, C["pink"], 110)
    c.dots(80, 1080, 6, 3, gap=22, color="#FFFFFF", alpha=80)
    c.plus(990, 1050, color="#FFFFFF")
    c.tri(70, 470, 20, color=C["gold"], rot=0)

    # giant tick behind everything (the focal stroke)
    c.shape("poly", [(40, 760), (110, 690), (300, 900), (980, 230), (1060, 310), (300, 1060)],
            gradient=list(reversed(WARM)), angle=40, shadow=dict(offset=(0, 20), blur=30, alpha=90, color="#3A0F4F"))

    c.logo(W - 150, 112, 150)
    c.text((66, 50), p["title1"], font("kufi", 84, 900), fill="#FFFFFF", anchor="la",
           shadow=dict(offset=(0, 8), blur=18, alpha=80, color="#2A0838"))
    c.text((66, 168), p["title2"], font("kufi", 84, 900), fill=C["gold"], anchor="la")

    # clipboard
    bx0, by0, bx1, by1 = 330, 330, 1000, 1050
    c.shape("round", [bx0, by0, bx1, by1], fill="#5B2A16", radius=34,
            shadow=dict(offset=(0, 26), blur=36, alpha=120, color="#2A0838"))
    c.shape("round", [bx0, by0, bx1, by1], gradient=["#B57A4A", "#8E5530"], angle=90, radius=34)
    c.shape("round", [bx0 + 24, by0 + 56, bx1 - 24, by1 - 24], fill="#FFFFFF", radius=20)
    cx = (bx0 + bx1) / 2
    c.shape("round", [cx - 110, by0 - 26, cx + 110, by0 + 64], gradient=["#E6E1EA", "#A9A2B0"], angle=90, radius=20,
            shadow=dict(offset=(0, 6), blur=10, alpha=80, color="#000000"))
    c.shape("ellipse", [cx - 18, by0 - 12, cx + 18, by0 + 24], fill="#5B5363")
    c.text((bx1 - 60, by0 + 110), p["board_title"], font("kufi", 38, 900), fill=C["ink"], anchor="rm")
    c.shape("round", [bx0 + 60, by0 + 168, bx1 - 60, by0 + 172], fill="#EADFF1", radius=2)
    f = font("almarai-xb", 32)
    sf = font("almarai", 24)
    for i, (t, sub) in enumerate(p["items"]):
        y = by0 + 228 + i * 132
        r = 34
        x = bx1 - 60 - r
        c.shape("round", [x - r, y - r, x + r, y + r], fill="#FFFFFF", outline=C["purple"], width=4, radius=12)
        c.text((x + 2, y + 2), "✓", font("latin", 40), fill=C["purple"], anchor="mm")
        c.text((x - r - 24, y - 18), t, f, fill=C["ink"], anchor="rm")
        c.text((x - r - 24, y + 26), sub, sf, fill=C["muted"], anchor="rm")
        if i < len(p["items"]) - 1:
            c.shape("rect", [bx0 + 60, y + 66, bx1 - 60, y + 67.5], fill="#F0E8F5")

    # sticker
    stf = font("kufi", 30, 900)
    sw, _ = measure(p["sticker"], stf)
    c.shape("round", [60, 1100 - 42, 60 + sw + 70, 1100 + 30], fill="#FFFFFF", radius=36,
            shadow=dict(offset=(0, 10), blur=16, alpha=90, color="#2A0838"))
    c.text((60 + (sw + 70) / 2, 1094), p["sticker"], stf, fill=C["purple"], anchor="mm")

    c.footer(y=1260, dark=True, cta=p["cta"])
    return c


def diagonal_split(p):
    """Light: the canvas cut on a diagonal — an Arabic word above, its English twin below, a translation band between."""
    c = Canvas("#FFFFFF")
    c.gradient_bg(["#FFFFFF", C["paper"]], angle=90)
    # purple wedge (top-right) and a warm band along the cut
    c.shape("poly", [(0, 0), (W, 0), (W, 520), (0, 760)], gradient=[C["violet"], C["purple"], C["magenta"]], angle=20)
    c.shape("poly", [(0, 760), (W, 520), (W, 600), (0, 840)], gradient=list(reversed(WARM)), angle=0,
            shadow=dict(offset=(0, 14), blur=24, alpha=70, color="#5B1A78"))
    c.dots(70, 470, 7, 3, gap=22, color="#FFFFFF", alpha=80)
    c.dots(860, 1110, 6, 3, gap=22, color=C["purple"], alpha=90)
    c.plus(990, 960, color=C["ink"])
    c.plus(470, 80, color="#FFFFFF")

    c.logo(150, 108, 140)
    c.text((W - 66, 52), p["kicker"], font("almarai-xb", 34), fill=C["gold"], anchor="ra")
    # giant Arabic word on the purple side
    c.text((W - 60, 120), p["word_ar"], font("kufi", 190, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 12), blur=24, alpha=90, color="#2A0838"))
    c.text((W - 66, 418), p["sub_ar"], font("almarai-xb", 38), fill="#F3E3FB", anchor="ra")
    # band text, following the cut (kept horizontal, centred on it)
    bf = font("kufi", 34, 900)
    c.shape("round", [300, 618, 780, 690], fill="#FFFFFF", radius=36,
            shadow=dict(offset=(0, 10), blur=18, alpha=80, color="#5B1A78"))
    c.text((540, 652), p["band"], bf, fill=C["purple"], anchor="mm")
    # swap disc on the cut
    cx, cy, r = 905, 600, 58
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], fill="#FFFFFF",
            shadow=dict(offset=(0, 10), blur=18, alpha=90, color="#5B1A78"))
    c.text((cx, cy + 4), "⇅", font("latin", 62), fill=C["purple"], anchor="mm")
    # giant English word on the white side
    c.text((66, 860), p["word_en"], font("latin", 150), gradient=[C["violet"], C["purple"], C["magenta"]], angle=0,
           anchor="la")
    c.text((70, 1040), p["sub_en"], font("almarai-xb", 34), fill=C["ink"], anchor="la")
    lf = font("almarai-bold", 28)
    y = 1100
    widths = [measure(b, lf)[0] + 50 for b in p["chips"]]
    xl = 66
    for b, wv in zip(p["chips"], widths):
        c.shape("round", [xl, y, xl + wv, y + 52], fill="#F1E6F8", radius=26)
        c.text((xl + wv / 2, y + 26), b, lf, fill=C["purple"], anchor="mm")
        xl += wv + 12

    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-04
def big_number(p):
    """Vivid purple: one giant ring-gradient numeral is the focal point; the items it counts
    stack beside it as white tabs that grow out of the number (big-number typography)."""
    from PIL import Image as _I, ImageDraw as _D
    from kit import S as _S, linear_gradient as _lg
    c = Canvas(C["purple"])
    c.gradient_bg([C["violet"], C["purple"], "#B02FB8"], angle=125)
    c.glow(300, 700, 460, C["magenta"], 120)
    c.glow(950, 1150, 300, C["orange"], 60)
    c.dots(860, 1090, 6, 3, gap=22, color="#FFFFFF", alpha=80)
    c.plus(70, 300, color="#FFFFFF")
    c.tri(1010, 330, 18, color=C["gold"], rot=30)

    c.logo(150, 112, 150)
    c.text((W - 66, 44), p["title1"], font("kufi", 78, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=80, color="#2A0838"))
    c.text((W - 66, 158), p["title2"], font("kufi", 64, 900), fill=C["gold"], anchor="ra")

    # the numeral: a thick white ring behind, the digit in the ring gradient on top
    nx, ny = 300, 720
    c.shape("ellipse", [nx - 250, ny - 250, nx + 250, ny + 250], fill=(255, 255, 255, 30))
    c.ring(nx, ny, 250, 16, stops=list(reversed(WARM)), angle=40)
    nf = font("latin", 470)
    mask = _I.new("L", c.im.size, 0)
    _D.Draw(mask).text((_S * nx, _S * (ny + 10)), p["number"], font=nf, fill=255, anchor="mm")
    c.shadow_from(mask, offset=(0, 18), blur=26, alpha=120, color="#2A0838")
    c.paste_masked(c.grad_for(mask, ["#FFFFFF", "#FFE7A0", C["gold"]], 90), mask)
    c.text((nx, ny + 300), p["number_label"], font("almarai-xb", 34), fill="#FFFFFF", anchor="mm")

    # tabs (RTL: right aligned), each joined to the ring by a thin connector
    items = p["items"]
    step = 118 if len(items) <= 5 else 112
    y0 = ny - (len(items) - 1) * step / 2
    x1 = W - 66
    f = font("almarai-xb", 34)
    x0 = min(600, x1 - max(measure(it, f)[0] for it in items) - 120)
    for i, it in enumerate(items):
        y = y0 + i * step
        ang_y = ny - 250 + 500 * (i + 0.5) / len(items)
        c.line([(nx + 250 * 0.96, ang_y), (x0 - 4, y)], "#FFFFFF", 2)
        c.shape("round", [x0, y - 40, x1, y + 40], fill="#FFFFFF", radius=40,
                shadow=dict(offset=(0, 10), blur=16, alpha=70, color="#2A0838"))
        r = 26
        cx = x1 - 14 - r
        c.shape("ellipse", [cx - r, y - r, cx + r, y + r], gradient=list(reversed(WARM)), angle=45)
        c.text((cx, y + 2), str(i + 1), font("latin", 26), fill="#FFFFFF", anchor="mm")
        c.text((cx - r - 20, y), it, f, fill=C["ink"], anchor="rm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def _sheet(w, h, rot, draw_fn, shadow=True):
    """A paper sheet drawn at 2x by draw_fn(d, img), rotated, with its own soft shadow."""
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    from kit import S as _S
    W2, H2 = int(w * _S), int(h * _S)
    pad = 80 * _S
    img = _I.new("RGBA", (W2 + 2 * pad, H2 + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = _I.new("L", img.size, 0)
        _D.Draw(sh).rounded_rectangle([pad, pad + 24 * _S, pad + W2, pad + H2 + 24 * _S], radius=22 * _S, fill=95)
        sh = sh.filter(_F.GaussianBlur(22 * _S))
        img.paste((42, 12, 58, 255), (0, 0), sh)
    page = _I.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = _D.Draw(page)
    d.rounded_rectangle([0, 0, W2 - 1, H2 - 1], radius=22 * _S, fill="#FFFFFF")
    draw_fn(d, page)
    img.alpha_composite(page, (pad, pad))
    return img.rotate(rot, resample=_I.BICUBIC, expand=True)


def layered_papers(p):
    """Light: three paper sheets fanned on top of each other — raw data, the statistical
    output, the interpreted result with the hypothesis ticked — the story of an analysis."""
    from kit import S as _S, rgb as _rgb
    c = Canvas("#FFFFFF")
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(260, 760, 380, C["purple"], 50)
    c.glow(900, 1000, 300, C["orange"], 40)
    c.dots(70, 1090, 6, 3, gap=22, color=C["purple"], alpha=90)
    c.plus(1000, 1120, color=C["ink"])
    c.tri(980, 420, 18, color=C["pink"], rot=0)

    c.logo(150, 112, 150)
    c.text((W - 66, 44), p["title1"], font("kufi", 80, 900), fill=C["ink"], anchor="ra")
    c.text((W - 66, 160), p["title2"], font("kufi", 80, 900), gradient=[C["violet"], C["purple"], C["magenta"]],
           angle=0, anchor="ra")
    c.text((W - 70, 300), p["kicker"], font("almarai-xb", 32), fill=C["muted"], anchor="ra")
    S_ = _S
    grey = _rgb("#E3DAEA")

    def raw(d, img):          # sheet 1: a grid of raw data
        w, h = img.size
        d.rectangle([0, 0, w, 54 * S_], fill=_rgb("#D9CFE2"))
        d.text((w - 26 * S_, 27 * S_), p["sheets"][0], font=font("almarai-xb", 24), fill=_rgb(C["ink"]),
               anchor="rm", direction="rtl", language="ar")
        for r in range(9):
            for k in range(5):
                x = 28 * S_ + k * (w - 56 * S_) / 5
                y = 80 * S_ + r * 40 * S_
                d.rounded_rectangle([x, y, x + (w - 56 * S_) / 5 - 14 * S_, y + 14 * S_], radius=6 * S_, fill=grey)

    def out(d, img):          # sheet 2: an output table with a highlighted column
        w, h = img.size
        d.rectangle([0, 0, w, 54 * S_], fill=_rgb(C["plum"]))
        d.text((w - 26 * S_, 27 * S_), p["sheets"][1], font=font("almarai-xb", 24), fill="#FFFFFF",
               anchor="rm", direction="rtl", language="ar")
        cw = (w - 56 * S_) / 4
        d.rounded_rectangle([28 * S_ + 0 * cw - 6 * S_, 70 * S_, 28 * S_ + cw - 8 * S_, h - 24 * S_], radius=10 * S_,
                            fill=_rgb("#FFF1C7"))
        for r in range(8):
            for k in range(4):
                x = 28 * S_ + k * cw
                y = 86 * S_ + r * 44 * S_
                col = _rgb(C["orange"]) if k == 0 and r in (2, 5) else grey
                d.rounded_rectangle([x, y, x + cw - 22 * S_, y + 14 * S_], radius=6 * S_, fill=col)

    def res(d, img):          # sheet 3: a bar chart + the hypothesis line, ticked
        w, h = img.size
        d.rectangle([0, 0, w, 54 * S_], fill=_rgb(C["purple"]))
        d.text((w - 26 * S_, 27 * S_), p["sheets"][2], font=font("almarai-xb", 24), fill="#FFFFFF",
               anchor="rm", direction="rtl", language="ar")
        cols = [C["purple"], C["magenta"], C["pink"], C["orange"], C["yellow"]]
        base = 300 * S_
        bw = (w - 120 * S_) / 5
        for k, hh in enumerate([90, 130, 112, 170, 205]):
            x = 60 * S_ + k * bw
            d.rounded_rectangle([x + 10 * S_, base - hh * S_, x + bw - 10 * S_, base], radius=8 * S_, fill=_rgb(cols[k]))
        d.line([(40 * S_, base), (w - 40 * S_, base)], fill=_rgb("#CFC3D8"), width=3 * S_)
        # hypothesis row
        y = 350 * S_
        d.rounded_rectangle([28 * S_, y, w - 28 * S_, y + 66 * S_], radius=33 * S_, fill=_rgb("#E7F7EE"))
        cx, cy, r = w - 64 * S_, y + 33 * S_, 22 * S_
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_rgb(C["green"]))
        d.line([(cx - 10 * S_, cy), (cx - 2 * S_, cy + 9 * S_), (cx + 12 * S_, cy - 9 * S_)], fill="#FFFFFF", width=5 * S_)
        d.text((cx - 36 * S_, cy), p["hypothesis"], font=font("almarai-xb", 26), fill=_rgb("#146B3A"),
               anchor="rm", direction="rtl", language="ar")

    for (w, h, rot, fn, cx, cy) in ((470, 470, 9, raw, 330, 690),
                                    (470, 440, -5, out, 470, 770),
                                    (560, 440, 2.5, res, 600, 850)):
        sh = _sheet(w, h, rot, fn)
        c.im.alpha_composite(sh, (int(cx * _S - sh.width / 2), int(cy * _S - sh.height / 2)))
    # chips
    lf = font("almarai-bold", 28)
    y = 1100
    xr = W - 66
    for b in p["chips"]:
        wv = measure(b, lf)[0] + 50
        c.shape("round", [xr - wv, y, xr, y + 54], fill=C["purple"], radius=27)
        c.text((xr - wv / 2, y + 27), b, lf, fill="#FFFFFF", anchor="mm")
        xr -= wv + 12
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


def quartile_stairs(p):
    """Dark: an isometric staircase of four blocks Q4 → Q1, a journal landing on the top
    step; the climb is the focal point (isometric-style stacks)."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["plum"]], angle=115)
    c.glow(760, 640, 420, C["purple"], 150)
    c.glow(150, 1150, 300, C["pink"], 60)
    c.dots(70, 470, 6, 4, gap=22, color="#FFFFFF", alpha=70)
    c.plus(1010, 420, color="#FFFFFF")
    c.plus(400, 360, size=18, thick=6, color=C["gold"])

    c.logo(150, 112, 150)
    kf = font("almarai-xb", 26)
    kw, _ = measure(p["kicker"], kf)
    c.shape("round", [W - 66 - kw - 44, 40, W - 66, 90], outline=C["gold"], width=2.5, radius=25,
            fill=(255, 255, 255, 0))
    c.text((W - 88, 66), p["kicker"], kf, fill=C["gold"], anchor="rm")
    c.text((W - 66, 104), p["title1"], font("kufi", 84, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 66, 222), p["title2"], font("kufi", 84, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")

    # isometric steps, left (Q4, low) to right (Q1, high)
    base_y = 1010
    bw, dx, dy = 200, 70, 46
    heights = [110, 200, 290, 380]
    labels = ["Q4", "Q3", "Q2", "Q1"]
    fronts = [["#5A2A72", "#47205C"], ["#7B1FA2", "#5E1880"], ["#A62BB5", "#7E2290"], ["#E8457E", "#C2309E"]]
    x_left = 110
    for i, (h, lab) in enumerate(zip(heights, labels)):
        x0 = x_left + i * bw
        x1 = x0 + bw
        top = base_y - h
        c.shape("poly", [(x0, top), (x1, top), (x1 + dx, top - dy), (x0 + dx, top - dy)],
                gradient=["#FFFFFF", "#E9D8F2"] if i == 3 else ["#B98ACB", "#9C6AB2"], angle=0)
        c.shape("poly", [(x1, top), (x1 + dx, top - dy), (x1 + dx, base_y - dy), (x1, base_y)], fill=fronts[i][1])
        c.shape("rect", [x0, top, x1, base_y], gradient=fronts[i], angle=90)
        c.text(((x0 + x1) / 2, top + 70), lab, font("latin", 58), fill="#FFFFFF", anchor="mm")
        c.shape("rect", [x0 + 30, top + 112, x1 - 30, top + 116], fill=(255, 255, 255, 90))
    # journal on the top step
    jx0, jy1 = x_left + 3 * bw + 42, base_y - heights[3] - dy / 2 - 6
    jw, jh = 150, 196
    c.shape("round", [jx0, jy1 - jh, jx0 + jw, jy1], gradient=[C["gold"], C["orange"]], angle=90, radius=12,
            shadow=dict(offset=(0, 14), blur=20, alpha=120, color="#000000"))
    c.shape("rect", [jx0 + 16, jy1 - jh + 26, jx0 + jw - 16, jy1 - jh + 66], fill="#FFFFFF")
    c.text((jx0 + jw / 2, jy1 - jh + 47), "JOURNAL", font("latin", 20), fill=C["plum"], anchor="mm")
    for k in range(3):
        c.shape("rect", [jx0 + 22, jy1 - 100 + k * 22, jx0 + jw - 22 - (k % 2) * 30, jy1 - 92 + k * 22],
                fill=(255, 255, 255, 170))
    # caption line under the stairs
    c.text((W - 66, 1050), p["line"], font("almarai-xb", 34), fill="#FFFFFF", anchor="ra")
    lf = font("almarai-bold", 27)
    xr, y = W - 66, 1110
    for b in p["chips"]:
        wv = measure(b, lf)[0] + 46
        c.shape("round", [xr - wv, y, xr, y + 52], fill=(255, 255, 255, 34), outline=C["gold"], width=2, radius=26)
        c.text((xr - wv / 2, y + 26), b, lf, fill="#FFFFFF", anchor="mm")
        xr -= wv + 12
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-05
def _note(w, h, rot, color, lines, f, ink):
    """A sticky note (2x), slightly curled shadow, rotated."""
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    from kit import S as _S, rgb as _rgb
    W2, H2, pad = int(w * _S), int(h * _S), 60 * _S
    img = _I.new("RGBA", (W2 + 2 * pad, H2 + 2 * pad), (0, 0, 0, 0))
    sh = _I.new("L", img.size, 0)
    _D.Draw(sh).polygon([(pad + 10 * _S, pad + 20 * _S), (pad + W2, pad + 26 * _S),
                         (pad + W2 - 6 * _S, pad + H2 + 22 * _S), (pad + 16 * _S, pad + H2 + 12 * _S)], fill=110)
    img.paste((20, 6, 28, 255), (0, 0), sh.filter(_F.GaussianBlur(16 * _S)))
    d = _D.Draw(img)
    d.rectangle([pad, pad, pad + W2, pad + H2], fill=_rgb(color))
    d.rectangle([pad + W2 * 0.3, pad - 14 * _S, pad + W2 * 0.7, pad + 22 * _S], fill=(255, 255, 255, 150))
    yy = pad + 70 * _S
    for ln in lines:
        d.text((pad + W2 - 30 * _S, yy), ln, font=f, fill=_rgb(ink), anchor="rm", direction="rtl", language="ar")
        yy += 58 * _S
    return img.rotate(rot, resample=_I.BICUBIC, expand=True)


def thesis_cover(p):
    """Dark: a bound thesis standing in 3-D (cover, spine, page block) whose cover carries
    crossed-out draft titles and one glowing final title — the title is the focal point
    (journal/thesis cover mock-up). A sticky note and three ticks sit beside it."""
    from kit import S as _S
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["plum"]], angle=120)
    c.glow(330, 760, 420, C["magenta"], 120)
    c.glow(900, 300, 260, C["purple"], 120)
    c.dots(880, 1080, 6, 3, gap=22, color="#FFFFFF", alpha=70)
    c.plus(990, 420, color="#FFFFFF")
    c.tri(70, 330, 18, color=C["gold"], rot=20)

    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 80, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 66, 160), p["title2"], font("kufi", 70, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")

    # the book: page block (right), cover face, spine (left)
    x0, y0, x1, y1 = 120, 360, 590, 1080
    dep = 46
    c.shape("poly", [(x1, y0), (x1 + dep, y0 + dep * 0.6), (x1 + dep, y1 + dep * 0.6), (x1, y1)], fill="#EFE8F3")
    for k in range(9):
        yy = y0 + 40 + k * (y1 - y0 - 80) / 8
        c.line([(x1 + 4, yy), (x1 + dep - 4, yy + dep * 0.6)], "#D6CBE0", 1.5)
    c.shape("poly", [(x0, y1), (x1, y1), (x1 + dep, y1 + dep * 0.6), (x0 + dep, y1 + dep * 0.6)], fill="#2A0C38")
    c.shape("round", [x0, y0, x1, y1], gradient=[C["violet"], C["plum"]], angle=90, radius=14,
            shadow=dict(offset=(0, 30), blur=40, alpha=150, color="#000000"))
    c.shape("rect", [x0, y0, x0 + 38, y1], gradient=["#3A1250", C["violet"]], angle=0)
    c.shape("round", [x0 + 66, y0 + 34, x1 - 30, y1 - 34], outline=C["gold"], width=3, radius=10)
    c.shape("round", [x0 + 78, y0 + 46, x1 - 42, y1 - 46], outline=(255, 212, 92, 255), width=1, radius=8)
    cx = (x0 + 38 + x1) / 2
    c.text((cx, y0 + 110), p["cover_kicker"], font("almarai-xb", 28), fill=C["gold"], anchor="mm")
    c.shape("rect", [cx - 60, y0 + 146, cx + 60, y0 + 150], fill=C["gold"])
    # crossed-out drafts
    df = font("almarai-bold", 28)
    yy = y0 + 220
    for dft in p["drafts"]:
        c.text((cx, yy), dft, df, fill="#B9A3C8", anchor="mm")
        wv, _ = measure(dft, df)
        c.line([(cx - wv / 2 - 10, yy + 4), (cx + wv / 2 + 10, yy - 2)], C["pink"], 4)
        yy += 70
    # the final title, glowing
    c.glow(cx, yy + 120, 170, C["yellow"], 70)
    tf = font("kufi", 40, 900)
    for i, ln in enumerate(p["final"]):
        c.text((cx, yy + 70 + i * 74), ln, tf, fill="#FFFFFF", anchor="mm",
               shadow=dict(offset=(0, 6), blur=12, alpha=110, color="#000000"))
    c.shape("round", [cx - 150, yy + 70 + len(p["final"]) * 74 - 10, cx + 150, yy + 70 + len(p["final"]) * 74],
            gradient=RING, angle=0, radius=5)
    c.text((cx, y1 - 92), p["cover_foot"], font("almarai-bold", 24), fill="#D9C8E6", anchor="mm")

    # right column: ticks
    bf = font("almarai-xb", 36)
    xr, by = W - 66, 420
    for b in p["bullets"]:
        check_bullet(c, xr, by, b, bf, "#FFFFFF", gap=62)
        by += 92
    # sticky note
    note = _note(360, 250, 5, C["gold"], p["note"], font("almarai-xb", 30), C["plum"])
    c.im.alpha_composite(note, (int(820 * _S - note.width / 2), int(900 * _S - note.height / 2)))
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def _bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3
        b = 3 * (1 - t) ** 2 * t
        cc = 3 * (1 - t) * t ** 2
        d = t ** 3
        out.append((a * p0[0] + b * p1[0] + cc * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + cc * p2[1] + d * p3[1]))
    return out


def route_timeline(p):
    """Vivid purple: a winding road climbs the post in an S from bottom to top, four
    numbered stations on it and the finished data sheet as the flag at the summit —
    the journey of one questionnaire (path / timeline)."""
    from PIL import Image as _I, ImageDraw as _D
    from kit import S as _S, rgb as _rgb
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], C["violet"], "#5E1A7E"], angle=135)
    c.glow(780, 420, 360, C["pink"], 110)
    c.glow(200, 1050, 300, C["orange"], 70)
    c.dots(860, 1040, 6, 3, gap=22, color="#FFFFFF", alpha=80)
    c.plus(1000, 1150, color="#FFFFFF")
    c.tri(60, 880, 16, color=C["gold"], rot=10)

    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 84, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#2A0838"))
    c.text((W - 66, 160), p["title2"], font("kufi", 64, 900), fill=C["gold"], anchor="ra")

    st = [(250, 1080), (820, 900), (260, 690), (800, 480)]
    pts = _bez((-20, 1120), (100, 1100), (170, 1090), st[0])
    pts += _bez(st[0], (520, 1060), (640, 960), st[1])[1:]
    pts += _bez(st[1], (980, 820), (420, 780), st[2])[1:]
    pts += _bez(st[2], (100, 600), (560, 520), st[3])[1:]
    pts += _bez(st[3], (920, 450), (980, 400), (1040, 370))[1:]
    c.line(pts, "#3B0F55", 74)
    lay = _I.new("L", c.im.size, 0)
    _D.Draw(lay).line([(x * _S, y * _S) for x, y in pts], fill=255, width=60 * _S, joint="curve")
    c.paste_masked(c.grad_for(lay, list(reversed(RING)), 90), lay)
    # dashed centre line
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        if int(acc / 26) % 2 == 0:
            c.line([a, b], "#FFFFFF", 5)
        acc += seg
    lf = font("almarai-xb", 34)
    sf = font("almarai-bold", 25)
    for i, ((x, y), lab, sub) in enumerate(zip(st, p["stations"], p["subs"])):
        c.shape("ellipse", [x - 50, y - 50, x + 50, y + 50], fill="#FFFFFF",
                shadow=dict(offset=(0, 10), blur=16, alpha=110, color="#2A0838"))
        c.ring(x, y, 50, 8, stops=RING, angle=45)
        c.text((x, y + 3), str(i + 1), font("latin", 44), fill=C["plum"], anchor="mm")
        right = x < 540
        tx = x + 78 if right else x - 78
        wv = max(measure(lab, lf)[0], measure(sub, sf)[0]) + 50
        bx0, bx1 = (tx, tx + wv) if right else (tx - wv, tx)
        c.shape("round", [bx0, y - 62, bx1, y + 62], fill="#FFFFFF", radius=26,
                shadow=dict(offset=(0, 10), blur=16, alpha=90, color="#2A0838"))
        c.text((bx1 - 25, y - 18), lab, lf, fill=C["plum"], anchor="rm")
        c.text((bx1 - 25, y + 28), sub, sf, fill=C["muted"], anchor="rm")
    # summit flag: a little data sheet
    fx, fy = 990, 372
    c.shape("round", [fx - 52, fy - 70, fx + 52, fy + 50], fill="#FFFFFF", radius=12,
            shadow=dict(offset=(0, 10), blur=14, alpha=110, color="#2A0838"))
    c.shape("rect", [fx - 52, fy - 70, fx + 52, fy - 44], fill=C["green"])
    for r in range(4):
        for k in range(3):
            c.shape("round", [fx - 40 + k * 28, fy - 30 + r * 18, fx - 20 + k * 28, fy - 22 + r * 18], fill="#E1D7E9", radius=3)
    # chip
    gf = font("almarai-xb", 30)
    chip = p["chip"]
    wv, _ = measure(chip, gf)
    c.shape("round", [66, 330, 66 + wv + 50, 386], fill=(255, 255, 255, 40), outline=C["gold"], width=2.5, radius=28)
    c.text((91 + wv / 2, 358), chip, gf, fill="#FFFFFF", anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def laptop_class(p):
    """Light: an open laptop is the focal point; on its screen a live online class —
    a lesson slide, a big play disc in the ring gradient, a LIVE badge, a progress bar
    and a lesson rail — with floating chips around it (device mock-up)."""
    c = Canvas("#FFFFFF")
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(540, 700, 430, C["purple"], 55)
    c.glow(930, 330, 220, C["orange"], 45)
    c.dots(140, 1050, 6, 3, gap=22, color=C["purple"], alpha=90)
    c.plus(80, 1010, color=C["ink"])
    c.tri(70, 370, 18, color=C["pink"], rot=0)

    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 84, 900), fill=C["ink"], anchor="ra")
    c.text((W - 66, 160), p["title2"], font("kufi", 84, 900), gradient=[C["violet"], C["purple"], C["magenta"]],
           angle=0, anchor="ra")

    # laptop
    sx0, sy0, sx1, sy1 = 150, 380, 930, 860
    c.shape("round", [sx0 - 22, sy0 - 22, sx1 + 22, sy1 + 22], fill="#2B2230", radius=30,
            shadow=dict(offset=(0, 24), blur=34, alpha=90, color="#2A0F3A"))
    c.shape("ellipse", [535, sy0 - 15, 545, sy0 - 5], fill="#5A4E60")
    c.shape("rect", [sx0, sy0, sx1, sy1], gradient=[C["plum"], C["night"]], angle=120)
    c.shape("poly", [(sx0 - 70, sy1 + 30), (sx1 + 70, sy1 + 30), (sx1 + 120, sy1 + 78), (sx0 - 120, sy1 + 78)],
            gradient=["#E6DFEA", "#C9BFD0"], angle=90)
    c.shape("round", [470, sy1 + 30, 610, sy1 + 44], fill="#B5A9BE", radius=6)
    # lesson rail (right side of screen, RTL)
    rx0 = sx1 - 230
    c.shape("rect", [rx0, sy0, sx1, sy1], fill=(255, 255, 255, 20))
    rf = font("almarai-xb", 24)
    for i, lab in enumerate(p["rail"]):
        yy = sy0 + 50 + i * 82
        on = i == 0
        c.shape("round", [rx0 + 16, yy - 30, sx1 - 16, yy + 30], fill=C["purple"] if on else (255, 255, 255, 28), radius=14)
        c.text((sx1 - 32, yy), lab, rf, fill="#FFFFFF", anchor="rm")
    # player
    px0, px1 = sx0 + 26, rx0 - 26
    pcx, pcy = (px0 + px1) / 2, sy0 + 200
    c.text((px1 - 6, sy0 + 46), p["lesson"], font("kufi", 34, 900), fill="#FFFFFF", anchor="rm")
    c.shape("ellipse", [pcx - 92, pcy - 92, pcx + 92, pcy + 92], fill=(255, 255, 255, 34))
    c.ring(pcx, pcy, 92, 10, stops=RING, angle=45)
    c.shape("poly", [(pcx - 26, pcy - 40), (pcx - 26, pcy + 40), (pcx + 44, pcy)], fill="#FFFFFF")
    c.shape("round", [px0 + 6, sy0 + 22, px0 + 120, sy0 + 66], fill="#E5394B", radius=22)
    c.shape("ellipse", [px0 + 20, sy0 + 37, px0 + 34, sy0 + 51], fill="#FFFFFF")
    c.text((px0 + 78, sy0 + 45), p["live"], font("almarai-xb", 24), fill="#FFFFFF", anchor="mm")
    by = sy1 - 60
    c.shape("round", [px0 + 6, by - 6, px1 - 6, by + 6], fill=(255, 255, 255, 50), radius=6)
    c.shape("round", [px1 - 6 - (px1 - px0) * 0.42, by - 6, px1 - 6, by + 6], gradient=list(reversed(RING)), angle=0, radius=6)
    c.shape("ellipse", [px1 - 6 - (px1 - px0) * 0.42 - 14, by - 14, px1 - 6 - (px1 - px0) * 0.42 + 14, by + 14], fill="#FFFFFF")
    for k in range(3):
        c.shape("round", [px0 + 40, sy0 + 330 + k * 26, px1 - 40 - k * 90, sy0 + 342 + k * 26], fill=(255, 255, 255, 60), radius=6)

    # floating chips around the laptop
    cf = font("almarai-xb", 30)
    for (txt, x, y, grad) in ((p["chips"][0], 900, 340, True), (p["chips"][1], 210, 930, False)):
        wv, _ = measure(txt, cf)
        x0 = x - wv / 2 - 32
        if grad:
            c.shape("round", [x0, y - 34, x0 + wv + 64, y + 34], gradient=RING, angle=0, radius=34,
                    shadow=dict(offset=(0, 10), blur=16, alpha=80, color="#5B1A78"))
            c.text((x, y), txt, cf, fill="#FFFFFF", anchor="mm")
        else:
            c.shape("round", [x0, y - 34, x0 + wv + 64, y + 34], fill="#FFFFFF", radius=34,
                    shadow=dict(offset=(0, 10), blur=16, alpha=60, color="#5B1A78"))
            c.text((x, y), txt, cf, fill=C["plum"], anchor="mm")
    c.text((W - 70, 1000), p["line"], font("kufi", 46, 900), fill=C["ink"], anchor="ra")
    c.text((W - 70, 1072), p["line2"], font("almarai-bold", 34), fill=C["muted"], anchor="ra")
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-06
def funnel_filter(p):
    """Vivid purple: a big glass funnel is the focal point — rough draft items drop in at the
    top (some struck out on the way), a ring of reviewer seals sits on the funnel's waist,
    and one validated tool card comes out of the spout (an infographic of arbitration)."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["violet"], C["purple"], "#5E1A7E"], angle=120)
    c.glow(540, 760, 430, C["pink"], 110)
    c.glow(940, 300, 260, C["orange"], 70)
    c.dots(70, 1110, 6, 3, gap=22, color="#FFFFFF", alpha=80)
    c.plus(1010, 520, color="#FFFFFF")
    c.tri(70, 640, 18, color=C["gold"], rot=20)

    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 82, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#2A0838"))
    c.text((W - 66, 158), p["title2"], font("kufi", 58, 900), fill=C["gold"], anchor="ra")

    # funnel body: wide mouth at y 420, waist at y 800, spout to 900
    top_y, mid_y, sp_y = 430, 790, 885
    L, R = 170, 910
    wl, wr = 470, 610
    c.shape("poly", [(L, top_y), (R, top_y), (wr, mid_y), (wr, sp_y), (wl, sp_y), (wl, mid_y)],
            fill=(255, 255, 255, 46), shadow=dict(offset=(0, 18), blur=30, alpha=90, color="#2A0838"))
    c.shape("poly", [(L + 18, top_y + 14), (L + 60, top_y + 14), (wl + 16, mid_y), (wl + 4, mid_y)],
            fill=(255, 255, 255, 70))                                    # glass highlight
    c.shape("ellipse", [L - 6, top_y - 34, R + 6, top_y + 34], fill=(255, 255, 255, 60),
            outline="#FFFFFF", width=4)
    # draft items falling into the mouth
    df = font("almarai-xb", 27)
    drops = p["drafts"]
    pos = [(300, 300, -8), (540, 270, 4), (780, 300, 9), (420, 370, 6), (680, 372, -6)]
    for (x, y, rot), (txt, bad) in zip(pos, drops):
        wv, _ = measure(txt, df)
        x0, x1 = x - wv / 2 - 24, x + wv / 2 + 24
        c.shape("round", [x0, y - 26, x1, y + 26], fill="#FFFFFF" if not bad else (255, 255, 255, 120), radius=14,
                shadow=dict(offset=(0, 8), blur=12, alpha=70, color="#2A0838"))
        c.text((x, y), txt, df, fill=C["plum"] if not bad else "#8E7A9A", anchor="mm")
        if bad:
            c.line([(x0 + 10, y + 4), (x1 - 10, y - 4)], C["pink"], 6)
    # reviewer seals on the waist (the panel of faculty members)
    seal_y = 640
    labels = p["seals"]
    xs = [380, 540, 700]
    for x, lab in zip(xs, labels):
        r = 62
        c.shape("ellipse", [x - r, seal_y - r, x + r, seal_y + r], fill="#FFFFFF",
                shadow=dict(offset=(0, 10), blur=16, alpha=110, color="#2A0838"))
        c.ring(x, seal_y, r, 9, stops=RING, angle=45)
        # mortarboard
        c.shape("poly", [(x - 30, seal_y - 14), (x, seal_y - 30), (x + 30, seal_y - 14), (x, seal_y + 2)], fill=C["plum"])
        c.shape("rect", [x - 16, seal_y - 6, x + 16, seal_y + 10], fill=C["plum"])
        c.text((x, seal_y + 34), lab, font("almarai-xb", 19), fill=C["plum"], anchor="mm")
    c.text((540, 540), p["panel"], font("almarai-xb", 30), fill="#FFFFFF", anchor="mm")
    # output card from the spout
    ox0, oy0, ox1, oy1 = 250, 930, 830, 1110
    c.shape("round", [ox0, oy0, ox1, oy1], fill="#FFFFFF", radius=30,
            shadow=dict(offset=(0, 20), blur=30, alpha=130, color="#1C0526"))
    c.shape("round", [ox0, oy0, ox1, oy0 + 16], gradient=RING, angle=0, radius=8)
    c.text((ox1 - 36, oy0 + 52), p["out_title"], font("kufi", 42, 900), fill=C["plum"], anchor="rm")
    c.text((ox1 - 36, oy0 + 116), p["out_sub"], font("almarai-bold", 28), fill=C["muted"], anchor="rm")
    cx, cy, r = ox0 + 86, (oy0 + oy1) / 2 + 6, 54
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=WARM, angle=45)
    c.text((cx, cy + 3), "✓", font("latin", 56), fill="#FFFFFF", anchor="mm")
    # arrow from spout to card
    c.shape("poly", [(520, 896), (560, 896), (540, 924)], fill=C["gold"])
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def cutout_paper(p):
    """Light: a full thesis page with a dashed cut line and a pair of scissors; the cut-out
    piece lifts off the page, tilted, already set as a journal article with Q1/Q2/Q3/Q4 tabs
    (extracting a publishable paper from a thesis)."""
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    from kit import S as _S, rgb as _rgb
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(300, 820, 380, C["pink"], 45)
    c.glow(860, 520, 330, C["purple"], 40)
    c.dots(900, 1110, 6, 3, gap=22, color=C["purple"], alpha=90)
    c.plus(70, 470, color=C["ink"])
    c.tri(1010, 1000, 18, color=C["orange"], rot=30)

    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 80, 900), fill=C["plum"], anchor="ra")
    c.text((W - 66, 156), p["title2"], font("kufi", 62, 900), gradient=[C["magenta"], C["purple"], C["violet"]],
           angle=0, anchor="ra")

    # the thesis page (left/back), with a window cut out of it
    px0, py0, px1, py1 = 90, 330, 640, 1100
    c.shape("round", [px0, py0, px1, py1], fill="#FFFFFF", radius=18,
            shadow=dict(offset=(0, 18), blur=28, alpha=60, color="#2A0F3A"))
    c.text((px0 + 40, py0 + 46), p["page_head"], font("kufi", 30, 900), fill=C["plum"], anchor="lm")
    for i in range(13):
        y = py0 + 100 + i * 40
        if 470 <= y <= 800:
            continue
        ww = 470 if i % 4 else 380
        c.shape("round", [px1 - 34 - ww, y, px1 - 34, y + 13], fill="#E4DCEA", radius=6)
    # cut window: dashed outline + shadow hole
    cx0, cy0, cx1, cy1 = 130, 470, 600, 790
    c.shape("round", [cx0, cy0, cx1, cy1], fill="#EAE3EF", radius=10)
    dash = 18
    x = cx0
    while x < cx1:
        c.line([(x, cy0), (min(x + dash, cx1), cy0)], C["purple"], 4)
        c.line([(x, cy1), (min(x + dash, cx1), cy1)], C["purple"], 4)
        x += dash * 2
    y = cy0
    while y < cy1:
        c.line([(cx0, y), (cx0, min(y + dash, cy1))], C["purple"], 4)
        c.line([(cx1, y), (cx1, min(y + dash, cy1))], C["purple"], 4)
        y += dash * 2
    # the lifted article, drawn on its own layer and rotated
    aw, ah = 520, 640
    k = _S
    art = _I.new("RGBA", (aw * k, ah * k), (0, 0, 0, 0))
    d = _D.Draw(art)
    d.rounded_rectangle([0, 0, aw * k - 1, ah * k - 1], radius=22 * k, fill="#FFFFFF")
    band = _I.new("RGBA", (aw * k, 120 * k))
    from kit import linear_gradient as _lg
    band = _lg((aw * k, 120 * k), [C["plum"], C["purple"]], 0)
    m = _I.new("L", band.size, 0)
    _D.Draw(m).rounded_rectangle([0, 0, aw * k - 1, 160 * k], radius=22 * k, fill=255)
    art.paste(band, (0, 0), m)
    ar = {"direction": "rtl", "language": "ar"}
    d.text((aw * k - 30 * k, 40 * k), p["journal"], font=font("latin", 26), fill="#FFFFFF", anchor="rm")
    d.text((aw * k - 30 * k, 84 * k), p["art_kicker"], font=font("almarai-xb", 24), fill=_rgb(C["gold"]), anchor="rm", **ar)
    d.text((aw * k - 30 * k, 170 * k), p["art_title"][0], font=font("kufi", 38, 900), fill=_rgb(C["plum"]), anchor="rm", **ar)
    d.text((aw * k - 30 * k, 226 * k), p["art_title"][1], font=font("kufi", 38, 900), fill=_rgb(C["plum"]), anchor="rm", **ar)
    d.text((aw * k - 30 * k, 290 * k), "Abstract", font=font("latin", 24), fill=_rgb(C["magenta"]), anchor="rm")
    for i in range(6):
        yy = (330 + i * 34) * k
        ww = (440 if i % 3 else 360) * k
        d.rounded_rectangle([aw * k - 30 * k - ww, yy, aw * k - 30 * k, yy + 12 * k], radius=6 * k, fill="#E4DCEA")
    # Q tabs on the article foot
    qs = ["Q1", "Q2", "Q3", "Q4"]
    tw = 104
    for i, q in enumerate(qs):
        x1 = aw - 30 - i * (tw + 12)
        col = RING[i]
        d.rounded_rectangle([(x1 - tw) * k, 560 * k, x1 * k, 612 * k], radius=26 * k, fill=_rgb(col))
        d.text(((x1 - tw / 2) * k, 587 * k), q, font=font("latin", 26), fill="#FFFFFF", anchor="mm")
    d.text((aw * k - 30 * k, 526 * k), "Scopus", font=font("latin", 24), fill=_rgb(C["muted"]), anchor="rm")
    rot = -7
    art = art.rotate(rot, resample=_I.BICUBIC, expand=True)
    sh = _I.new("RGBA", art.size, (0, 0, 0, 0))
    sh.putalpha(art.getchannel("A").point(lambda v: int(v * 0.35)))
    sh = _I.merge("RGBA", (*_I.new("RGB", art.size, (42, 15, 58)).split(), sh.getchannel("A"))).filter(_F.GaussianBlur(22 * k))
    ax, ay = 455, 375
    c.im.alpha_composite(sh, (ax * k + 10 * k, ay * k + 34 * k))
    c.im.alpha_composite(art, (ax * k, ay * k))
    # scissors on the cut line (two blades + two rings)
    sx, sy = 190, 760
    c.shape("ellipse", [sx - 4, sy - 66, sx + 44, sy - 18], outline=C["pink"], width=9)
    c.shape("ellipse", [sx + 18, sy - 40, sx + 66, sy + 8], outline=C["orange"], width=9)
    c.shape("poly", [(sx + 6, sy - 26), (sx - 70, sy + 40), (sx - 60, sy + 48), (sx + 18, sy - 14)], fill=C["ink"])
    c.shape("poly", [(sx + 22, sy - 20), (sx - 54, sy + 56), (sx - 44, sy + 62), (sx + 30, sy - 6)], fill="#4A4250")

    # curved arrow from the hole to the article
    c.line([(380, 820), (420, 880), (480, 900), (520, 890)], C["orange"], 6)
    c.shape("poly", [(520, 872), (548, 888), (522, 908)], fill=C["orange"])
    # tagline chips
    cf = font("almarai-xb", 27)
    y = 1140
    xr = W - 70
    for t in p["chips"]:
        wv, _ = measure(t, cf)
        c.shape("round", [xr - wv - 44, y - 30, xr, y + 30], fill="#FFFFFF", outline=C["purple"], width=2, radius=30)
        c.text((xr - 22, y), t, cf, fill=C["plum"], anchor="rm")
        xr -= wv + 60
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-07
def calendar_card(p):
    """Light: a ring-bound desk calendar of the thesis months — past days struck through, the
    supervisor's notes and the revision days marked as coloured tiles, and one day circled in
    the ring gradient as the defence, with a sticky note slapped on the corner
    (continuous follow-up and revisions until the defence)."""
    from kit import S as _S
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(860, 900, 400, C["pink"], 50)
    c.glow(200, 420, 330, C["purple"], 45)
    c.dots(70, 300, 4, 6, gap=22, color=C["purple"], alpha=90)
    c.plus(1010, 300, color=C["ink"])
    c.tri(60, 1120, 18, color=C["orange"], rot=20)

    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 78, 900), fill=C["plum"], anchor="ra")
    c.text((W - 66, 150), p["title2"], font("kufi", 78, 900), gradient=[C["orange"], C["pink"], C["magenta"]],
           angle=0, anchor="ra")

    # calendar body
    x0, y0, x1, y1 = 110, 330, 970, 1062
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=30,
            shadow=dict(offset=(0, 22), blur=34, alpha=70, color="#2A0F3A"))
    c.shape("round", [x0, y0, x1, y0 + 120], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0, radius=30)
    c.shape("rect", [x0, y0 + 80, x1, y0 + 120], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0)
    c.text((x1 - 40, y0 + 62), p["cal_head"], font("kufi", 38, 900), fill="#FFFFFF", anchor="rm")
    c.text((x0 + 40, y0 + 62), p["cal_sub"], font("almarai-xb", 26), fill=C["gold"], anchor="lm")
    # binder rings
    for i in range(8):
        rx = x0 + 80 + i * (x1 - x0 - 160) / 7
        c.shape("ellipse", [rx - 13, y0 - 6, rx + 13, y0 + 20], fill=C["night"])
        c.shape("round", [rx - 6, y0 - 34, rx + 6, y0 + 12], fill="#C9BFD2", radius=6)
    # weekday row (RTL: first day on the right)
    days = ["أحد", "إثنين", "ثلاثاء", "أربعاء", "خميس", "جمعة", "سبت"]
    gx0, gx1, gy0 = x0 + 26, x1 - 26, y0 + 140
    cw = (gx1 - gx0) / 7
    for i, d in enumerate(days):
        cx = gx1 - cw * (i + 0.5)
        c.text((cx, gy0 + 18), d, font("almarai-xb", 22), fill=C["muted"], anchor="mm")
    rows, ch = 5, 104
    top = gy0 + 48
    marks = {int(k): v for k, v in p["marks"].items()}
    target = int(p["target_day"])
    fday = font("latin", 30)
    for n in range(1, 36):
        i = (n - 1) % 7
        r = (n - 1) // 7
        cx = gx1 - cw * (i + 0.5)
        cy = top + ch * (r + 0.5)
        bx = [cx - cw / 2 + 6, cy - ch / 2 + 6, cx + cw / 2 - 6, cy + ch / 2 - 6]
        if n in marks:
            col = marks[n][1]
            c.shape("round", bx, fill=col, radius=16)
            c.text((bx[2] - 12, bx[1] + 24), str(n), font("latin", 24), fill="#FFFFFF", anchor="rm")
            c.text((cx, cy + 22), marks[n][0], font("almarai-xb", 21), fill="#FFFFFF", anchor="mm")
            continue
        if n == target:
            c.shape("ellipse", [cx - 62, cy - 62, cx + 62, cy + 62], fill="#FFFFFF")
            c.ring(cx, cy, 62, 9)
            c.text((cx, cy - 14), str(n), font("latin", 32), fill=C["plum"], anchor="mm")
            c.text((cx, cy + 20), p["target_label"], font("almarai-xb", 18), fill=C["magenta"], anchor="mm")
            continue
        c.shape("round", bx, fill="#F6F2F9", radius=16)
        c.text((cx, cy - 8), str(n), fday, fill=C["ink"] if n < target else "#B5AABE", anchor="mm")
        if n < p.get("struck_until", 0) and n not in marks:
            c.line([(bx[0] + 22, bx[3] - 22), (bx[2] - 22, bx[1] + 22)], C["purple"], 4)
    # sticky note over the bottom-left corner
    from templates import _note as _nt  # noqa
    note = _nt(330, 190, 6, C["gold"], p["note"], font("kufi", 30, 800), C["plum"])
    c.im.alpha_composite(note, (int(p.get("note_x", 20) * _S), int(p.get("note_y", 905) * _S)))
    # chips
    cf = font("almarai-xb", 26)
    xr, y = W - 70, 1128
    for t in p.get("chips", []):
        wv, _ = measure(t, cf)
        c.shape("round", [xr - wv - 44, y - 29, xr, y + 29], fill="#FFFFFF", outline=C["purple"], width=2, radius=29)
        c.text((xr - 22, y), t, cf, fill=C["plum"], anchor="rm")
        xr -= wv + 58
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


def quote_card(p):
    """Dark: the supervisor's comment as a bold quote card — a giant ring-gradient quotation
    mark, the comment in big type with a red-pen squiggle under the sore point, a dashed
    signature line, then a bright answer card with the hypotheses ticked H1-H3."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["plum"]], angle=115)
    c.glow(820, 300, 360, C["magenta"], 70)
    c.glow(220, 1000, 380, C["purple"], 80)
    c.dots(60, 1080, 5, 4, gap=22, alpha=110)
    c.plus(70, 120, color="#FFFFFF")
    c.tri(1010, 1150, 18, color=C["yellow"], rot=-10)
    c.logo(150, 112, 150)

    # giant quotation mark — the focal point
    c.text((1010, -70), "”", font("latin", 520), gradient=RING, angle=60, anchor="ra")
    c.text((W - 70, 280), p["kicker"], font("almarai-xb", 34), fill=C["gold"], anchor="ra")
    y = 345
    fq = font("kufi", 80, 900)
    for i, ln in enumerate(p["quote"]):
        c.text((W - 70, y), ln, fq, fill="#FFFFFF", anchor="ra")
        if i == p.get("underline", len(p["quote"]) - 1):
            wv, _ = measure(ln, fq)
            _squiggle(c, W - 70 - wv, W - 70, y + 132, "#FF5A6E", amp=7, step=16, width=7)
        y += 118
    c.line([(W - 70, y + 70), (W - 130, y + 70)], C["pink"], 4)
    c.text((W - 150, y + 70), p["sign"], font("almarai", 28), fill="#D9C8E4", anchor="rm")

    # answer card
    ax0, ay0, ax1, ay1 = 90, y + 150, 990, y + 520
    c.shape("round", [ax0, ay0, ax1, ay1], fill="#FFFFFF", radius=34,
            shadow=dict(offset=(0, 20), blur=30, alpha=90, color="#0E0414"))
    tf = font("kufi", 28, 900)
    tw, _ = measure(p["answer_tag"], tf)
    c.shape("round", [ax1 - 80 - tw, ay0 - 32, ax1 - 40, ay0 + 32], gradient=WARM[::-1], angle=0, radius=32)
    c.text((ax1 - 60 - tw / 2, ay0), p["answer_tag"], tf, fill="#FFFFFF", anchor="mm")
    by = ay0 + 92
    for b in p["bullets"]:
        check_bullet(c, ax1 - 40, by, b, font("almarai-xb", 32), C["ink"])
        by += 82
    # H1..H3 ticked tabs on the left of the card
    for i, h in enumerate(["H1", "H2", "H3"]):
        ty = ay0 + 80 + i * 92
        c.shape("round", [ax0 + 36, ty - 32, ax0 + 176, ty + 32], fill=C["paper"], outline=RING[i + 1], width=3, radius=32)
        c.text((ax0 + 80, ty + 1), h, font("latin", 28), fill=C["plum"], anchor="mm")
        c.shape("ellipse", [ax0 + 122, ty - 20, ax0 + 162, ty + 20], fill=C["green"])
        c.text((ax0 + 142, ty + 1), "✓", font("latin", 24), fill="#FFFFFF", anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def donut_infographic(p):
    """Vivid purple: one big ring-gradient donut split into the four stages of a graduation
    project, each segment numbered and joined by a leader line to its label, a mortarboard in
    the white centre (bachelor graduation projects, every major)."""
    from PIL import ImageDraw as _D, Image as _I
    import math as _m
    from kit import S as _S, rgb as _rgb
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], C["violet"], C["plum"]], angle=125)
    c.glow(540, 720, 430, C["pink"], 70)
    c.dots(60, 1100, 5, 4, gap=22, alpha=120)
    c.dots(940, 290, 5, 3, gap=22, alpha=120)
    c.plus(1010, 1120, color="#FFFFFF")
    c.tri(70, 330, 20, color=C["yellow"], rot=15)
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 80, 900), fill="#FFFFFF", anchor="ra")
    c.text((W - 66, 150), p["title2"], font("kufi", 62, 900), gradient=WARM, angle=0, anchor="ra")

    cx, cy, R, th = 540, 735, 255, 92
    k = _S
    # shadow
    c.shape("ellipse", [cx - R, cy - R + 26, cx + R, cy + R + 26], fill="#1A0624", opacity=90)
    lay = _I.new("RGBA", c.im.size, (0, 0, 0, 0))
    d = _D.Draw(lay)
    cols = [C["yellow"], C["orange"], C["pink"], C["magenta"]]
    gap = 5
    for i in range(4):
        a0 = -90 + i * 90 + gap / 2
        a1 = a0 + 90 - gap
        d.pieslice([(cx - R) * k, (cy - R) * k, (cx + R) * k, (cy + R) * k], a0, a1, fill=_rgb(cols[i]))
    d.ellipse([(cx - R + th) * k, (cy - R + th) * k, (cx + R - th) * k, (cy + R - th) * k], fill=(0, 0, 0, 0))
    c.im.alpha_composite(lay)
    c.shape("ellipse", [cx - R + th, cy - R + th, cx + R - th, cy + R - th], fill="#FFFFFF")
    # numbers on the segments
    for i in range(4):
        a = _m.radians(-45 + i * 90)
        nx, ny = cx + (R - th / 2) * _m.cos(a), cy + (R - th / 2) * _m.sin(a)
        c.text((nx, ny + 2), f"0{i + 1}", font("latin", 36), fill=C["plum"] if i < 2 else "#FFFFFF", anchor="mm")
    # mortarboard in the centre
    c.shape("poly", [(cx, cy - 92), (cx + 92, cy - 56), (cx, cy - 20), (cx - 92, cy - 56)], fill=C["plum"])
    c.shape("round", [cx - 50, cy - 46, cx + 50, cy + 4], fill=C["plum"], radius=12)
    c.line([(cx + 70, cy - 52), (cx + 74, cy - 2)], C["yellow"], 5)
    c.shape("ellipse", [cx + 64, cy - 8, cx + 84, cy + 12], fill=C["yellow"])
    c.text((cx, cy + 48), p["centre"][0], font("kufi", 34, 900), fill=C["plum"], anchor="mm")
    c.text((cx, cy + 92), p["centre"][1], font("almarai-xb", 22), fill=C["magenta"], anchor="mm")
    # labels with leader lines (segment 1 top-right, clockwise)
    spots = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    fl = font("kufi", 34, 900)
    fs = font("almarai", 24)
    for i, ((sx, sy), (t1, t2)) in enumerate(zip(spots, p["stages"])):
        a = _m.radians(-45 + i * 90)
        ex, ey = cx + (R + 8) * _m.cos(a), cy + (R + 8) * _m.sin(a)
        lx, ly = cx + sx * 275, cy + (300 if sy > 0 else -300)
        c.line([(ex, ey), (lx, ly)], "#FFFFFF", 3)
        c.shape("ellipse", [ex - 8, ey - 8, ex + 8, ey + 8], fill="#FFFFFF")
        if sx > 0:
            hx = W - 60
            c.line([(lx, ly), (hx, ly)], "#FFFFFF", 3)
            c.text((hx, ly - 14), t1, fl, fill="#FFFFFF", anchor="rb")
            c.text((hx, ly + 12), t2, fs, fill="#F1E4F8", anchor="ra")
        else:
            hx = 60
            c.line([(lx, ly), (hx, ly)], "#FFFFFF", 3)
            c.text((hx, ly - 14), t1, fl, fill="#FFFFFF", anchor="lb")
            c.text((hx, ly + 12), t2, fs, fill="#F1E4F8", anchor="la")
    c.shape("round", [190, 1100, 890, 1162], fill="#FFFFFF", radius=31,
            shadow=dict(offset=(0, 10), blur=18, alpha=70, color="#1A0624"))
    c.text((540, 1131), p["band"], font("almarai-xb", 30), fill=C["plum"], anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-08
def _chips_row(c, chips, y, f, fill, ink, outline=None, x_right=None):
    xr = x_right or W - 70
    for t in chips:
        wv, _ = measure(t, f)
        c.shape("round", [xr - wv - 44, y - 30, xr, y + 30], fill=fill, outline=outline, width=2 if outline else 0, radius=30)
        c.text((xr - 22, y), t, f, fill=ink, anchor="rm")
        xr -= wv + 60


def search_results(p):
    """Light: a giant search bar is the focal point — the researcher's query typed in with a
    caret, a ring-gradient magnifier button bursting out of its left end, filter tabs under it
    and a stack of three result cards (Arabic / English / recent study) fanning down the post
    (references and previous studies)."""
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(220, 620, 380, C["purple"], 45)
    c.glow(900, 1060, 360, C["orange"], 40)
    c.dots(60, 1040, 6, 4, gap=22, color=C["purple"], alpha=90)
    c.plus(1015, 560, color=C["ink"])
    c.tri(70, 470, 16, color=C["pink"], rot=10)
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 76, 900), fill=C["plum"], anchor="ra")
    c.text((W - 66, 146), p["title2"], font("kufi", 76, 900), gradient=[C["orange"], C["pink"], C["magenta"]], angle=0, anchor="ra")
    # the search bar
    bx0, by0, bx1, by1 = 70, 320, 1010, 450
    c.shape("round", [bx0, by0, bx1, by1], fill="#FFFFFF", radius=65, outline=list(RING), width=5, angle=0,
            shadow=dict(offset=(0, 18), blur=30, alpha=75, color="#2A0F3A"))
    c.text((bx1 - 50, (by0 + by1) / 2), p["query"], font("almarai-xb", 40), fill=C["ink"], anchor="rm")
    qw, _ = measure(p["query"], font("almarai-xb", 40))
    cx_ = bx1 - 50 - qw - 16
    c.shape("rect", [cx_ - 3, by0 + 38, cx_ + 3, by1 - 38], fill=C["purple"])
    # magnifier button bursting out on the left
    mx, my, mr = 150, 385, 96
    c.shape("ellipse", [mx - mr, my - mr, mx + mr, my + mr], gradient=RING, angle=45,
            shadow=dict(offset=(0, 16), blur=24, alpha=90, color="#2A0F3A"))
    c.shape("ellipse", [mx - 40, my - 46, mx + 28, my + 22], outline="#FFFFFF", width=12)
    c.line([(mx + 18, my + 14), (mx + 52, my + 50)], "#FFFFFF", 16)
    # filter tabs
    tf = font("almarai-xb", 26)
    xr = bx1 - 30
    for i, t in enumerate(p["tabs"]):
        wv, _ = measure(t, tf)
        if i == 0:
            c.shape("round", [xr - wv - 44, 480, xr, 532], fill=C["plum"], radius=26)
            c.text((xr - 22, 506), t, tf, fill="#FFFFFF", anchor="rm")
        else:
            c.shape("round", [xr - wv - 44, 480, xr, 532], fill="#FFFFFF", outline=C["purple"], width=2, radius=26)
            c.text((xr - 22, 506), t, tf, fill=C["plum"], anchor="rm")
        xr -= wv + 60
    # result cards, fanned
    y = 570
    for i, r in enumerate(p["results"]):
        off = i * 34
        x0, x1 = 110 + off, 990 - (2 - i) * 0
        x0 = 90 + i * 40
        x1 = 990 - i * 10
        h = 150
        c.shape("round", [x0, y, x1, y + h], fill="#FFFFFF", radius=26,
                shadow=dict(offset=(0, 12), blur=22, alpha=55, color="#2A0F3A"))
        c.shape("round", [x1 - 14, y + 24, x1 - 4, y + h - 24], fill=RING[i * 2], radius=5)
        c.text((x1 - 40, y + 44), r[0], font("kufi", 32, 800), fill=C["plum"], anchor="rm")
        c.text((x1 - 40, y + 86), r[1], font("almarai-xb", 24), fill=C["muted"], anchor="rm")
        for j in range(2):
            ww = 520 - j * 140 - i * 30
            c.shape("round", [x1 - 40 - ww, y + 112 + j * 20, x1 - 40, y + 123 + j * 20], fill="#E9E1EF", radius=6)
        # tag
        tg = font("latin" if r[2].isascii() else "almarai-xb", 24)
        tw, _ = measure(r[2], tg)
        c.shape("round", [x0 + 28, y + 26, x0 + 28 + tw + 40, y + 72], fill=C["mist"], radius=23)
        c.text((x0 + 48 + tw / 2, y + 49), r[2], tg, fill=C["violet"], anchor="mm")
        # save ribbon icon
        c.shape("poly", [(x0 + 40, y + 88), (x0 + 74, y + 88), (x0 + 74, y + 132), (x0 + 57, y + 119), (x0 + 40, y + 132)],
                fill=C["orange"] if i == 0 else "#D9CFE0")
        y += h + 18
    _chips_row(c, p["chips"], 1120, font("almarai-xb", 26), "#FFFFFF", C["plum"], outline=C["purple"])
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


def _sticky(w, h, rot, color, wrong, right, f_big, f_small):
    """A sticky note carrying a struck-out wrong spelling and the correct one in green."""
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    from kit import S as _S, rgb as _rgb
    W2, H2, pad = int(w * _S), int(h * _S), 60 * _S
    img = _I.new("RGBA", (W2 + 2 * pad, H2 + 2 * pad), (0, 0, 0, 0))
    sh = _I.new("L", img.size, 0)
    _D.Draw(sh).polygon([(pad + 10 * _S, pad + 22 * _S), (pad + W2, pad + 28 * _S),
                         (pad + W2 - 6 * _S, pad + H2 + 24 * _S), (pad + 16 * _S, pad + H2 + 14 * _S)], fill=120)
    img.paste((20, 6, 28, 255), (0, 0), sh.filter(_F.GaussianBlur(16 * _S)))
    d = _D.Draw(img)
    d.rectangle([pad, pad, pad + W2, pad + H2], fill=_rgb(color))
    d.polygon([(pad + W2 - 60 * _S, pad + H2), (pad + W2, pad + H2 - 60 * _S), (pad + W2, pad + H2)], fill=(0, 0, 0, 40))
    d.rectangle([pad + W2 * 0.32, pad - 14 * _S, pad + W2 * 0.68, pad + 22 * _S], fill=(255, 255, 255, 150))
    ar = dict(direction="rtl", language="ar")
    cx = pad + W2 / 2
    y1 = pad + H2 * 0.36
    d.text((cx, y1), wrong, font=f_small, fill=(120, 40, 60, 255), anchor="mm", **ar)
    l, t, r, b = d.textbbox((cx, y1), wrong, font=f_small, anchor="mm", **ar)
    d.line([(l - 8 * _S, y1 + 4 * _S), (r + 8 * _S, y1 - 6 * _S)], fill=(214, 38, 70, 255), width=7 * _S)
    y2 = pad + H2 * 0.72
    d.text((cx, y2), right, font=f_big, fill=(18, 120, 64, 255), anchor="mm", **ar)
    l, t, r, b = d.textbbox((cx, y2), right, font=f_big, anchor="mm", **ar)
    d.ellipse([r + 8 * _S, y2 - 24 * _S, r + 56 * _S, y2 + 24 * _S], fill=_rgb(C["green"]))
    d.line([(r + 20 * _S, y2), (r + 30 * _S, y2 + 10 * _S), (r + 46 * _S, y2 - 10 * _S)], fill="#FFFFFF", width=6 * _S)
    return img.rotate(rot, resample=_I.BICUBIC, expand=True)


def sticky_wall(p):
    """Vivid purple: a wall of four sticky notes is the focal point — each one a common
    spelling slip struck out in red with the correct form under it in green — pinned around a
    big ring-gradient red-pen disc (proofreading and language editing)."""
    from kit import S as _S
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], C["violet"], C["plum"]], angle=125)
    c.glow(540, 705, 430, C["pink"], 90)
    c.dots(60, 300, 6, 5, gap=24, color="#FFFFFF", alpha=80)
    c.plus(1010, 330, color="#FFFFFF")
    c.plus(80, 1130, size=18, thick=6, color=C["gold"])
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 78, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=80, color="#000000"))
    c.text((W - 66, 148), p["title2"], font("kufi", 78, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")
    fb, fs = font("kufi", 52, 900), font("almarai-xb", 40)
    cols = [C["gold"], "#FFFFFF", "#FFB8D0", "#FFE7A8"]
    spots = [(560, 250, -5), (90, 262, 6), (575, 640, 4), (80, 652, -6)]
    for (x, y, rot), (wr, rt), col in zip(spots, p["slips"], cols):
        note = _sticky(410, 300, rot, col, wr, rt, fb, fs)
        c.im.alpha_composite(note, (int(x * _S), int(y * _S)))
    # red-pen disc in the middle
    cx, cy, r = 540, 705, 104
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=RING, angle=45,
            shadow=dict(offset=(0, 18), blur=26, alpha=110, color="#1A0623"))
    c.shape("ellipse", [cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], fill=C["night"])
    c.text((cx, cy - 18), p["disc"][0], font("kufi", 44, 900), fill="#FFFFFF", anchor="mm")
    c.text((cx, cy + 36), p["disc"][1], font("almarai-xb", 24), fill=C["gold"], anchor="mm")
    _chips_row(c, p["chips"], 1120, font("almarai-xb", 26), (255, 255, 255, 255), C["plum"])
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def judges_panel(p):
    """Dark: the study tool on trial — a questionnaire card in the middle with each item
    marked (kept / reword / drop), and an arc of five reviewer badges above it, each
    connected to the card by a thin line and carrying its own verdict dot (validation of
    study instruments by a panel of university faculty)."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["plum"]], angle=115)
    c.glow(540, 520, 420, C["purple"], 140)
    c.glow(150, 1120, 300, C["pink"], 70)
    c.dots(870, 1050, 6, 4, gap=24, color="#FFFFFF", alpha=70)
    c.plus(70, 520, color="#FFFFFF")
    c.tri(1010, 640, 18, color=C["gold"], rot=30)
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 76, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 66, 146), p["title2"], font("kufi", 76, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")
    # card
    x0, y0, x1, y1 = 150, 640, 930, 1062
    # reviewers on an arc above the card
    n = len(p["judges"])
    acx, acy, ar_ = 540, 700, 400
    for i, j in enumerate(p["judges"]):
        a = math.radians(205 + i * 130 / (n - 1))
        jx, jy = acx + ar_ * math.cos(a), acy + ar_ * math.sin(a) * 0.95
        c.line([(jx, jy + 50), (540 + (jx - 540) * 0.35, y0)], "#7A4A92", 3)
    for i, j in enumerate(p["judges"]):
        a = math.radians(205 + i * 130 / (n - 1))
        jx, jy = acx + ar_ * math.cos(a), acy + ar_ * math.sin(a) * 0.95
        r = 52
        c.shape("ellipse", [jx - r, jy - r, jx + r, jy + r], fill="#FFFFFF",
                shadow=dict(offset=(0, 10), blur=18, alpha=110, color="#000000"))
        c.ring(jx, jy, r, 6)
        # graphic reviewer icon: head + shoulders + mortarboard
        c.shape("ellipse", [jx - 15, jy - 22, jx + 15, jy + 8], fill=C["plum"])
        c.shape("round", [jx - 28, jy + 10, jx + 28, jy + 36], fill=C["plum"], radius=14)
        c.shape("poly", [(jx - 26, jy - 26), (jx, jy - 38), (jx + 26, jy - 26), (jx, jy - 16)], fill=C["ink"])
        col = {"ok": C["green"], "edit": C["orange"], "drop": C["pink"]}[j]
        c.shape("ellipse", [jx + 24, jy - 52, jx + 56, jy - 20], fill=col)
        c.text((jx, jy + r + 26), p["judge_label"] + " " + str(i + 1), font("almarai-xb", 22), fill="#D9C6E6", anchor="mm")
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=30,
            shadow=dict(offset=(0, 20), blur=34, alpha=120, color="#000000"))
    c.shape("round", [x0, y0, x1, y0 + 96], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0, radius=30)
    c.shape("rect", [x0, y0 + 60, x1, y0 + 96], gradient=[C["violet"], C["purple"], C["magenta"]], angle=0)
    c.text((x1 - 36, y0 + 48), p["card_head"], font("kufi", 34, 900), fill="#FFFFFF", anchor="rm")
    c.text((x0 + 36, y0 + 48), p["card_sub"], font("almarai-xb", 24), fill=C["gold"], anchor="lm")
    y = y0 + 150
    tagf = font("almarai-xb", 22)
    for item, verdict in p["items"]:
        col, lab = {"ok": (C["green"], p["verdicts"][0]), "edit": (C["orange"], p["verdicts"][1]),
                    "drop": (C["pink"], p["verdicts"][2])}[verdict]
        c.text((x1 - 40, y), item, font("almarai-xb", 29), fill=C["ink"] if verdict != "drop" else "#A99BB3", anchor="rm")
        iw, _ = measure(item, font("almarai-xb", 29))
        if verdict == "drop":
            c.line([(x1 - 40 - iw - 6, y + 2), (x1 - 34, y - 2)], C["pink"], 4)
        if verdict == "edit":
            _squiggle(c, x1 - 40 - iw, x1 - 40, y + 26, C["orange"], amp=4, step=12, width=3)
        tw, _ = measure(lab, tagf)
        c.shape("round", [x0 + 30, y - 24, x0 + 30 + tw + 40, y + 24], fill=col, radius=24)
        c.text((x0 + 50 + tw / 2, y), lab, tagf, fill="#FFFFFF", anchor="mm")
        y += 80
    _chips_row(c, p["chips"], 1120, font("almarai-xb", 26), (255, 255, 255, 30), "#FFFFFF", outline=C["gold"])
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


# ------------------------------------------------------------------ batch-09
def boarding_pass(p):
    """Vivid purple: a giant boarding pass to the defence day is the focal point — a white
    ticket tilted across the post with a perforated tear-off stub, a big route line
    (من: الرسالة → إلى: المناقشة) with a plane-dot, three ticket fields that each carry a
    preparation tip, and a barcode on the stub (presentations and rehearsal for the defence)."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], C["violet"], C["plum"]], angle=125)
    c.glow(540, 760, 460, C["pink"], 80)
    c.glow(160, 300, 260, C["orange"], 60)
    c.dots(60, 1060, 6, 4, gap=24, color="#FFFFFF", alpha=80)
    c.plus(1010, 360, color="#FFFFFF")
    c.tri(80, 420, 18, color=C["gold"], rot=20)
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 78, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=80, color="#000000"))
    c.text((W - 66, 148), p["title2"], font("kufi", 78, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")
    # the ticket, drawn flat on its own layer and then tilted
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    from kit import S as _S, rgb as _rgb
    tw, th, stub = 940, 560, 250
    k = _S
    pad = 70 * k
    lay = _I.new("RGBA", (tw * k + 2 * pad, th * k + 2 * pad), (0, 0, 0, 0))
    sh = _I.new("L", lay.size, 0)
    _D.Draw(sh).rounded_rectangle([pad + 10 * k, pad + 26 * k, pad + tw * k, pad + th * k + 20 * k], 40 * k, fill=150)
    lay.paste((26, 4, 36, 255), (0, 0), sh.filter(_F.GaussianBlur(22 * k)))
    d = _D.Draw(lay)
    X0, Y0, X1, Y1 = pad, pad, pad + tw * k, pad + th * k
    d.rounded_rectangle([X0, Y0, X1, Y1], 36 * k, fill=(255, 255, 255, 255))
    # perforation between body and stub (stub on the left in RTL reading)
    px = X0 + stub * k
    for cy_ in (Y0, Y1):
        d.ellipse([px - 26 * k, cy_ - 26 * k, px + 26 * k, cy_ + 26 * k], fill=(0, 0, 0, 0))
    for yy in range(int(Y0 + 40 * k), int(Y1 - 40 * k), int(26 * k)):
        d.ellipse([px - 5 * k, yy, px + 5 * k, yy + 10 * k], fill=_rgb("#D8CCE2"))
    # header band on the body
    band = _I.new("RGBA", (int(X1 - px - 2 * k), int(110 * k)), (0, 0, 0, 0))
    from kit import linear_gradient as _lg
    g = _lg(band.size, [C["violet"], C["purple"], C["magenta"]], 0)
    m = _I.new("L", band.size, 0)
    _D.Draw(m).rounded_rectangle([0, 0, band.size[0] + 60 * k, band.size[1] + 60 * k], 36 * k, fill=255)
    lay.paste(g, (int(px + 2 * k), int(Y0)), m)
    ar = dict(direction="rtl", language="ar")
    fh = font("kufi", 36, 900)
    d.text((X1 - 40 * k, Y0 + 55 * k), p["pass_title"], font=fh, fill="#FFFFFF", anchor="rm", **ar)
    d.text((px + 40 * k, Y0 + 55 * k), p["pass_sub"], font=font("almarai-xb", 26), fill=_rgb(C["gold"]), anchor="lm", **ar)
    # route
    ry = Y0 + 215 * k
    fr = font("kufi", 50, 900)
    fl = font("almarai-xb", 24)
    rx1, rx0 = X1 - 60 * k, px + 60 * k
    d.text((rx1, ry - 50 * k), p["from_label"], font=fl, fill=_rgb(C["muted"]), anchor="rm", **ar)
    d.text((rx1, ry + 6 * k), p["from"], font=fr, fill=_rgb(C["plum"]), anchor="rm", **ar)
    d.text((rx0, ry - 50 * k), p["to_label"], font=fl, fill=_rgb(C["muted"]), anchor="lm", **ar)
    d.text((rx0, ry + 6 * k), p["to"], font=fr, fill=_rgb(C["magenta"]), anchor="lm", **ar)
    lx1 = rx1 - d.textlength(p["from"], font=fr, **ar) - 30 * k
    lx0 = rx0 + d.textlength(p["to"], font=fr, **ar) + 30 * k
    for xx in range(int(lx0), int(lx1), int(22 * k)):
        d.line([(xx, ry + 10 * k), (xx + 12 * k, ry + 10 * k)], fill=_rgb("#C9B6D8"), width=int(5 * k))
    mx = (lx0 + lx1) / 2
    d.ellipse([mx - 30 * k, ry - 20 * k, mx + 30 * k, ry + 40 * k], fill=_rgb(C["orange"]))
    d.polygon([(mx - 18 * k, ry + 10 * k), (mx + 16 * k, ry - 4 * k), (mx + 16 * k, ry + 24 * k)], fill="#FFFFFF")
    # three fields
    ff_l, ff_v = font("almarai-xb", 23), font("kufi", 29, 800)
    fw = (X1 - px - 80 * k) / 3
    for i, (lab, val) in enumerate(p["fields"]):
        xr = X1 - 40 * k - i * fw
        d.rounded_rectangle([xr - fw + 14 * k, ry + 90 * k, xr, ry + 270 * k], 18 * k, fill=_rgb("#F4EEF8"))
        d.text((xr - 20 * k, ry + 125 * k), lab, font=ff_l, fill=_rgb(C["purple"]), anchor="rm", **ar)
        for j, ln in enumerate(val.split("\n")):
            d.text((xr - 20 * k, ry + 175 * k + j * 44 * k), ln, font=ff_v, fill=_rgb(C["ink"]), anchor="rm", **ar)
    # stub: big seat-like word + barcode
    scx = X0 + stub * k / 2
    d.text((scx, Y0 + 70 * k), p["stub_label"], font=font("almarai-xb", 24), fill=_rgb(C["muted"]), anchor="mm", **ar)
    d.text((scx, Y0 + 140 * k), p["stub_big"], font=font("kufi", 56, 900), fill=_rgb(C["plum"]), anchor="mm", **ar)
    bx0, bx1 = X0 + 40 * k, X0 + (stub - 40) * k
    rnd = __import__("random").Random(9)
    xx = bx0
    while xx < bx1:
        wv = rnd.choice([3, 3, 5, 7]) * k
        d.rectangle([xx, Y1 - 210 * k, xx + wv, Y1 - 60 * k], fill=_rgb(C["ink"]))
        xx += wv + rnd.choice([3, 4, 6]) * k
    lay = lay.rotate(p.get("tilt", 4), resample=_I.BICUBIC, expand=True)
    c.im.alpha_composite(lay, (int((W * k - lay.width) / 2), int(620 * k - lay.height / 2)))
    # stamp-like sticker
    cx, cy, r = 905, 935, 92
    c.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], gradient=RING, angle=45,
            shadow=dict(offset=(0, 14), blur=22, alpha=110, color="#1A0623"))
    c.text((cx, cy - 22), p["sticker"][0], font("kufi", 32, 900), fill="#FFFFFF", anchor="mm")
    c.text((cx, cy + 26), p["sticker"][1], font("almarai-xb", 24), fill="#FFFFFF", anchor="mm")
    _chips_row(c, p["chips"], 1120, font("almarai-xb", 26), (255, 255, 255, 255), C["plum"])
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def anatomy_sentence(p):
    """Dark: one sentence dissected. A problem statement is set huge on a white slab in three
    coloured segments; each segment is bracketed underneath and a leader line drops to a
    numbered label card that names its job (the reality / the gap / the question). Above it,
    a ring-gradient scalpel-like rule slices the slab (the anatomy of a research problem)."""
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#3A1250", C["plum"]], angle=115)
    c.glow(540, 640, 460, C["purple"], 140)
    c.glow(900, 1120, 300, C["orange"], 60)
    c.dots(300, 240, 6, 3, gap=24, color="#FFFFFF", alpha=70)
    c.plus(40, 300, color="#FFFFFF")
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 76, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 66, 146), p["title2"], font("kufi", 76, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")
    cols = [C["purple"], C["pink"], C["orange"]]
    x0, x1, y0 = 70, 1010, 330
    lines_y = []
    sf = font("kufi", 46, 900)
    # slab
    n = sum(len(seg[0].split("\n")) for seg in p["segments"])
    y1 = y0 + 70 + n * 86
    c.shape("round", [x0, y0, x1, y1], fill="#FFFFFF", radius=30,
            shadow=dict(offset=(0, 22), blur=34, alpha=130, color="#000000"))
    c.shape("round", [x0 - 6, y0 - 22, x0 + 330, y0 + 22], gradient=RING, angle=0, radius=22)
    c.text((x0 + 162, y0 + 1), p["slab_tag"], font("almarai-xb", 24), fill="#FFFFFF", anchor="mm")
    y = y0 + 70
    marks = []
    for i, (seg, lab) in enumerate(p["segments"]):
        top = y
        for ln in seg.split("\n"):
            wv, _ = measure(ln, sf)
            c.shape("round", [x1 - 46 - wv - 14, y + 4, x1 - 32, y + 70], fill=["#EFE1F7", "#FCE3EC", "#FDEBD9"][i], radius=14)
            c.text((x1 - 46, y + 8), ln, sf, fill=C["ink"], anchor="ra")
            y += 86
        # side bracket on the left of the slab for this segment
        bx = x0 + 34
        c.shape("round", [bx, top + 8, bx + 10, y - 14], fill=cols[i], radius=5)
        marks.append((bx, (top + y - 6) / 2, lab, cols[i]))
    # label cards under the slab, connected by leader lines from the brackets
    ly = y1 + 120
    lw = 286
    lf = font("kufi", 34, 900)
    df = font("almarai-xb", 24)
    for i, (bx, my, (lab, desc), col) in enumerate(marks):
        cx = x1 - lw / 2 - i * (lw + 41)
        c.line([(bx + 5, my), (bx - 22, my), (bx - 22, y1 + 40), (cx, y1 + 40), (cx, ly - 40)], col, 4)
        c.shape("round", [cx - lw / 2, ly - 40, cx + lw / 2, ly + 130], fill=(255, 255, 255, 18),
                outline=col, width=3, radius=24)
        c.shape("ellipse", [cx - 26, ly - 66, cx + 26, ly - 14], fill=col)
        c.text((cx, ly - 40), str(i + 1), font("latin", 26), fill="#FFFFFF", anchor="mm")
        c.text((cx, ly + 22), lab, lf, fill="#FFFFFF", anchor="mm")
        c.text((cx, ly + 82), desc, df, fill="#E3D2EE", anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def dictionary_entry(p):
    """Light: a dictionary page is the focal point — one huge headword (Latin + Arabic) with
    its pronunciation, part-of-speech tag and numbered 'senses', each sense a practical rule;
    a thumb-index tab on the page edge and a ribbon bookmark (writing the abstract)."""
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(840, 520, 380, C["purple"], 45)
    c.glow(160, 1100, 320, C["orange"], 40)
    c.dots(60, 1030, 6, 4, gap=22, color=C["purple"], alpha=90)
    c.plus(70, 470, color=C["ink"])
    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 76, 900), fill=C["plum"], anchor="ra")
    c.text((W - 66, 150), p["title2"], font("kufi", 76, 900), gradient=[C["orange"], C["pink"], C["magenta"]],
           angle=0, anchor="ra")
    # page
    x0, y0, x1, y1 = 120, 320, 990, 1110
    c.shape("poly", [(x0 + 14, y0 + 18), (x1 + 14, y0 + 10), (x1 + 20, y1 + 16), (x0 + 20, y1 + 22)], fill="#E2D7EA")
    c.shape("rect", [x0, y0, x1, y1], fill="#FFFDF8", shadow=dict(offset=(0, 18), blur=30, alpha=60, color="#2A0F3A"))
    # thumb index tab and ribbon
    c.shape("round", [x1 - 6, y0 + 80, x1 + 60, y0 + 200], gradient=RING, angle=90, radius=16)
    c.text((x1 + 27, y0 + 140), p["tab"], font("latin", 40), fill="#FFFFFF", anchor="mm")
    c.shape("poly", [(x0 + 60, y0 - 30), (x0 + 110, y0 - 30), (x0 + 110, y0 + 150), (x0 + 85, y0 + 128), (x0 + 60, y0 + 150)],
            fill=C["pink"])
    # running head + rule
    c.text((x1 - 50, y0 + 34), p["running"], font("almarai-xb", 22), fill=C["muted"], anchor="ra")
    c.text((x0 + 140, y0 + 34), p["running_en"], font("latin", 20), fill=C["muted"], anchor="la")
    c.shape("rect", [x0 + 40, y0 + 78, x1 - 40, y0 + 81], fill="#D9CCE3")
    # headword
    hw = font("latin", 70)
    c.text((x0 + 130, y0 + 118), p["head_en"], hw, fill=C["plum"], anchor="la")
    c.text((x1 - 50, y0 + 128), p["head_ar"], font("kufi", 50, 900), gradient=[C["violet"], C["purple"], C["magenta"]],
           angle=0, anchor="ra")
    c.text((x0 + 132, y0 + 238), p["phon"], font("latin", 30), fill=C["muted"], anchor="la")
    tf = font("almarai-xb", 24)
    tw_, _ = measure(p["pos"], tf)
    c.shape("round", [x1 - 50 - tw_ - 40, y0 + 232, x1 - 50, y0 + 282], fill=C["mist"], radius=25)
    c.text((x1 - 70, y0 + 257), p["pos"], tf, fill=C["violet"], anchor="rm")
    c.shape("rect", [x0 + 40, y0 + 310, x1 - 40, y0 + 313], fill="#E8DFEE")
    # senses
    yy = y0 + 350
    nf, sf, ef = font("latin", 30), font("kufi", 33, 800), font("almarai-bold", 25)
    for i, (sense, ex) in enumerate(p["senses"]):
        cx = x1 - 72
        c.shape("ellipse", [cx - 24, yy - 2, cx + 24, yy + 46], gradient=RING, angle=45 + i * 25)
        c.text((cx, yy + 22), str(i + 1), nf, fill="#FFFFFF", anchor="mm")
        c.text((cx - 44, yy), sense, sf, fill=C["ink"], anchor="ra")
        c.text((cx - 44, yy + 56), ex, ef, fill=C["muted"], anchor="ra")
        yy += 112
    c.highlight((W / 2, 1140), p["line"], font("almarai-xb", 32), color="#FFE08A", anchor="ma")
    c.text((W / 2, 1140), p["line"], font("almarai-xb", 32), fill=C["ink"], anchor="ma")
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES = {
    "boarding_pass": boarding_pass,
    "anatomy_sentence": anatomy_sentence,
    "dictionary_entry": dictionary_entry,
    "search_results": search_results,
    "sticky_wall": sticky_wall,
    "judges_panel": judges_panel,
    "calendar_card": calendar_card,
    "quote_card": quote_card,
    "donut_infographic": donut_infographic,
    "funnel_filter": funnel_filter,
    "cutout_paper": cutout_paper,
    "spotlight_dark": spotlight_dark,
    "steps_light": steps_light,
    "chart_gradient": chart_gradient,
    "question_type": question_type,
    "grid_cards": grid_cards,
    "myth_fact": myth_fact,
    "chat_phone": chat_phone,
    "before_after": before_after,
    "ticker_board": ticker_board,
    "clipboard_check": clipboard_check,
    "diagonal_split": diagonal_split,
    "big_number": big_number,
    "layered_papers": layered_papers,
    "quartile_stairs": quartile_stairs,
    "thesis_cover": thesis_cover,
    "route_timeline": route_timeline,
    "laptop_class": laptop_class,
}


# ------------------------------------------------------------------ batch-10
def venn_methods(p):
    """Dark: one giant two-circle Venn is the focal point — the right circle in the ring
    gradient (quantitative), the left in warm orange (qualitative), and the lens where they
    overlap glows magenta (mixed); each circle names its tools in short lines, a highlighter
    rule under it says what decides (choosing the research method)."""
    from PIL import Image, ImageDraw, ImageFilter
    from kit import s as sc, rgb, linear_gradient
    c = Canvas(C["night"])
    c.gradient_bg([C["night"], "#2E0D3D", C["plum"]], angle=100)
    c.glow(700, 700, 420, C["purple"], 120)
    c.glow(330, 760, 360, C["orange"], 70)
    c.dots(70, 300, 6, 3, gap=24, color="#FFFFFF", alpha=70)
    c.plus(1030, 1080, color="#FFFFFF")
    c.plus(46, 1110, color="#FFFFFF")
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 76, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#000000"))
    c.text((W - 66, 146), p["title2"], font("kufi", 76, 900), gradient=list(reversed(WARM)), angle=0, anchor="ra")
    cy, r = 690, 312
    cxr, cxl = 712, 368
    # translucent discs
    for cx, col, a in ((cxl, C["orange"], 60), (cxr, C["purple"], 80)):
        lay = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)], fill=rgb(col)[:3] + (a,))
        c.im = Image.alpha_composite(c.im, lay)
    # the overlap lens, glowing magenta
    m1 = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(m1).ellipse([sc(cxl - r), sc(cy - r), sc(cxl + r), sc(cy + r)], fill=255)
    m2 = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(m2).ellipse([sc(cxr - r), sc(cy - r), sc(cxr + r), sc(cy + r)], fill=255)
    from PIL import ImageChops
    lens = ImageChops.multiply(m1, m2)
    c.paste_masked(c.grad_for(lens, [C["magenta"], C["pink"]], 90), lens.point(lambda v: int(v * 0.85)))
    c.ring(cxr, cy, r, 12, stops=RING, angle=60)
    c.ring(cxl, cy, r, 12, stops=[C["yellow"], C["orange"], C["pink"]], angle=120)
    # labels
    tf, itf, smf = font("kufi", 46, 900), font("almarai-xb", 27), font("almarai-bold", 24)
    for cx, (lab, sub, items) in ((cxr + 120, p["right"]), (cxl - 120, p["left"])):
        c.text((cx, cy - 190), lab, tf, fill="#FFFFFF", anchor="mm")
        c.text((cx, cy - 132), sub, smf, fill="#F1E3F7", anchor="mm")
        for k, it in enumerate(items):
            yy = cy - 50 + k * 76
            w_, _ = measure(it, itf)
            c.shape("round", [cx - w_ / 2 - 18, yy - 26, cx + w_ / 2 + 18, yy + 26], fill=(255, 255, 255, 34), radius=26)
            c.text((cx, yy), it, itf, fill="#FFFFFF", anchor="mm")
    mid = (cxl + cxr) / 2
    lab, sub = p["mid"]
    c.text((mid, cy - 18), lab, font("kufi", 36, 900), fill="#FFFFFF", anchor="mm",
           shadow=dict(offset=(0, 4), blur=8, alpha=90, color="#3A0030"))
    for k, ln in enumerate(sub.split("\n")):
        c.text((mid, cy + 40 + k * 36), ln, font("almarai-xb", 25), fill="#FFF3F8", anchor="mm")
    # the deciding rule
    lf = font("kufi", 36, 900)
    lw_, _ = measure(p["line"], lf)
    c.shape("round", [W / 2 - lw_ / 2 - 40, 1060, W / 2 + lw_ / 2 + 40, 1136], gradient=[C["orange"], C["pink"], C["magenta"]],
            angle=0, radius=38, shadow=dict(offset=(0, 12), blur=22, alpha=90, color="#000000"))
    c.text((W / 2, 1097), p["line"], lf, fill="#FFFFFF", anchor="mm")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def _keycap(c, cx, cy, w, h, label, top, side, ink="#FFFFFF", f=None, strike=False, depth=16):
    c.shape("round", [cx - w / 2, cy - h / 2 + depth, cx + w / 2, cy + h / 2 + depth], fill=side, radius=22,
            shadow=dict(offset=(0, 14), blur=18, alpha=90, color="#14031C"))
    if isinstance(top, list):
        c.shape("round", [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], gradient=top, angle=90, radius=22)
    else:
        c.shape("round", [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=top, radius=22)
    c.shape("round", [cx - w / 2 + 14, cy - h / 2 + 10, cx + w / 2 - 14, cy + h / 2 - 16], fill=(255, 255, 255, 30), radius=16)
    c.text((cx, cy - 3), label, f, fill=ink, anchor="mm")
    if strike:
        tw, _ = measure(label, f)
        c.line([(cx - tw / 2 - 12, cy + 4), (cx + tw / 2 + 12, cy - 8)], "#E0315B", 6)


def keycaps(p):
    """Vivid purple: a mechanical keyboard is the focal point. The top row's keys are dull and
    struck through (vague verbs); two rows of big glossy ring-gradient keycaps carry the
    measurable verbs; the wide space bar types a model objective (writing research
    objectives)."""
    c = Canvas(C["purple"])
    c.gradient_bg([C["purple"], C["violet"], C["plum"]], angle=125)
    c.glow(820, 420, 340, C["pink"], 80)
    c.glow(200, 1050, 320, C["orange"], 70)
    c.dots(860, 1080, 6, 3, gap=24, color="#FFFFFF", alpha=80)
    c.plus(60, 300, color="#FFFFFF")
    c.logo(150, 112, 150)
    c.text((W - 66, 36), p["title1"], font("kufi", 76, 900), fill="#FFFFFF", anchor="ra",
           shadow=dict(offset=(0, 8), blur=18, alpha=90, color="#2A0035"))
    c.text((W - 66, 146), p["title2"], font("kufi", 76, 900), gradient=[C["yellow"], C["gold"], "#FFFFFF"], angle=0,
           anchor="ra")
    # keyboard plate
    x0, y0, x1, y1 = 70, 330, 1010, 1060
    c.shape("round", [x0, y0, x1, y1], fill="#2A0B38", radius=46,
            shadow=dict(offset=(0, 26), blur=40, alpha=120, color="#0D0214"))
    c.shape("round", [x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill="#371049", radius=36)
    # vague row
    tagf = font("almarai-xb", 24)
    c.text((x1 - 50, y0 + 52), p["bad_tag"], tagf, fill="#D9C2E6", anchor="ra")
    vf = font("kufi", 36, 800)
    for k, v in enumerate(p["bad"]):
        cx = x1 - 160 - k * 250
        _keycap(c, cx, y0 + 130, 210, 92, v, "#8D7C9A", "#5E4F6B", ink="#EDE4F2", f=vf, strike=True, depth=12)
    c.text((x1 - 50, y0 + 222), p["good_tag"], tagf, fill="#FFE7A8", anchor="ra")
    gf = font("kufi", 44, 900)
    tops = [[C["yellow"], C["orange"]], [C["orange"], C["pink"]], [C["pink"], C["magenta"]]]
    sides = ["#B4560E", "#A9284F", "#7E1666"]
    for row in range(2):
        for k in range(3):
            v = p["good"][row * 3 + k]
            cx = x1 - 175 - k * 290 - (20 if row else 0)
            cy = y0 + 320 + row * 150
            _keycap(c, cx, cy, 250, 116, v, tops[(k + row) % 3], sides[(k + row) % 3], f=gf)
    # space bar with a model objective
    sy = y0 + 625
    _keycap(c, (x0 + x1) / 2, sy, 800, 100, p["space"], "#FFFFFF", "#C9B6D6", ink=C["plum"], f=font("kufi", 34, 900), depth=14)
    c.text((W / 2, 1110), p["line"], font("almarai-xb", 30), fill="#FFFFFF", anchor="ma")
    c.footer(y=1262, dark=True, cta=p["cta"])
    return c


def _person(c, cx, cy, k, col):
    c.shape("ellipse", [cx - 7 * k, cy - 18 * k, cx + 7 * k, cy - 4 * k], fill=col)
    c.shape("round", [cx - 11 * k, cy - 1 * k, cx + 11 * k, cy + 18 * k], fill=col, radius=8 * k)


def population_lens(p):
    """Light: a crowd of tiny figures fills a panel (the study population); a big ring-gradient
    magnifying glass is the focal point — inside it a few figures appear large and in brand
    colours (the sample drawn from it); three rule cards underneath (population vs sample)."""
    from PIL import Image, ImageDraw
    from kit import s as sc
    c = Canvas(C["paper"])
    c.gradient_bg(["#FFFFFF", C["paper"], C["mist"]], angle=90)
    c.glow(820, 560, 360, C["purple"], 45)
    c.glow(200, 1000, 300, C["orange"], 40)
    c.plus(1030, 310, color=C["ink"])
    c.dots(40, 1060, 5, 3, gap=22, color=C["purple"], alpha=90)
    c.logo(150, 112, 150)
    c.text((W - 66, 40), p["title1"], font("kufi", 76, 900), fill=C["plum"], anchor="ra")
    c.text((W - 66, 150), p["title2"], font("kufi", 76, 900), gradient=[C["orange"], C["pink"], C["magenta"]],
           angle=0, anchor="ra")
    # population panel
    px0, py0, px1, py1 = 70, 310, 1010, 830
    c.shape("round", [px0, py0, px1, py1], fill="#FFFFFF", radius=34,
            shadow=dict(offset=(0, 18), blur=30, alpha=55, color="#2A0F3A"))
    c.text((px1 - 34, py0 + 26), p["pop_label"], font("kufi", 32, 900), fill=C["plum"], anchor="ra")
    c.text((px1 - 34, py0 + 80), p["pop_sub"], font("almarai-bold", 24), fill=C["muted"], anchor="ra")
    import random
    rnd = random.Random(7)
    pts = []
    for j in range(7):
        for i in range(19):
            x = px0 + 52 + i * 48 + (24 if j % 2 else 0)
            y = py0 + 150 + j * 47
            if x > px1 - 40:
                continue
            pts.append((x + rnd.uniform(-5, 5), y + rnd.uniform(-4, 4)))
    lx, ly, lr = 380, 585, 162
    for (x, y) in pts:
        if (x - lx) ** 2 + (y - ly) ** 2 < (lr + 14) ** 2:
            continue
        _person(c, x, y, 0.8, "#CDBFD8")
    # inside the lens: magnified, coloured sample
    sub = Canvas((0, 0, 0, 0))
    sub.shape("ellipse", [lx - lr, ly - lr, lx + lr, ly + lr], fill="#FBF6FF")
    cols = [C["purple"], C["magenta"], C["pink"], C["orange"], C["violet"]]
    k = 0
    for (x, y) in pts:
        mx, my = lx + (x - lx) * 1.9, ly + (y - ly) * 1.9
        if (mx - lx) ** 2 + (my - ly) ** 2 < (lr - 18) ** 2:
            picked = (k % 2 == 0)
            _person(sub, mx, my, 1.55, cols[k % 5] if picked else "#BBA9C8")
            k += 1
    mask = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(mask).ellipse([sc(lx - lr), sc(ly - lr), sc(lx + lr), sc(ly + lr)], fill=255)
    c.paste_masked(sub.im, mask)
    # handle + rim
    ang = math.radians(42)
    hx0, hy0 = lx + (lr + 4) * math.cos(ang), ly + (lr + 4) * math.sin(ang)
    hx1, hy1 = lx + (lr + 150) * math.cos(ang), ly + (lr + 150) * math.sin(ang)
    c.line([(hx0, hy0), (hx1, hy1)], C["plum"], 34)
    c.line([(hx0 + 6, hy0 + 6), (hx0 + 40, hy0 + 40)], C["orange"], 34)
    c.ring(lx, ly, lr + 16, 22, stops=RING, angle=40, shadow=True)
    # sample callout
    cx_, cy_ = 800, 690
    c.shape("round", [cx_ - 190, cy_ - 62, cx_ + 190, cy_ + 62], gradient=[C["purple"], C["magenta"]], angle=0, radius=30,
            shadow=dict(offset=(0, 12), blur=20, alpha=70, color="#2A0F3A"))
    c.text((cx_, cy_ - 22), p["sample_label"], font("kufi", 34, 900), fill="#FFFFFF", anchor="mm")
    c.text((cx_, cy_ + 26), p["sample_sub"], font("almarai-xb", 24), fill="#FBE9F5", anchor="mm")
    c.line([(cx_ - 190, cy_), (lx + lr + 30, cy_ - 40)], C["magenta"], 4)
    # rule cards
    rf, df = font("kufi", 28, 900), font("almarai-bold", 23)
    cw, gap = 290, 35
    for i, (t1, t2) in enumerate(p["rules"]):
        cx = 1010 - cw / 2 - i * (cw + gap)
        y0 = 885
        c.shape("round", [cx - cw / 2, y0, cx + cw / 2, y0 + 200], fill="#FFFFFF", radius=26,
                shadow=dict(offset=(0, 12), blur=22, alpha=45, color="#2A0F3A"))
        c.shape("round", [cx - cw / 2, y0, cx + cw / 2, y0 + 12], fill=cols[i * 2 % 5], radius=6)
        c.shape("ellipse", [cx - 24, y0 + 30, cx + 24, y0 + 78], gradient=RING, angle=45 + 30 * i)
        c.text((cx, y0 + 54), str(i + 1), font("latin", 26), fill="#FFFFFF", anchor="mm")
        c.text((cx, y0 + 116), t1, rf, fill=C["ink"], anchor="mm")
        c.text((cx, y0 + 162), t2, df, fill=C["muted"], anchor="mm")
    c.footer(y=1262, dark=False, cta=p["cta"])
    return c


TEMPLATES.update({"venn_methods": venn_methods, "keycaps": keycaps, "population_lens": population_lens})
