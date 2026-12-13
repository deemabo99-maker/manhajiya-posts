"""
Reel bank 02 (Dec 2026): ten new self-drawing elements for the shared reel engine,
and a runner that applies the spec's brand first.

    python3 engine/bank02.py <spec.json> <out.mp4>

Elements (all redrawn every frame, registered into reel.DYNAMIC):
  crowd      a population of people icons; a magnifying lens sweeps it and picks a
             stratified sample (the same share from each group), which then gathers
  gauge      a reliability dial with coloured zones; the needle swings between keyed
             values with a spring and the readout counts with it
  puzzle     a wall of study tiles flies in and locks; one slot stays open as the gap,
             then the last piece flies in and snaps
  tokens     a citation as word blocks; each state reorders them (wrong ones shake red,
             right ones settle green)
  sortbars   journals as bars of impact; they rain in, sort themselves, then split into
             four quartiles that light up Q1..Q4
  tree       a decision tree of hexagonal nodes; a pulse travels a chosen path, lighting
             the edges and nodes it crosses
  radar      a page under a rotating radar beam; flagged lines light up with tags, then
             turn green one by one after revision
  keylock    a key whose teeth are cut one by one (each tooth a requirement), slides into
             a hexagonal lock and turns it
  honey      a honeycomb: the centre cell holds a result, the six around it flip over to
             the questions that turn it into a discussion
  sieve      data rows run through a hexagonal gate; flawed rows are tagged and drop out,
             clean rows stack into a tidy table
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brands  # noqa: E402
import kit  # noqa: E402
import reel  # noqa: E402
from kit import C, font, rgb  # noqa: E402
from reel import (_overlay_draw, _rgba, clamp, ease_out_back, ease_out_cubic, place,  # noqa: E402
                  sprite_box, sprite_pill, sprite_text)

SS = 2


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def hexpts(cx, cy, r, rot=30):
    return [(cx + r * math.cos(math.radians(60 * q + rot)), cy + r * math.sin(math.radians(60 * q + rot)))
            for q in range(6)]


def _kw(t):
    return {"direction": "rtl", "language": "ar"} if any("؀" <= c <= "ۿ" for c in t) else {}


def text_sprite(text, size, color, fname="almarai-xb", shadow=False):
    return sprite_text(text, fname, size, None, color, shadow=shadow)


def multiline(lines, size, color, fname="almarai-xb", gap=1.18):
    sprs = [text_sprite(l, size, color, fname) for l in lines]
    w = max(s.width for s in sprs)
    lh = int(size * gap)
    h = sprs[0].height + lh * (len(sprs) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for i, s in enumerate(sprs):
        out.alpha_composite(s, ((w - s.width) // 2, i * lh))
    return out


def scaled(spr, sx, sy=None):
    sy = sx if sy is None else sy
    return spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)


def faded(spr, a):
    if a >= 0.999:
        return spr
    s = spr.copy()
    s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    return s


# ------------------------------------------------------------------ crowd
def person(size, col, ring=None):
    k = 4
    W, H = int(size * 1.0 * k), int(size * 1.3 * k)
    img = Image.new("RGBA", (W + 8 * k, H + 8 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    o = 4 * k
    if ring:
        d.ellipse([o - 2 * k, o - 2 * k, W + o + 2 * k, H + o + 2 * k], outline=rgb(ring), width=3 * k)
    hr = W * 0.22
    d.ellipse([o + W / 2 - hr, o + H * 0.12, o + W / 2 + hr, o + H * 0.12 + 2 * hr], fill=rgb(col))
    d.rounded_rectangle([o + W * 0.2, o + H * 0.5, o + W * 0.8, o + H * 0.95], radius=W * 0.25, fill=rgb(col))
    return img.resize((img.width // k, img.height // k), Image.LANCZOS)


class DynCrowd:
    def __init__(self, e):
        self.e = e
        cols, rows = e.get("cols", 10), e.get("rows", 12)
        x0, y0 = e["x"] - e["w"] / 2, e["y"] - e["h"] / 2
        dx, dy = e["w"] / (cols - 1), e["h"] / (rows - 1)
        groups = e["groups"]            # [[colour, n_rows], ...]
        self.pos, self.grp = [], []
        r0 = 0
        for gi, (col, nr) in enumerate(groups):
            for r in range(r0, r0 + nr):
                for c in range(cols):
                    self.pos.append((x0 + (cols - 1 - c) * dx, y0 + r * dy))   # RTL: start on the right
                    self.grp.append(gi)
            r0 += nr
        self.cols, self.rows = cols, rows
        sz = e.get("size", 52)
        self.spr = [person(sz, col) for col, _ in groups]
        self.hi = [person(sz * 1.08, col, ring=e.get("ring", C["gold"])) for col, _ in groups]
        every = e.get("every", 5)
        self.picked = set()
        for gi in range(len(groups)):
            idx = [i for i, g in enumerate(self.grp) if g == gi]
            for j, i in enumerate(idx):
                if j % every == every // 2:
                    self.picked.add(i)
        # lens path: serpentine over rows
        lp = e.get("lens")
        self.pick_t = {}
        if lp:
            n = len(self.pos)
            for i in range(n):
                r, c = divmod(i, cols)
                cc = c if r % 2 == 0 else cols - 1 - c
                u = (r * cols + cc) / max(n - 1, 1)
                if i in self.picked:
                    self.pick_t[i] = lp["t"] + u * lp["dur"]
        g = e.get("gather")
        self.target = {}
        if g:
            pk = sorted(self.picked)
            gc = g.get("cols", 6)
            for j, i in enumerate(pk):
                r, c = divmod(j, gc)
                self.target[i] = (g["x"] + (gc - 1) / 2 * g.get("dx", 70) - c * g.get("dx", 70),
                                  g["y"] + r * g.get("dy", 86))

    def lens_pos(self, t):
        lp = self.e["lens"]
        u = clamp((t - lp["t"]) / lp["dur"])
        n = len(self.pos)
        k = u * (n - 1)
        r, c = divmod(int(k), self.cols)
        cc = c if r % 2 == 0 else self.cols - 1 - c
        i = min(r * self.cols + cc, n - 1)
        # interpolate towards the next cell along the serpentine
        k2 = min(int(k) + 1, n - 1)
        r2, c2 = divmod(k2, self.cols)
        cc2 = c2 if r2 % 2 == 0 else self.cols - 1 - c2
        j = min(r2 * self.cols + cc2, n - 1)
        f = k - int(k)
        (ax, ay), (bx, by) = self.pos[i], self.pos[j]
        return ax + (bx - ax) * f, ay + (by - ay) * f

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        lp, g = e.get("lens"), e.get("gather")
        lens_end = lp["t"] + lp["dur"] if lp else 1e9
        for i, (x, y) in enumerate(self.pos):
            r, c = divmod(i, self.cols)
            a = clamp((t - t0 - (r + c) * 0.018) / 0.3)
            if a <= 0:
                continue
            picked = i in self.picked and t >= self.pick_t.get(i, 1e9)
            if picked:
                q = clamp((t - self.pick_t[i]) / 0.35)
                sc = 1 + 0.35 * math.sin(q * math.pi) if q < 1 else 1.0
                if g and t > g["t"]:
                    m = smooth((t - g["t"] - (i % 7) * 0.03) / 0.9)
                    tx, ty = self.target[i]
                    x, y = x + (tx - x) * m, y + (ty - y) * m
                place(frame, self.hi[self.grp[i]], x, y, a, sc)
            else:
                dim = 1.0
                if t > lens_end:
                    dim = 1 - 0.7 * clamp((t - lens_end) / 0.5)
                place(frame, self.spr[self.grp[i]], x, y, a * dim)
        if lp and lp["t"] - 0.3 < t < lens_end + 0.4:
            a = clamp((t - lp["t"] + 0.3) / 0.3) * (1 - clamp((t - lens_end) / 0.4))
            lx, ly = self.lens_pos(t)
            R = e.get("lens_r", 74)

            def fn(d, ox, oy, k):
                cx, cy = (lx - ox) * k, (ly - oy) * k
                d.ellipse([cx - R * k, cy - R * k, cx + R * k, cy + R * k], fill=(255, 255, 255, int(40 * a)),
                          outline=(255, 255, 255, int(255 * a)), width=int(9 * k))
                hx, hy = cx + R * 0.72 * k, cy + R * 0.72 * k
                d.line([(hx, hy), (hx + 70 * k, hy + 70 * k)], fill=rgb(C["gold"])[:3] + (int(255 * a),), width=int(18 * k))
            _overlay_draw(frame, (lx - R - 20, ly - R - 20, lx + R + 110, ly + R + 110), fn)


# ------------------------------------------------------------------ gauge
class DynGauge:
    def __init__(self, e):
        self.e = e
        self.cache = {}
        self.tick_sprs = [(v, text_sprite(f"{v:g}", e.get("tick_size", 30), "#FFFFFF", "latin")) for v in e.get("ticks", [])]

    def value(self, t):
        keys = self.e["keys"]
        v = keys[0][1]
        for (ta, va), (tb, vb) in zip(keys, keys[1:]):
            if t >= tb:
                v = vb
            elif t > ta:
                q = (t - ta) / max(tb - ta, 1e-3)
                v = va + (vb - va) * ease_out_back(min(q * 1.0, 1), 1.4)
                break
        return v

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        a = clamp((t - t0) / 0.4)
        cx, cy, R = e["x"], e["y"], e.get("r", 360)
        v = self.value(t)
        ang = lambda val: math.radians(180 + 180 * clamp(val, -0.02, 1.02))

        def fn(d, ox, oy, k):
            X, Y = (cx - ox) * k, (cy - oy) * k
            box = [X - R * k, Y - R * k, X + R * k, Y + R * k]
            d.arc(box, 180, 360, fill=(255, 255, 255, int(40 * a)), width=int(70 * k))
            for lo, hi, col in e["zones"]:
                d.arc(box, 180 + 180 * lo, 180 + 180 * hi, fill=_rgba(col)[:3] + (int(255 * a),), width=int(54 * k))
            for val, _ in self.tick_sprs:
                th = ang(val)
                r1, r2 = (R - 46) * k, (R + 44) * k
                d.line([(X + r1 * math.cos(th), Y + r1 * math.sin(th)), (X + r2 * math.cos(th), Y + r2 * math.sin(th))],
                       fill=(255, 255, 255, int(230 * a)), width=int(5 * k))
            th = ang(v)
            L = (R - 70) * k
            tip = (X + L * math.cos(th), Y + L * math.sin(th))
            n = (math.cos(th + math.pi / 2) * 16 * k, math.sin(th + math.pi / 2) * 16 * k)
            d.polygon([tip, (X + n[0], Y + n[1]), (X - n[0], Y - n[1])], fill=(255, 255, 255, int(255 * a)))
            d.ellipse([X - 30 * k, Y - 30 * k, X + 30 * k, Y + 30 * k], fill=rgb(C["plum"])[:3] + (int(255 * a),),
                      outline=(255, 255, 255, int(255 * a)), width=int(6 * k))
        _overlay_draw(frame, (cx - R - 70, cy - R - 70, cx + R + 70, cy + 50), fn)
        for val, spr in self.tick_sprs:
            th = ang(val)
            place(frame, spr, cx + (R + 86) * math.cos(th), cy + (R + 86) * math.sin(th) - 6, a)
        key = round(v, 2)
        if key not in self.cache:
            self.cache[key] = text_sprite(f"{e.get('label', 'α')} = {max(key, 0):.2f}", e.get("read_size", 76),
                                          "#FFFFFF", "latin", shadow=True)
        place(frame, self.cache[key], cx, cy + e.get("read_dy", 110), a)


# ------------------------------------------------------------------ puzzle
def tile_sprite(w, label, sub, col, ink="#FFFFFF", knobs=True):
    k = 2
    pad = 30
    img = Image.new("RGBA", ((w + 2 * pad) * k, (w + 2 * pad) * k), (0, 0, 0, 0))
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = pad * k, pad * k, (pad + w) * k, (pad + w) * k
    d.rounded_rectangle([x0, y0, x1, y1], radius=22 * k, fill=255)
    if knobs:
        r = w * 0.13 * k
        d.ellipse([(x0 + x1) / 2 - r, y0 - r * 1.3, (x0 + x1) / 2 + r, y0 + r * 0.7], fill=255)   # top tab
        d.ellipse([x1 - r * 0.7, (y0 + y1) / 2 - r, x1 + r * 1.3, (y0 + y1) / 2 + r], fill=255)   # right tab
        d.ellipse([(x0 + x1) / 2 - r, y1 - r * 0.9, (x0 + x1) / 2 + r, y1 + r * 1.1], fill=0)     # bottom blank
    sh = m.filter(ImageFilter.GaussianBlur(10 * k)).point(lambda v: int(v * 0.4))
    shl = Image.new("RGBA", img.size, (10, 4, 20, 0)); shl.putalpha(sh)
    img.alpha_composite(shl, (0, 8 * k))
    fill = Image.new("RGBA", img.size, _rgba(col)); img.paste(fill, (0, 0), m)
    hl = Image.new("L", img.size, 0)
    ImageDraw.Draw(hl).rounded_rectangle([x0 + 6 * k, y0 + 6 * k, x1 - 6 * k, y0 + w * 0.35 * k], radius=16 * k, fill=40)
    img.paste(Image.new("RGBA", img.size, (255, 255, 255, 255)), (0, 0), hl)
    img = img.resize((img.width // k, img.height // k), Image.LANCZOS)
    t1 = text_sprite(label, 30, ink)
    img.alpha_composite(t1, (img.width // 2 - t1.width // 2, img.height // 2 - t1.height // 2 - 18))
    if sub:
        t2 = text_sprite(sub, 26, ink, "latin")
        img.alpha_composite(t2, (img.width // 2 - t2.width // 2, img.height // 2 - t2.height // 2 + 26))
    return img


class DynPuzzle:
    def __init__(self, e):
        self.e = e
        cols, rows, s = e.get("cols", 3), e.get("rows", 3), e.get("size", 230)
        gap = e.get("gap_px", 18)
        self.cells = []
        rng = np.random.default_rng(e.get("seed", 2))
        palette = e.get("colors", [C["violet"], C["purple"], C["magenta"], C["plum"]])
        for i, item in enumerate(e["tiles"]):
            r, c = divmod(i, cols)
            x = e["x"] + ((cols - 1) / 2 - c) * (s + gap)
            y = e["y"] + (r - (rows - 1) / 2) * (s + gap)
            if item is None:
                self.gap_xy = (x, y)
                self.cells.append(None)
                continue
            spr = tile_sprite(s, item[0], item[1] if len(item) > 1 else "", palette[i % len(palette)])
            ang = rng.uniform(-40, 40)
            off = (rng.uniform(-700, 700), rng.uniform(-900, 900))
            self.cells.append((spr, x, y, ang, off))
        fin = e["final"]
        self.fin = tile_sprite(s, fin["label"], fin.get("sub", ""), fin.get("color", C["gold"]), ink=C["ink"])
        self.gap_lbl = text_sprite(e.get("gap_label", "الفجوة"), 40, e.get("gap_color", C["gold"]))

    def draw(self, frame, t):
        e = self.e
        t0, st = e.get("t", 0), e.get("stagger", 0.12)
        s = e.get("size", 230)
        k = 0
        for c in self.cells:
            if c is None:
                continue
            spr, x, y, ang, (ox, oy) = c
            tt = t0 + k * st
            k += 1
            if t < tt:
                continue
            q = ease_out_cubic(clamp((t - tt) / 0.55))
            a = clamp((t - tt) / 0.15)
            sp = spr if q >= 0.999 else spr.rotate(ang * (1 - q), resample=Image.BILINEAR, expand=True)
            place(frame, sp, x + ox * (1 - q), y + oy * (1 - q), a)
        gx, gy = self.gap_xy
        fin = e["final"]
        tg = t0 + k * st + 0.3
        if t > tg and t < fin["t"] + 0.6:
            pulse = 0.55 + 0.45 * math.sin((t - tg) * 6)
            al = clamp((t - tg) / 0.3) * (1 - clamp((t - fin["t"] - 0.3) / 0.3))

            def fn(d, ox, oy, kk):
                x0, y0 = (gx - s / 2 - ox) * kk, (gy - s / 2 - oy) * kk
                L = s * kk
                col = _rgba(e.get("gap_color", C["gold"]))[:3] + (int(255 * al * pulse),)
                seg = 22 * kk
                for i in range(0, int(L), int(seg * 2)):
                    for (a1, b1, a2, b2) in ((x0 + i, y0, x0 + min(i + seg, L), y0), (x0 + i, y0 + L, x0 + min(i + seg, L), y0 + L),
                                             (x0, y0 + i, x0, y0 + min(i + seg, L)), (x0 + L, y0 + i, x0 + L, y0 + min(i + seg, L))):
                        d.line([(a1, b1), (a2, b2)], fill=col, width=int(7 * kk))
            _overlay_draw(frame, (gx - s / 2 - 10, gy - s / 2 - 10, gx + s / 2 + 10, gy + s / 2 + 10), fn)
            place(frame, self.gap_lbl, gx, gy, al * pulse)
        if t > fin["t"]:
            q = clamp((t - fin["t"]) / fin.get("dur", 0.6))
            qq = ease_out_back(q, 1.3)
            sx, sy = fin.get("from", (gx, gy + 700))
            x, y = sx + (gx - sx) * qq, sy + (gy - sy) * qq
            sp = self.fin if q >= 0.999 else self.fin.rotate(30 * (1 - q), resample=Image.BILINEAR, expand=True)
            place(frame, sp, x, y, clamp(q * 3), 1 + 0.25 * (1 - q))


# ------------------------------------------------------------------ tokens
class DynTokens:
    STY = {"neutral": ("#FFFFFF", "#1E1A22"), "wrong": ("#E8457E", "#FFFFFF"), "right": ("#1FAF5A", "#FFFFFF"),
           "hint": ("#FFD45C", "#1E1A22")}

    def __init__(self, e):
        self.e = e
        size = e.get("size", 40)
        self.spr = {}
        for i, it in enumerate(e["items"]):
            for st, (bg, fg) in self.STY.items():
                fname = it.get("font", "latin" if it["text"].isascii() else "almarai-xb")
                self.spr[(i, st)] = sprite_pill(it["text"], size, fg, bg, None, None, fname=fname, padx=it.get("padx", 26))
        self.layouts = []
        for s in e["states"]:
            xs = {}
            order = s["order"]
            wsum = sum(self.spr[(i, "neutral")].width for i in order) + e.get("gap", 6) * (len(order) - 1)
            x = e["x"] + wsum / 2
            for i in order:                       # RTL: the first token sits on the right
                w = self.spr[(i, "neutral")].width
                xs[i] = x - w / 2
                x -= w + e.get("gap", 6)
            self.layouts.append(xs)

    def draw(self, frame, t):
        e = self.e
        states = e["states"]
        if t < states[0]["t"]:
            return
        k = max(i for i, s in enumerate(states) if t >= s["t"])
        cur, prev = self.layouts[k], self.layouts[max(k - 1, 0)]
        q = smooth((t - states[k]["t"]) / 0.55) if k > 0 else 1.0
        st = states[k].get("style", "neutral")
        for i in cur:
            x = prev.get(i, cur[i]) + (cur[i] - prev.get(i, cur[i])) * q
            y = e["y"]
            a = 1.0 if i in prev or k == 0 else q
            if k == 0:
                a = clamp((t - states[0]["t"] - list(cur).index(i) * 0.12) / 0.25)
                y += (1 - a) * 40
            if st == "wrong":
                dt = t - states[k]["t"]
                if dt < 0.6:
                    x += 14 * math.sin(dt * 40) * (1 - dt / 0.6)
            style = st if st != "right" or q >= 0.6 else "neutral"
            place(frame, self.spr[(i, style)], x, y, a)


# ------------------------------------------------------------------ sortbars
class DynSortBars:
    def __init__(self, e):
        self.e = e
        rng = np.random.default_rng(e.get("seed", 5))
        n = e.get("n", 40)
        self.h = list(np.sort(rng.uniform(0.12, 1.0, n)))
        rng.shuffle(self.h)
        order = np.argsort(self.h)[::-1]          # tallest first
        self.rank = {int(i): r for r, i in enumerate(order)}
        self.lbls = [text_sprite(l, e.get("label_size", 54), "#FFFFFF", "latin", shadow=True) for l in e.get("labels", ["Q1", "Q2", "Q3", "Q4"])]
        self.qcol = e.get("qcolors", ["#1FAF5A", "#FFC21A", "#F28C28", "#E8457E"])

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        n = len(self.h)
        W, H = e["w"], e["h"]
        x1 = e["x"] + W / 2           # RTL: rank 0 at the right
        base = e["y"] + H / 2
        slot = W / n
        bw = slot * 0.68
        qs = smooth((t - e["sort_t"]) / 1.1)
        qsplit = clamp((t - e["split_t"]) / 0.5)
        bars = []
        for i, hv in enumerate(self.h):
            ta = t0 + i * 0.03
            if t < ta:
                continue
            drop = ease_out_back(clamp((t - ta) / 0.45), 1.2)
            xa = x1 - (i + 0.5) * slot
            xb = x1 - (self.rank[i] + 0.5) * slot
            arc = math.sin(qs * math.pi) * (60 if (i % 2) else -60) * (0 < qs < 1)
            x = xa + (xb - xa) * qs
            hh = max(2.0, hv * H * drop)
            quart = min(self.rank[i] * 4 // n, 3)
            col = _rgba(e.get("bar", "#FFFFFF"))
            if qsplit > 0:
                c2 = _rgba(self.qcol[quart])
                col = tuple(int(col[j] + (c2[j] - col[j]) * qsplit) for j in range(3)) + (255,)
            bars.append((x, hh, arc, col))

        def fn(d, ox, oy, k):
            for x, hh, arc, col in bars:
                d.rounded_rectangle([(x - bw / 2 - ox) * k, (base - hh - oy + arc * 0.0) * k,
                                     (x + bw / 2 - ox) * k, (base - oy) * k], radius=bw * 0.3 * k, fill=col)
            if qsplit > 0:
                for qd in (1, 2, 3):
                    xx = x1 - qd * W / 4
                    hh = H * clamp(qsplit * 1.4)
                    d.line([((xx - ox) * k, (base + 10 - oy) * k), ((xx - ox) * k, (base - hh - 10 - oy) * k)],
                           fill=(255, 255, 255, 200), width=int(4 * k))
        _overlay_draw(frame, (e["x"] - W / 2 - 20, e["y"] - H / 2 - 40, e["x"] + W / 2 + 20, base + 20), fn)
        if qsplit > 0:
            for q, spr in enumerate(self.lbls):
                tq = e["split_t"] + 0.25 + q * 0.18
                a = clamp((t - tq) / 0.3)
                if a > 0:
                    place(frame, spr, x1 - (q + 0.5) * W / 4, base + e.get("label_dy", 62), a, 0.6 + 0.4 * ease_out_back(a))


# ------------------------------------------------------------------ tree
def hexpill(text, size, fill, fg, outline=None, w=None):
    f = font("almarai-xb", size)
    l, t_, r, b = f.getbbox(text, **_kw(text))
    tw = (r - l) / SS
    h = size * 2.1
    W = w or tw + size * 2.2
    k = 2
    img = Image.new("RGBA", (int(W + 40) * k, int(h + 40) * k), (0, 0, 0, 0))
    m = Image.new("L", img.size, 0)
    x0, y0, x1, y1 = 20 * k, 20 * k, (20 + W) * k, (20 + h) * k
    cy = (y0 + y1) / 2
    poly = [(x0 + h * 0.45 * k, y0), (x1 - h * 0.45 * k, y0), (x1, cy), (x1 - h * 0.45 * k, y1), (x0 + h * 0.45 * k, y1), (x0, cy)]
    ImageDraw.Draw(m).polygon(poly, fill=255)
    if fill:
        sh = m.filter(ImageFilter.GaussianBlur(9 * k)).point(lambda v: int(v * 0.35))
        shl = Image.new("RGBA", img.size, (4, 10, 30, 0)); shl.putalpha(sh)
        img.alpha_composite(shl, (0, 7 * k))
        img.paste(Image.new("RGBA", img.size, _rgba(fill)), (0, 0), m)
    if outline:
        ImageDraw.Draw(img).line(poly + [poly[0]], fill=_rgba(outline), width=3 * k, joint="curve")
    img = img.resize((img.width // k, img.height // k), Image.LANCZOS)
    ts = text_sprite(text, size, fg)
    img.alpha_composite(ts, (img.width // 2 - ts.width // 2, img.height // 2 - ts.height // 2))
    return img


class DynTree:
    def __init__(self, e):
        self.e = e
        self.dim, self.lit = {}, {}
        for nid, n in e["nodes"].items():
            sz = n.get("size", 34)
            leaf = n.get("leaf")
            self.dim[nid] = hexpill(n["text"], sz, None, "#AFC6EE", outline="#5E7DBE")
            if leaf:
                self.lit[nid] = hexpill(n["text"], sz + 4, "#FFFFFF", C["purple"])
            else:
                self.lit[nid] = hexpill(n["text"], sz, C["magenta"], "#FFFFFF")
        self.reach = {}
        self.edge_t = {}
        for p in e["paths"]:
            ids, t0, per = p["ids"], p["t"], p.get("per", 0.55)
            for j, nid in enumerate(ids):
                self.reach.setdefault(nid, t0 + j * per)
                if j:
                    self.edge_t[(ids[j - 1], nid)] = (t0 + (j - 1) * per, per)

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        a = clamp((t - t0) / 0.5)
        N = e["nodes"]

        def fn(d, ox, oy, k):
            for (p, c) in e["edges"]:
                (x1, y1), (x2, y2) = (N[p]["x"], N[p]["y"]), (N[c]["x"], N[c]["y"])
                d.line([((x1 - ox) * k, (y1 - oy) * k), ((x2 - ox) * k, (y2 - oy) * k)],
                       fill=(143, 184, 255, int(110 * a)), width=int(4 * k))
            for (p, c), (te, per) in self.edge_t.items():
                q = clamp((t - te) / per)
                if q <= 0:
                    continue
                (x1, y1), (x2, y2) = (N[p]["x"], N[p]["y"]), (N[c]["x"], N[c]["y"])
                xe, ye = x1 + (x2 - x1) * q, y1 + (y2 - y1) * q
                d.line([((x1 - ox) * k, (y1 - oy) * k), ((xe - ox) * k, (ye - oy) * k)], fill=(255, 255, 255, 255), width=int(9 * k))
                if q < 1:
                    r = 16 * k
                    d.ellipse([(xe - ox) * k - r, (ye - oy) * k - r, (xe - ox) * k + r, (ye - oy) * k + r], fill=rgb(C["gold"]))
        xs = [n["x"] for n in N.values()]; ys = [n["y"] for n in N.values()]
        _overlay_draw(frame, (min(xs) - 30, min(ys) - 30, max(xs) + 30, max(ys) + 30), fn)
        for nid, n in N.items():
            tr = self.reach.get(nid)
            if tr is not None and t >= tr:
                q = clamp((t - tr) / 0.35)
                place(frame, self.dim[nid], n["x"], n["y"], a * (1 - q))
                sc = 1 + 0.18 * math.sin(q * math.pi) if q < 1 else 1.0
                if n.get("leaf") and q >= 1:
                    sc = 1 + 0.03 * math.sin((t - tr) * 5)
                place(frame, self.lit[nid], n["x"], n["y"], q, sc)
            else:
                place(frame, self.dim[nid], n["x"], n["y"], a)


# ------------------------------------------------------------------ radar
class DynRadar:
    def __init__(self, e):
        self.e = e
        self.page = sprite_box(e["w"], e["h"], 26, "#FFFFFF")
        n = e.get("lines", 12)
        rng = np.random.default_rng(e.get("seed", 3))
        self.lw = [rng.uniform(0.55, 0.95) for _ in range(n)]
        self.tags = {}
        for f in e["flags"]:
            col = e.get("sim_color", "#F28C28") if f["kind"] == "sim" else e.get("ai_color", "#22B8E6")
            self.tags[f["line"]] = (f, col, sprite_pill(f["tag"], 26, "#FFFFFF", col, None, None, padx=18))
        self.ok = sprite_pill("✓", 26, "#FFFFFF", "#1FAF5A", None, None, fname="latin", padx=14)

    def line_y(self, i):
        e = self.e
        top = e["y"] - e["h"] / 2 + 110
        return top + i * (e["h"] - 170) / (e.get("lines", 12) - 1)

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        a = clamp((t - t0) / 0.35)
        place(frame, self.page, e["x"], e["y"] + (1 - ease_out_cubic(a)) * 80, a)
        x0, x1 = e["x"] - e["w"] / 2 + 50, e["x"] + e["w"] / 2 - 50
        s0, s1 = e["sweep"]
        n = e.get("lines", 12)
        flagged_at = {}
        for i, (f, col, _) in self.tags.items():
            flagged_at[i] = s0 + (s1 - s0) * (i + 0.5) / n
        fix_t = e.get("fix_t", 1e9)

        def fn(d, ox, oy, k):
            for i in range(n):
                y = self.line_y(i)
                w = (x1 - x0) * self.lw[i]
                xa = x1 - w
                if i in self.tags and t >= flagged_at[i]:
                    f, col, _ = self.tags[i]
                    q = clamp((t - flagged_at[i]) / 0.3)
                    fx = clamp((t - fix_t - list(self.tags).index(i) * 0.25) / 0.4)
                    c = _rgba(col)
                    g = _rgba("#1FAF5A")
                    cc = tuple(int(c[j] + (g[j] - c[j]) * fx) for j in range(3))
                    d.rounded_rectangle([(x1 - (x1 - xa) * q - 8 - ox) * k, (y - 20 - oy) * k, (x1 + 8 - ox) * k, (y + 20 - oy) * k],
                                        radius=8 * k, fill=cc + (int(110 - 50 * fx),))
                d.rounded_rectangle([(xa - ox) * k, (y - 7 - oy) * k, (x1 - ox) * k, (y + 7 - oy) * k], radius=7 * k, fill=(196, 206, 224, 255))
            if s0 <= t <= s1 + 0.2:
                # radar beam: a bright horizontal blade travelling down the page, with a fading wake
                u = clamp((t - s0) / (s1 - s0))
                yb = self.line_y(0) - 40 + u * (self.line_y(n - 1) - self.line_y(0) + 80)
                for j in range(26):
                    yy = yb - j * 6
                    al = int(150 * (1 - j / 26))
                    d.line([((x0 - 30 - ox) * k, (yy - oy) * k), ((x1 + 30 - ox) * k, (yy - oy) * k)],
                           fill=rgb(e.get("beam", C["magenta"]))[:3] + (al,), width=int(6 * k))
                d.line([((x0 - 30 - ox) * k, (yb - oy) * k), ((x1 + 30 - ox) * k, (yb - oy) * k)], fill=(255, 255, 255, 255), width=int(5 * k))
        _overlay_draw(frame, (e["x"] - e["w"] / 2 - 40, e["y"] - e["h"] / 2 - 10, e["x"] + e["w"] / 2 + 40, e["y"] + e["h"] / 2 + 10), fn)
        for i, (f, col, spr) in self.tags.items():
            if t >= flagged_at[i] + 0.15:
                fx = t >= fix_t + list(self.tags).index(i) * 0.25 + 0.2
                q = clamp((t - flagged_at[i] - 0.15) / 0.3)
                sp = self.ok if fx else spr
                place(frame, sp, x0 + sp.width / 2 - 20, self.line_y(i), q, 0.7 + 0.3 * ease_out_back(q))


# ------------------------------------------------------------------ keylock
class DynKeyLock:
    def __init__(self, e):
        self.e = e
        self.labels = [sprite_pill(tk["label"], 30, C["ink"], "#FFFFFF", None, None, padx=20) for tk in e["teeth"]]

    def key_layer(self, t, teeth_q):
        e = self.e
        L = e.get("len", 560)
        k = 2
        W, H = int((L + 260) * k), int(360 * k)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        cy = H / 2
        steel = [rgb("#E9EEF5"), rgb("#B7C2D2"), rgb("#8A97AB")]
        R = 105 * k
        bx = 20 * k + R
        d.ellipse([bx - R, cy - R, bx + R, cy + R], fill=steel[1], outline=steel[2], width=6 * k)
        d.polygon(hexpts(bx, cy, R * 0.45, 0), fill=rgb(C["plum"]))
        sx0, sx1 = bx + R - 10 * k, bx + R + L * k
        d.rounded_rectangle([sx0, cy - 26 * k, sx1, cy + 26 * k], radius=12 * k, fill=steel[0], outline=steel[2], width=4 * k)
        n = len(e["teeth"])
        for i, q in enumerate(teeth_q):
            if q <= 0:
                continue
            tw = (L * 0.72) / n
            tx = sx0 + (L * 0.22) * k + i * tw * k
            th = (40 + 34 * ((i * 7) % 3)) * k * ease_out_back(q, 1.6)
            d.polygon([(tx + 6 * k, cy + 22 * k), (tx + tw * k - 6 * k, cy + 22 * k), (tx + tw * k - 18 * k, cy + 22 * k + th),
                       (tx + 18 * k, cy + 22 * k + th)], fill=steel[1], outline=steel[2])
        return img.resize((W // k, H // k), Image.LANCZOS)

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        a = clamp((t - t0) / 0.4)
        lx, ly, LR = e["lock_x"], e["y"], e.get("lock_r", 190)
        teeth_q = [clamp((t - tk["t"]) / 0.35) for tk in e["teeth"]]
        ins = smooth((t - e["insert_t"]) / 0.8)
        turn = smooth((t - e["turn_t"]) / 0.6)
        key = self.key_layer(t, teeth_q)
        L = e.get("len", 560)
        kx0 = e["key_x"] + ins * e.get("travel", 330)
        sy = max(0.18, abs(math.cos(turn * math.pi / 2)))
        ks = key.resize((key.width, max(1, int(key.height * sy))), Image.BILINEAR)
        place(frame, ks, kx0 + key.width / 2, ly, a)
        # labels under the teeth, before the key goes in
        n = len(e["teeth"])
        for i, (tk, spr) in enumerate(zip(e["teeth"], self.labels)):
            q = teeth_q[i] * (1 - clamp((t - e["insert_t"] + 0.2) / 0.3))
            if q > 0:
                tx = e.get("label_x", 540)
                yy = e.get("label_y", ly + 210) + i * e.get("label_dy", 78)
                place(frame, spr, tx + (1 - ease_out_cubic(q)) * 120, yy, q)
        # the lock, drawn over the key's tip
        glow = clamp((t - e["turn_t"] - 0.4) / 0.4)

        def fn(d, ox, oy, k):
            X, Y = (lx - ox) * k, (ly - oy) * k
            if glow > 0:
                for g in range(6):
                    rr = (LR + 20 + g * 14) * k
                    d.polygon(hexpts(X, Y, rr, 0), outline=(143, 184, 255, int(120 * glow * (1 - g / 6))), width=int(6 * k))
            d.polygon(hexpts(X, Y, LR * k, 0), fill=rgb("#AEB9C9"), outline=rgb("#6D7A8F"), width=int(6 * k))
            d.polygon(hexpts(X, Y, LR * 0.8 * k, 0), fill=rgb(C["plum"]))
            rot = 60 * turn
            d.polygon(hexpts(X, Y, LR * 0.62 * k, rot), fill=rgb(C["magenta"]) if glow < 0.5 else rgb("#8FB8FF"))
            d.polygon(hexpts(X, Y, LR * 0.3 * k, rot), fill=rgb("#E9EEF5"))
            # keyhole
            kh = 16 * k
            d.ellipse([X - kh, Y - kh * 1.6, X + kh, Y + kh * 0.4], fill=rgb(C["night"]))
            d.polygon([(X - kh * 0.6, Y), (X + kh * 0.6, Y), (X + kh * 0.9, Y + kh * 2.2), (X - kh * 0.9, Y + kh * 2.2)], fill=rgb(C["night"]))
        _overlay_draw(frame, (lx - LR - 110, ly - LR - 110, lx + LR + 110, ly + LR + 110), fn)


# ------------------------------------------------------------------ honey
class DynHoney:
    def __init__(self, e):
        self.e = e
        R = e.get("r", 150)
        self.R = R
        self.center = self.cell(e["center"], C["gold"], C["ink"], e.get("center_size", 40))
        self.back = self.cell("", "#C9D2DE", C["ink"])
        self.fronts = [self.cell(c["text"], c.get("fill", C["magenta"]), "#FFFFFF", e.get("size", 34)) for c in e["cells"]]
        self.pos = [(e["x"], e["y"])] + [(e["x"] + math.sqrt(3) * R * 1.04 * math.cos(math.radians(60 * q - 90)),
                                          e["y"] + math.sqrt(3) * R * 1.04 * math.sin(math.radians(60 * q - 90))) for q in range(6)]

    def cell(self, text, fill, fg, size=34):
        R = self.R if hasattr(self, "R") else self.e.get("r", 150)
        k = 2
        S = int((2 * R + 50) * k)
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).polygon(hexpts(S / 2, S / 2, R * k, 30), fill=255)
        sh = m.filter(ImageFilter.GaussianBlur(10 * k)).point(lambda v: int(v * 0.4))
        shl = Image.new("RGBA", img.size, (4, 10, 30, 0)); shl.putalpha(sh)
        img.alpha_composite(shl, (0, 8 * k))
        img.paste(Image.new("RGBA", img.size, _rgba(fill)), (0, 0), m)
        ImageDraw.Draw(img).line(hexpts(S / 2, S / 2, R * 0.9 * k, 30) + [hexpts(S / 2, S / 2, R * 0.9 * k, 30)[0]],
                                 fill=(255, 255, 255, 90), width=3 * k)
        img = img.resize((S // k, S // k), Image.LANCZOS)
        if text:
            ts = multiline(text.split("\n"), size, fg)
            img.alpha_composite(ts, (img.width // 2 - ts.width // 2, img.height // 2 - ts.height // 2))
        return img

    def draw(self, frame, t):
        e = self.e
        t0 = e.get("t", 0)
        if t < t0:
            return
        q0 = clamp((t - t0) / 0.5)
        place(frame, self.center, *self.pos[0], q0, 0.6 + 0.4 * ease_out_back(q0))
        for i, c in enumerate(e["cells"]):
            x, y = self.pos[i + 1]
            ta = t0 + 0.2 + i * 0.08
            if t < ta:
                continue
            a = clamp((t - ta) / 0.3)
            tf = c["t"]
            if t < tf:
                place(frame, self.back, x, y, a)
            else:
                q = clamp((t - tf) / 0.5)
                if q < 0.5:
                    place(frame, scaled(self.back, max(0.02, 1 - q * 2), 1.0), x, y, a)
                else:
                    place(frame, scaled(self.fronts[i], max(0.02, (q - 0.5) * 2), 1.0), x, y, a)
        mt = e.get("merge_t")
        if mt and t > mt:
            q = clamp((t - mt) / 0.6)
            pulse = 0.5 + 0.5 * math.sin((t - mt) * 4)

            def fn(d, ox, oy, k):
                for (x, y) in self.pos:
                    d.polygon(hexpts((x - ox) * k, (y - oy) * k, (self.R + 8) * k, 30),
                              outline=(255, 255, 255, int(200 * q * pulse)), width=int(5 * k))
            xs = [p[0] for p in self.pos]; ys = [p[1] for p in self.pos]
            _overlay_draw(frame, (min(xs) - self.R - 20, min(ys) - self.R - 20, max(xs) + self.R + 20, max(ys) + self.R + 20), fn)


# ------------------------------------------------------------------ sieve
def row_sprite(cells, kind, w=460, h=76):
    img = sprite_box(w, h, 16, "#FFFFFF")
    d = ImageDraw.Draw(img)
    m = (img.width - w) / 2
    top = (img.height - h) / 2 - 5
    n = len(cells)
    cw = w / n
    for i, c in enumerate(cells):
        cx = m + w - (i + 0.5) * cw
        cy = top + h / 2
        if c == "":
            d.rounded_rectangle([cx - cw * 0.35, cy - 16, cx + cw * 0.35, cy + 16], radius=8, outline=rgb("#E8457E"), width=3)
            continue
        col = C["ink"]
        if kind == "out" and i == n - 1:
            col = "#E8457E"
        ts = text_sprite(c, 32, col, "latin")
        img.alpha_composite(ts, (int(cx - ts.width / 2), int(cy - ts.height / 2)))
    if kind == "dup":
        b = sprite_pill("×2", 22, "#FFFFFF", "#F28C28", None, None, fname="latin", padx=10)
        img.alpha_composite(b, (int(m - 10), int(top - 18)))
    return img


class DynSieve:
    def __init__(self, e):
        self.e = e
        self.rows = [(r, row_sprite(r["cells"], r["kind"])) for r in e["rows"]]
        self.tags = {k: sprite_pill(v, 28, "#FFFFFF", c, None, None, padx=16)
                     for k, (v, c) in e["tags"].items()}

    def draw(self, frame, t):
        e = self.e
        gx, gy = e["gate_x"], e["y"]
        xin, xout = e.get("x_in", 1250), e.get("x_out", 270)
        top_y = e.get("table_top", gy - 360)
        lh = e.get("row_h", 74)
        clean_k = 0
        drop_k = 0
        for r, spr in self.rows:
            tr = r["t"]
            if t < tr:
                continue
            u1 = smooth((t - tr) / 0.6)                  # slide in to the gate
            x = xin + (gx - xin) * u1
            y = gy
            a = 1.0
            ok = r["kind"] == "ok"
            if t > tr + 0.75:
                u2 = smooth((t - tr - 0.75) / 0.7)
                if ok:
                    tx, ty = xout, top_y + clean_k * lh
                    x, y = gx + (tx - gx) * u2, gy + (ty - gy) * u2
                else:
                    tx, ty = gx + 40 + drop_k * 10, gy + 420 + drop_k * 16
                    x, y = gx + (tx - gx) * u2, gy + (ty - gy) * u2 * u2
                    a = 1 - u2
            sc = 0.82 if (ok and t > tr + 0.75) else 1.0
            place(frame, spr, x, y, a, sc)
            if not ok and tr + 0.55 < t < tr + 1.9:
                q = clamp((t - tr - 0.55) / 0.25) * (1 - clamp((t - tr - 1.6) / 0.3))
                place(frame, self.tags[r["kind"]], gx, gy - 74 - 30 * clamp((t - tr - 0.55) / 1.2), q)
            if ok:
                clean_k += 1
            else:
                drop_k += 1
        # the gate: a hexagonal ring the rows pass through
        flash = 0.0
        for r, _ in self.rows:
            dt = t - r["t"] - 0.55
            if 0 < dt < 0.35:
                flash = max(flash, 1 - dt / 0.35) * (1 if r["kind"] != "ok" else 0.6)
        a = clamp((t - e.get("t", 0)) / 0.4)

        def fn(d, ox, oy, k):
            X, Y = (gx - ox) * k, (gy - oy) * k
            col = (255, 255, 255, int(255 * a))
            d.polygon(hexpts(X, Y, 160 * k, 0), outline=col, width=int(10 * k))
            d.polygon(hexpts(X, Y, 132 * k, 0), outline=rgb(C["gold"])[:3] + (int(255 * a),), width=int(4 * k))
            if flash > 0:
                d.polygon(hexpts(X, Y, 160 * k, 0), fill=(143, 184, 255, int(120 * flash)))
        _overlay_draw(frame, (gx - 180, gy - 180, gx + 180, gy + 180), fn)


NEW = {"crowd": DynCrowd, "gauge": DynGauge, "puzzle": DynPuzzle, "tokens": DynTokens, "sortbars": DynSortBars,
       "tree": DynTree, "radar": DynRadar, "keylock": DynKeyLock, "honey": DynHoney, "sieve": DynSieve}


def render(spec_path, out_path):
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    brands.apply(spec.get("brand", "manhajiya"))
    reel.DYNAMIC.update(NEW)
    reel.render(spec_path, out_path)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
