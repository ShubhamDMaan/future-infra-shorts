"""CINEMA style: full animated vector scenes (pycairo), anti-aliased, glowing light, moving particles,
shaded 3D-ish objects and kinetic type. Selected when lines.json line 1 has "style": "cinema".

Scene types (plus the usual say/cap):
  sun:      {"head": "...", "kicker": "..."}            glowing star whose light collapses into a fusion ring
  torus:    {"value": 150000000, "unit": "°C", "label": "...", "sub": "..."}   tokamak ring with orbiting plasma
  flow:     {"left": {"value": 50, "label": "MW in"}, "right": {"value": 500, "label": "MW out"}, "head": "..."}
  scale:    {"head": "...", "kicker": "...", "measure": "~29 m", "tag": "...", "flag": "india"}  giant vessel
            assembling ring by ring next to a tiny human for scale
  timeline: {"head": "...", "items": [{"year": "2006", "label": "..."}], "hi": 2}
  earth:    {"head": "...", "kicker": "..."}            planet turning, ocean shimmer, cities lighting up
  cta:      {}                                          follow card
  furnace:  {"phase": "coal"|"swap"|"h2", "head": "...", "kicker": "..."}  steel furnace; smoke vs hydrogen vapour
  gauge:    {"value": 95, "max": 100, "unit": "%", "label": "...", "sub": "...", "col": "cyan", "decimals": 0}
            big number in a glowing arc gauge (generic counter for any topic)
  drill:    {"phase": "drill"|"loop", "head": "...", "kicker": "...", "depth": "label"}  geothermal cross-section:
            well drills down and sideways through hot rock; "loop" shows water in, steam up, turbine spinning
  capture:  {"phase": "emit"|"capture"|"store", "head": "...", "kicker": "..."}  cement kiln: CO2 from fire + rock;
            half bent into a capture tower; shipped and pumped under the seabed (added 2026-12-09)
  tower:    {"phase": "frozen"|"climb"|"full", "built": 0.27, "from": 0.27, "head": "...", "floor_lab": "FLOOR 63",
            "ref_lab": "...", "ref_h": 0.828}  supertall skyscraper vs a reference tower against a 1 km line (added 2026-12-11)
Any scene: "kicker" (small caps label), "head" (big headline; words wrapped in *stars* are amber).
pip install pycairo
"""
import math, os, random, re
import numpy as np
import cairo
from PIL import Image

W, H, FPS = 1080, 1920, 30
PAD = 0.35
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Montserrat"

BG0 = (0.016, 0.027, 0.07)
BG1 = (0.05, 0.08, 0.17)
WHITE = (0.96, 0.97, 1.0)
MUTED = (0.62, 0.68, 0.8)
CYAN = (0.33, 0.85, 1.0)
AMBER = (1.0, 0.72, 0.2)
PINK = (1.0, 0.36, 0.72)
VIOLET = (0.6, 0.42, 1.0)
STEEL = (0.62, 0.68, 0.76)
SAFFRON = (1.0, 0.6, 0.2)
GREEN = (0.07, 0.53, 0.03)

LOGO = None
rng = random.Random(7)
STARS = [(rng.random() * W, rng.random() * H, rng.random() * 1.8 + 0.4, rng.random() * 6.28, rng.random())
         for _ in range(260)]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ---------- primitives ----------
def background(c, t, tint=(0.0, 0.0, 0.0)):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *[BG0[i] + tint[i] * 0.3 for i in range(3)])
    g.add_color_stop_rgb(1, *[BG1[i] + tint[i] for i in range(3)])
    c.set_source(g); c.paint()
    for x, y, r, ph, depth in STARS:
        a = 0.35 + 0.45 * (0.5 + 0.5 * math.sin(t * 2.2 + ph))
        yy = (y + t * 6 * depth) % H
        c.set_source_rgba(1, 1, 1, a * (0.4 + 0.6 * depth))
        c.arc(x, yy, r, 0, 6.283); c.fill()

def glow(c, x, y, r, col, a=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(0.35, *col, a * 0.35)
    g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 6.283); c.fill()

def text(c, s, x, y, size, col=WHITE, a=1.0, weight=cairo.FONT_WEIGHT_BOLD, align="c", spacing=0):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    w = c.text_extents(s).x_advance + spacing * max(0, len(s) - 1)
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    if spacing:
        for ch in s:
            c.move_to(x0, y); c.set_source_rgba(*col, a); c.show_text(ch)
            x0 += c.text_extents(ch).x_advance + spacing
    else:
        c.move_to(x0, y); c.set_source_rgba(*col, a); c.show_text(s)
    c.new_path()
    return w

def wrap(c, words, size, maxw):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    lines, cur = [], []
    for w in words:
        test = " ".join(x[0] for x in cur + [w])
        if cur and c.text_extents(test).x_advance > maxw:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur: lines.append(cur)
    return lines

def headline(c, s, y, t, size=96, maxw=940):
    """Kinetic headline: each word rises + fades in; *word* = amber."""
    words = [(w.replace("*", ""), "*" in w) for w in s.split()]
    while True:
        lines = wrap(c, words, size, maxw)
        if len(lines) <= 3 or size < 60: break
        size -= 6
    lh = size * 1.12
    y0 = y - (len(lines) - 1) * lh / 2
    k = 0
    for li, ln in enumerate(lines):
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        full = " ".join(w for w, _ in ln)
        x = W / 2 - c.text_extents(full).x_advance / 2
        for w, hi in ln:
            p = ease((t - 0.07 * k) / 0.45)
            c.save()
            c.move_to(x, y0 + li * lh + (1 - p) * 40)
            c.set_source_rgba(*(AMBER if hi else WHITE), p)
            c.show_text(w); c.new_path()
            c.restore()
            x += c.text_extents(w + " ").x_advance
            k += 1

def kicker(c, s, y, t):
    p = ease(t / 0.4)
    w = text(c, s.upper(), W / 2, y, 34, CYAN, p, spacing=4)
    c.set_source_rgba(*CYAN, p * 0.8); c.set_line_width(3)
    c.move_to(W / 2 - w / 2 * p, y + 18); c.line_to(W / 2 + w / 2 * p, y + 18); c.stroke()

def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def caption(c, cap, t, dur):
    """Bottom caption card; the word being spoken is lifted in amber."""
    words = cap.split()
    size = 50
    lines = wrap(c, [(w, False) for w in words], size, 900)
    while len(lines) > 3 and size > 38:
        size -= 4; lines = wrap(c, [(w, False) for w in words], size, 900)
    lh = size * 1.25
    speak = max(0.1, dur - PAD)
    cur = int(clamp(t / speak, 0, 0.999) * len(words))
    y0 = 1500 - (len(lines) - 1) * lh / 2
    bh = len(lines) * lh + 50
    c.set_source_rgba(0.02, 0.03, 0.08, 0.55); rounded(c, 60, y0 - size - 22, W - 120, bh, 28); c.fill()
    k = 0
    for li, ln in enumerate(lines):
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        full = " ".join(w for w, _ in ln)
        x = W / 2 - c.text_extents(full).x_advance / 2
        for w, _ in ln:
            c.move_to(x, y0 + li * lh)
            c.set_source_rgba(*(AMBER if k == cur else WHITE), 1.0 if k <= cur else 0.75)
            c.show_text(w); c.new_path()
            x += c.text_extents(w + " ").x_advance
            k += 1

def chrome(c, g, total):
    c.set_source_rgba(*CYAN, 0.9); c.rectangle(0, 0, W * clamp(g / total), 8); c.fill()
    text(c, "FUTURE INFRASTRUCTURE", 70, 112, 30, WHITE, 0.9, align="l", spacing=2)
    glow(c, 50, 102, 18, CYAN, 0.9)

def count(v, t, dur=1.2):
    return v * ease(t / dur)

def fmt(v):
    return f"{v:,.0f}"

# ---------- scenes ----------
def sc_sun(c, p, t, dur):
    cx, cy = W / 2, 820
    m = ease((t - dur * 0.55) / (dur * 0.4))        # morph star -> ring
    r = 230 * (1 - 0.15 * m)
    for i in range(3):
        glow(c, cx, cy, r * (2.6 - i * 0.5) * (1 + 0.04 * math.sin(t * 3 + i)), (1.0, 0.55 + 0.1 * i, 0.15), 0.55 * (1 - 0.5 * m))
    c.save(); c.translate(cx, cy)
    for k in range(48):                              # corona rays
        a = k / 48 * 6.283 + t * 0.15
        L = r * (1.25 + 0.25 * math.sin(t * 4 + k * 1.7))
        c.set_source_rgba(1, 0.75, 0.3, 0.25 * (1 - m)); c.set_line_width(5)
        c.move_to(math.cos(a) * r * 0.95, math.sin(a) * r * 0.95); c.line_to(math.cos(a) * L, math.sin(a) * L); c.stroke()
    c.restore()
    g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r)
    g.add_color_stop_rgba(0, 1, 0.98, 0.85, 1 - m)
    g.add_color_stop_rgba(0.6, 1, 0.7, 0.2, 1 - m)
    g.add_color_stop_rgba(1, 0.95, 0.35, 0.1, 1 - m)
    c.set_source(g); c.arc(cx, cy, r, 0, 6.283); c.fill()
    if m > 0:
        draw_ring(c, cx, cy, 330 * (0.6 + 0.4 * m), 110 * (0.6 + 0.4 * m), t, m)
    if p.get("kicker"): kicker(c, p["kicker"], 300, t)
    headline(c, p.get("head", ""), 1200, t - 0.1, 104)

def draw_ring(c, cx, cy, rx, ry, t, a=1.0, n=90):
    """Tokamak: steel ring (back), orbiting plasma (depth-sorted), steel ring (front, translucent)."""
    c.new_path()
    def ell(lw, col, alpha, a0, a1):
        c.new_path(); c.save(); c.translate(cx, cy); c.scale(1, ry / rx)
        c.set_line_width(lw); c.set_source_rgba(*col, alpha)
        c.arc(0, 0, rx, a0, a1); c.restore(); c.stroke()
    ell(120, (0.18, 0.22, 0.3), a, math.pi, 2 * math.pi)       # back body
    ell(6, STEEL, 0.6 * a, math.pi, 2 * math.pi)
    glow(c, cx, cy, rx * 1.2, PINK, 0.35 * a)
    pts = []
    for i in range(n):
        ang = i / n * 6.283 + t * 2.4 + 0.3 * math.sin(i * 7.1)
        wob = 26 * math.sin(i * 3.7 + t * 5)
        x = cx + math.cos(ang) * (rx + wob * 0.6)
        y = cy + math.sin(ang) * (ry + wob * 0.25) + 14 * math.sin(i * 1.3 + t * 3)
        pts.append((math.sin(ang), x, y, i))
    for depth, x, y, i in sorted(pts):
        s = 0.6 + 0.5 * (depth + 1) / 2
        col = PINK if i % 3 else VIOLET
        glow(c, x, y, 26 * s, col, 0.55 * a)
        c.set_source_rgba(1, 0.92, 0.98, 0.9 * a); c.arc(x, y, 3.2 * s, 0, 6.283); c.fill()
    ell(120, (0.25, 0.3, 0.4), 0.42 * a, 0, math.pi)            # front body (see-through)
    ell(5, (0.85, 0.9, 1.0), 0.75 * a, 0.15, math.pi - 0.15)
    for k in range(10):                                         # magnet coils on the front half
        ang = 0.3 + k / 9 * (math.pi - 0.6)
        x, y = cx + math.cos(ang) * rx, cy + math.sin(ang) * ry
        c.save(); c.translate(x, y); c.scale(0.45, 1)
        c.new_path(); c.set_source_rgba(0.85, 0.55, 0.25, 0.32 * a); c.set_line_width(8)
        c.arc(0, 0, 74, 0, 6.283); c.stroke(); c.restore()

def sc_torus(c, p, t, dur):
    draw_ring(c, W / 2, 900, 380, 130, t)
    if p.get("label"): kicker(c, p["label"], 300, t)
    v = count(p["value"], t, 1.6)
    s = fmt(v)
    size = 118 if len(s) < 10 else 100
    text(c, s, W / 2, 480, size, WHITE, ease(t / 0.3), cairo.FONT_WEIGHT_BOLD)
    text(c, p.get("unit", ""), W / 2, 570, 64, AMBER, ease(t / 0.3))
    if p.get("sub"):
        a = ease((t - 1.4) / 0.5)
        w = text(c, p["sub"], W / 2, 1180, 54, AMBER, a)
        glow(c, W / 2, 1165, w * 0.5, AMBER, 0.12 * a)

def sc_flow(c, p, t, dur):
    if p.get("kicker"): kicker(c, p["kicker"], 260, t)
    headline(c, p.get("head", ""), 440, t, 84)
    cx, cy = W / 2, 860
    draw_ring(c, cx, cy, 150, 52, t, 1.0, 40)
    L, R = p["left"], p["right"]
    for side, d, col, val, lab, n, spd in ((-1, L, CYAN, L["value"], L["label"], 12, 1.0),
                                            (1, R, AMBER, R["value"], R["label"], 60, 1.6)):
        a = ease((t - (0 if side < 0 else 1.0)) / 0.5)
        if a <= 0: continue
        for i in range(n):                                     # energy particles
            u = (i / n + t * 0.35 * spd) % 1
            if side < 0:
                x = 110 + u * (cx - 190 - 110); y = cy + math.sin(u * 9 + i) * 10
            else:
                x = cx + 190 + u * (W - 110 - cx - 190); y = cy + math.sin(u * 7 + i) * (14 + 40 * u) * (i % 3 - 1)
            glow(c, x, y, 16 if side < 0 else 22, col, 0.7 * a)
        bx = 200 if side < 0 else W - 200
        v = count(val, t - (0 if side < 0 else 1.0), 1.0)
        text(c, fmt(v), bx, 1090, 120 if side > 0 else 96, col, a)
        text(c, lab.upper(), bx, 1150, 36, WHITE, a, spacing=3)
    if p.get("sub"):
        a = ease((t - 2.0) / 0.5)
        text(c, p["sub"], W / 2, 1260, 58, WHITE, a)

def flag_india(c, x, y, w, a):
    h = w * 2 / 3
    for i, col in enumerate((SAFFRON, (1, 1, 1), GREEN)):
        c.set_source_rgba(*col, a); c.rectangle(x, y + i * h / 3, w, h / 3); c.fill()
    c.set_source_rgba(0.0, 0.0, 0.5, a); c.set_line_width(2)
    c.arc(x + w / 2, y + h / 2, h / 7, 0, 6.283); c.stroke()

def sc_scale(c, p, t, dur):
    if p.get("kicker"): kicker(c, p["kicker"], 250, t)
    headline(c, p.get("head", ""), 440, t, 76)
    cx, base, rw, hh = W / 2 + 40, 1150, 280, 480
    ry = 70
    # floor glow
    glow(c, cx, base, 520, CYAN, 0.12)
    rings = 7
    built = clamp(t / (dur * 0.55)) * rings
    for k in range(rings):
        prog = clamp(built - k)
        if prog <= 0: break
        y1 = base - (k + 1) * hh / rings
        drop = (1 - ease(prog)) * 180
        y = y1 - drop
        seg = hh / rings
        g = cairo.LinearGradient(cx - rw, 0, cx + rw, 0)
        g.add_color_stop_rgb(0, 0.28, 0.32, 0.4); g.add_color_stop_rgb(0.35, 0.86, 0.9, 0.96)
        g.add_color_stop_rgb(0.55, 0.6, 0.66, 0.75); g.add_color_stop_rgb(1, 0.22, 0.26, 0.33)
        c.save(); c.set_source(g)
        c.move_to(cx - rw, y); c.line_to(cx - rw, y + seg)
        c.save(); c.translate(cx, y + seg); c.scale(1, ry / rw); c.arc_negative(-0, 0, rw, math.pi, 0); c.restore()
        c.line_to(cx + rw, y)
        c.save(); c.translate(cx, y); c.scale(1, ry / rw); c.arc(0, 0, rw, 0, math.pi); c.restore()
        c.close_path(); c.fill_preserve()
        c.set_source_rgba(0.1, 0.12, 0.16, 0.5 * ease(prog)); c.set_line_width(2); c.stroke(); c.restore()
        for j in range(9):                                     # ribs
            ang = 0.2 + j / 8 * (math.pi - 0.4)
            x = cx + math.cos(ang) * rw
            c.set_source_rgba(0.12, 0.14, 0.2, 0.35); c.set_line_width(4)
            c.move_to(x, y + math.sin(ang) * ry); c.line_to(x, y + seg + math.sin(ang) * ry); c.stroke()
    if built >= rings - 0.01:                                  # lid + inner glow
        top = base - hh
        c.save(); c.translate(cx, top); c.scale(1, ry / rw)
        g = cairo.RadialGradient(0, 0, 10, 0, 0, rw)
        g.add_color_stop_rgb(0, 0.95, 0.97, 1); g.add_color_stop_rgb(1, 0.5, 0.56, 0.66)
        c.set_source(g); c.arc(0, 0, rw, 0, 6.283); c.fill(); c.restore()
    # tiny human for scale
    hx, hy = cx - rw - 70, base + ry * 0.3
    hs = 1.0
    c.set_source_rgba(*WHITE, 0.95)
    c.arc(hx, hy - 34 * hs, 6 * hs, 0, 6.283); c.fill()
    c.set_line_width(5 * hs); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(hx, hy - 27 * hs); c.line_to(hx, hy - 10 * hs); c.stroke()
    c.move_to(hx, hy - 10 * hs); c.line_to(hx - 6 * hs, hy); c.stroke()
    c.move_to(hx, hy - 10 * hs); c.line_to(hx + 6 * hs, hy); c.stroke()
    c.move_to(hx - 8 * hs, hy - 22 * hs); c.line_to(hx + 8 * hs, hy - 22 * hs); c.stroke()
    text(c, "you", hx, hy + 40, 28, MUTED, 1.0, cairo.FONT_WEIGHT_NORMAL)
    a = ease((t - 1.0) / 0.5)
    if p.get("measure") and a > 0:                            # measurement line
        mx = cx + rw + 60
        c.set_source_rgba(*AMBER, a); c.set_line_width(4)
        c.move_to(mx, base); c.line_to(mx, base - hh * a); c.stroke()
        for yy in (base, base - hh * a):
            c.move_to(mx - 16, yy); c.line_to(mx + 16, yy); c.stroke()
        c.save(); c.translate(mx + 44, base - hh / 2); c.rotate(-math.pi / 2)
        text(c, p["measure"], 0, 0, 46, AMBER, a); c.restore()
    a2 = ease((t - 1.6) / 0.5)
    if p.get("tag") and a2 > 0:
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
        tw = c.text_extents(p["tag"]).x_advance
        fw = 66 if p.get("flag") == "india" else 0
        bx = W / 2 - (tw + fw + 70) / 2
        c.set_source_rgba(0.02, 0.04, 0.1, 0.8 * a2); rounded(c, bx, 1262, tw + fw + 70, 84, 42); c.fill()
        c.set_source_rgba(*AMBER, a2); c.set_line_width(3); rounded(c, bx, 1262, tw + fw + 70, 84, 42); c.stroke()
        if fw: flag_india(c, bx + 30, 1282, 54, a2)
        text(c, p["tag"], bx + 35 + fw, 1320, 44, WHITE, a2, align="l")

def sc_timeline(c, p, t, dur):
    if p.get("kicker"): kicker(c, p["kicker"], 260, t)
    headline(c, p.get("head", ""), 420, t, 84)
    items = p["items"]; n = len(items)
    y = 880; x0, x1 = 140, W - 140
    prog = ease(t / (dur * 0.6))
    c.set_source_rgba(*MUTED, 0.35); c.set_line_width(6); c.move_to(x0, y); c.line_to(x1, y); c.stroke()
    c.set_source_rgba(*CYAN, 1); c.move_to(x0, y); c.line_to(x0 + (x1 - x0) * prog, y); c.stroke()
    for i, it in enumerate(items):
        fx = i / (n - 1)
        x = x0 + (x1 - x0) * fx
        on = prog >= fx - 0.001
        hi = i == p.get("hi", n - 1)
        col = AMBER if hi else CYAN
        if on:
            glow(c, x, y, 70 if hi else 44, col, 0.8)
            ap = ease((t - fx * dur * 0.6) / 0.4)
            c.set_source_rgba(*col, 1); c.arc(x, y, 16 if hi else 11, 0, 6.283); c.fill()
            up = i % 2 == 0
            text(c, it["year"], x, y - 70 if up else y + 110, 64 if hi else 52, col, ap)
            for li, part in enumerate(it["label"].split("|")):
                text(c, part, x, (y - 140 if up else y + 165) - (0 if not up else 46 * (len(it['label'].split('|')) - 1 - li)) + (0 if up else 46 * li),
                     34, WHITE, ap, cairo.FONT_WEIGHT_NORMAL)
        else:
            c.set_source_rgba(*MUTED, 0.6); c.arc(x, y, 9, 0, 6.283); c.fill()

def sc_earth(c, p, t, dur):
    cx, cy, R = W / 2, 980, 360
    glow(c, cx, cy, R * 1.35, CYAN, 0.35)
    g = cairo.RadialGradient(cx - R * 0.35, cy - R * 0.35, R * 0.1, cx, cy, R)
    g.add_color_stop_rgb(0, 0.25, 0.6, 0.95); g.add_color_stop_rgb(0.7, 0.05, 0.25, 0.55); g.add_color_stop_rgb(1, 0.02, 0.08, 0.2)
    c.set_source(g); c.arc(cx, cy, R, 0, 6.283); c.fill()
    c.save(); c.arc(cx, cy, R, 0, 6.283); c.clip()
    rot = t * 40
    lr = random.Random(3)
    for k in range(14):                                         # continents (soft blobs drifting)
        bx = (lr.random() * 2 * R + rot) % (2.6 * R) - 1.3 * R + cx
        by = cy + (lr.random() - 0.5) * 1.5 * R
        rr = 50 + lr.random() * 90
        c.set_source_rgba(0.16, 0.45, 0.32, 0.85)
        c.save(); c.translate(bx, by); c.scale(1.4, 0.8); c.arc(0, 0, rr, 0, 6.283); c.restore(); c.fill()
    night = ease((t - 0.4) / 1.5)                               # night side + city lights
    ng = cairo.LinearGradient(cx - R, 0, cx + R, 0)
    ng.add_color_stop_rgba(0, 0, 0, 0.05, 0); ng.add_color_stop_rgba(0.55, 0, 0, 0.05, 0.5 * night); ng.add_color_stop_rgba(1, 0, 0, 0.05, 0.85 * night)
    c.set_source(ng); c.paint()
    for k in range(70):
        x = cx + R * (0.1 + lr.random() * 0.9); y = cy + (lr.random() - 0.5) * 1.6 * R
        tw = clamp(night * 1.5 - lr.random())
        if tw > 0: glow(c, x, y, 14, AMBER, 0.9 * tw)
    for k in range(6):                                          # ocean shimmer lines
        yy = cy + (k - 2.5) * 90 + 10 * math.sin(t * 2 + k)
        c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(3)
        c.move_to(cx - R, yy)
        for xx in range(0, 2 * R, 40):
            c.line_to(cx - R + xx, yy + 8 * math.sin(xx / 40 + t * 3 + k))
        c.stroke()
    c.restore()
    if p.get("kicker"): kicker(c, p["kicker"], 300, t)
    headline(c, p.get("head", ""), 470, t, 92)

def sc_cta(c, p, t, dur):
    cx, cy = W / 2, 900
    for i in range(3):
        r = 170 + ((t * 120 + i * 90) % 270)
        c.set_source_rgba(*CYAN, 0.5 * (1 - (r - 170) / 270)); c.set_line_width(4)
        c.arc(cx, cy, r, 0, 6.283); c.stroke()
    glow(c, cx, cy, 260, CYAN, 0.35)
    if LOGO is not None:
        lw, lh = LOGO.get_width(), LOGO.get_height()
        c.set_source_surface(LOGO, cx - lw / 2, cy - lh / 2); c.paint()
    headline(c, "Follow *Future* *Infrastructure*", 450, t, 92)
    a = ease((t - 0.6) / 0.5)
    text(c, "for more such future concepts", W / 2, 1220, 52, MUTED, a, cairo.FONT_WEIGHT_NORMAL)
    pb = back((t - 0.9) / 0.5)
    if pb > 0:
        c.save(); c.translate(W / 2, 1320); c.scale(pb, pb)
        c.set_source_rgb(0.92, 0.2, 0.2); rounded(c, -190, -52, 380, 104, 52); c.fill()
        text(c, "SUBSCRIBE", 0, 18, 46, (1, 1, 1), 1.0, spacing=2)
        c.restore()

def sc_furnace(c, p, t, dur):
    """Steel furnace. phase: 'coal' (grey CO2 smoke), 'swap' (coal -> hydrogen mid-scene), 'h2' (cyan, water vapour)."""
    ph = p.get("phase", "swap")
    m = {"coal": 0.0, "h2": 1.0}.get(ph, ease((t - dur * 0.35) / 0.9))
    cx, base = W / 2, 1180
    # shaft (trapezoid tower) with heat gradient
    g = cairo.LinearGradient(cx - 200, 0, cx + 200, 0)
    g.add_color_stop_rgb(0, 0.12, 0.14, 0.2); g.add_color_stop_rgb(0.5, 0.3, 0.33, 0.42); g.add_color_stop_rgb(1, 0.1, 0.12, 0.18)
    c.set_source(g)
    c.move_to(cx - 210, base); c.line_to(cx - 130, 640); c.line_to(cx + 130, 640); c.line_to(cx + 210, base); c.close_path(); c.fill()
    c.set_source_rgb(0.2, 0.22, 0.3); c.rectangle(cx - 60, 470, 120, 175); c.fill()      # chimney
    for k in range(5):                                                                   # rivet bands
        y = 700 + k * 95
        c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(4)
        c.move_to(cx - 140 - k * 15, y); c.line_to(cx + 140 + k * 15, y); c.stroke()
    # molten core window
    hot = (1.0, 0.45 + 0.25 * m, 0.1 + 0.1 * m)
    glow(c, cx, 1000, 190 + 12 * math.sin(t * 6), hot, 0.75)
    c.set_source_rgba(1, 0.85, 0.45, 0.95); rounded(c, cx - 70, 950, 140, 100, 20); c.fill()
    # molten steel pour + ladle
    pour = 0.5 + 0.5 * math.sin(t * 8)
    c.set_source_rgba(1, 0.6, 0.15, 0.9); c.set_line_width(14 + 4 * pour)
    c.move_to(cx + 70, 1050); c.curve_to(cx + 170, 1070, cx + 230, 1110, cx + 250, 1190); c.stroke()
    glow(c, cx + 270, 1210, 90, (1, 0.5, 0.1), 0.6)
    c.set_source_rgb(0.25, 0.27, 0.34); c.move_to(cx + 180, 1190); c.line_to(cx + 360, 1190)
    c.line_to(cx + 330, 1260); c.line_to(cx + 210, 1260); c.close_path(); c.fill()
    # exhaust: smoke (coal) crossfades into vapour + droplets (hydrogen)
    for i in range(26):
        u = (i / 26 + t * 0.22) % 1
        x = cx + math.sin(u * 7 + i) * (20 + 140 * u) + 60 * u
        y = 460 - u * 330
        r = 30 + 90 * u
        if m < 1:
            c.set_source_rgba(0.42, 0.42, 0.45, 0.55 * (1 - u) * (1 - m)); c.arc(x, y, r, 0, 6.283); c.fill()
        if m > 0:
            glow(c, x, y, r * 0.8, CYAN, 0.55 * (1 - u) * m)
    # input label (left) and output label (right)
    a = ease(t / 0.4)
    lab_in = p.get("in_a", "COAL") if m < 0.5 else p.get("in_b", "HYDROGEN")
    lab_out = p.get("out_a", "CO₂") if m < 0.5 else p.get("out_b", "WATER")
    col = STEEL if m < 0.5 else CYAN
    flick = abs(m - 0.5) * 2 if 0 < m < 1 else 1
    text(c, "IN", 150, 820, 30, MUTED, a, spacing=3)
    text(c, lab_in, 150, 880, 52, col, a * flick)
    text(c, "OUT", W - 150, 300, 30, MUTED, a, spacing=3)
    text(c, lab_out, W - 150, 360, 60, (0.75, 0.75, 0.78) if m < 0.5 else CYAN, a * flick)
    if p.get("kicker"): kicker(c, p["kicker"], 250, t)
    if p.get("head"): headline(c, p["head"], 1320 if p.get("head_low") else 1320, t, 88)

def sc_gauge(c, p, t, dur):
    """Big kinetic number inside a glowing arc gauge. value, unit, label, sub, max (default 100), col ('amber'|'cyan'|'pink')."""
    col = {"cyan": CYAN, "pink": PINK, "amber": AMBER}.get(p.get("col", "amber"), AMBER)
    cx, cy, R = W / 2, 860, 330
    frac = clamp(p["value"] / p.get("max", 100)) * ease(t / 1.4)
    c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(1, 1, 1, 0.08); c.arc(cx, cy, R, math.pi * 0.75, math.pi * 2.25); c.stroke()
    a0, a1 = math.pi * 0.75, math.pi * 0.75 + math.pi * 1.5 * frac
    if frac > 0.002:
        for w_, al in ((90, 0.12), (66, 0.25), (46, 1.0)):
            c.set_line_width(w_); c.set_source_rgba(*col, al); c.arc(cx, cy, R, a0, a1); c.stroke()
        glow(c, cx + R * math.cos(a1), cy + R * math.sin(a1), 70, col, 0.9)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    for k in range(13):                                          # ticks
        ang = math.pi * 0.75 + math.pi * 1.5 * k / 12
        c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(4)
        c.move_to(cx + (R - 70) * math.cos(ang), cy + (R - 70) * math.sin(ang))
        c.line_to(cx + (R - 50) * math.cos(ang), cy + (R - 50) * math.sin(ang)); c.stroke()
    v = count(p["value"], t, 1.4)
    s = (p.get("prefix", "") + (f"{v:,.{p.get('decimals', 0)}f}"))
    text(c, s, cx, cy + 50, 190 if len(s) < 4 else 150, WHITE, ease(t / 0.3))
    text(c, p.get("unit", ""), cx, cy + 140, 60, col, ease(t / 0.3))
    if p.get("label"): kicker(c, p["label"], 300, t)
    if p.get("sub"):
        a = ease((t - 1.2) / 0.5)
        text(c, p["sub"], W / 2, 1290, 52, WHITE, a)

def sc_drill(c, p, t, dur):
    """Geothermal cross-section: strata, a well that drills down then turns sideways through glowing hot rock,
    cold water pumped in (cyan) and steam rising back (white/amber) to a surface turbine.
    p: head, kicker, depth ("~2.5 km" label, optional), phase "drill" (animate drilling) | "loop" (show flow)."""
    loop = p.get("phase", "drill") == "loop"
    top, bot = 760, 1560
    layers = [(0.20, 0.17, 0.14), (0.26, 0.20, 0.15), (0.31, 0.21, 0.14), (0.42, 0.18, 0.10), (0.62, 0.20, 0.06)]
    lh = (bot - top) / len(layers)
    for i, col in enumerate(layers):
        y = top + i * lh
        c.set_source_rgb(*col); c.move_to(0, y)
        for x in range(0, W + 60, 60):
            c.line_to(x, y + 10 * math.sin(x / 140 + i * 1.7))
        c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    heat = 0.6 + 0.4 * math.sin(t * 2.4)
    glow(c, W / 2, bot - 60, 420, (1.0, 0.35, 0.05), 0.45 * heat)
    for k in range(18):                                          # heat shimmer specks in hot rock
        u = (k * 0.37 + t * 0.15) % 1
        glow(c, 80 + (k * 97) % (W - 160), bot - 30 - u * 220, 10, AMBER, 0.6 * (1 - u))
    c.set_source_rgb(0.12, 0.2, 0.12); c.rectangle(0, top - 14, W, 16); c.fill()      # grass line
    # surface plant: turbine hall + rig
    c.set_source_rgb(0.75, 0.78, 0.85); rounded(c, 120, top - 120, 220, 110, 10); c.fill()
    c.set_source_rgb(0.2, 0.22, 0.3); c.arc(230, top - 66, 34, 0, 6.283); c.fill()
    c.save(); c.translate(230, top - 66); c.rotate(t * (6 if loop else 2))
    c.set_source_rgb(0.9, 0.92, 1); c.set_line_width(6)
    for k in range(4):
        c.move_to(0, 0); c.line_to(30 * math.cos(k * 1.57), 30 * math.sin(k * 1.57)); c.stroke()
    c.restore()
    rx = 760
    c.set_source_rgb(0.85, 0.6, 0.2); c.set_line_width(7)
    c.move_to(rx - 50, top - 10); c.line_to(rx, top - 230); c.line_to(rx + 50, top - 10); c.stroke()
    c.move_to(rx - 30, top - 90); c.line_to(rx + 30, top - 90); c.stroke()
    # well path: down from rig, curve, horizontal through hot rock toward the left, back up near the plant
    path = [(rx, top)] + [(rx, top + 600 * u) for u in (0.5, 1.0)]
    turn_y = top + 600
    horiz = [(rx - 40 - 380 * u, turn_y + 40 * math.sin(u * 3.14)) for u in (0.25, 0.5, 0.75, 1.0)]
    pts = path + horiz
    prog = 1.0 if loop else ease(t / (dur * 0.7))
    segs = len(pts) - 1
    c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(0.85, 0.88, 0.95, 0.95)
    c.move_to(*pts[0]); last = pts[0]
    for i in range(segs):
        f = clamp(prog * segs - i)
        if f <= 0: break
        x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
        c.line_to(x, y); last = (x, y)
    c.stroke()
    glow(c, last[0], last[1], 60, AMBER, 0.9)
    if not loop:
        c.set_source_rgb(1, 0.85, 0.4); c.arc(last[0], last[1], 12 + 3 * math.sin(t * 30), 0, 6.283); c.fill()
    else:
        # producer well back up to the turbine
        c.set_source_rgba(1.0, 0.7, 0.3, 0.9); c.set_line_width(14)
        c.move_to(pts[-1][0], pts[-1][1]); c.curve_to(300, turn_y - 40, 240, top + 200, 240, top); c.stroke()
        for i in range(16):                                      # cold water down (cyan)
            u = (i / 16 + t * 0.35) % 1
            k = u * segs; j = min(int(k), segs - 1); f = k - j
            x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f; y = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
            glow(c, x, y, 18, CYAN, 0.9)
        for i in range(16):                                      # steam up (amber->white)
            u = (i / 16 + t * 0.45) % 1
            x0, y0 = pts[-1]
            bx = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * 300 + 3 * (1 - u) * u * u * 240 + u ** 3 * 240
            by = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * (turn_y - 40) + 3 * (1 - u) * u * u * (top + 200) + u ** 3 * top
            glow(c, bx, by, 20, AMBER if u < 0.6 else WHITE, 0.9)
        for i in range(10):                                      # steam plume over the plant
            u = (i / 10 + t * 0.3) % 1
            glow(c, 230 + math.sin(u * 6 + i) * 40, top - 140 - u * 260, 30 + 50 * u, WHITE, 0.35 * (1 - u))
        text(c, "WATER IN", rx + 120, top + 120, 34, CYAN, 1.0, spacing=2)
        text(c, "STEAM UP", 470, top + 300, 34, AMBER, 1.0, spacing=2)
    if p.get("depth"):
        a = ease((t - 0.8) / 0.5)
        text(c, p["depth"], W - 150, turn_y + 10, 50, AMBER, a)
    text(c, "HOT ROCK", 560, turn_y - 60, 40, (1, 0.8, 0.5), 0.9, spacing=4)
    if p.get("kicker"): kicker(c, p["kicker"], 250, t)
    headline(c, p.get("head", ""), 420, t, 92)

def sc_capture(c, p, t, dur):
    """Cement plant + carbon capture chain (added 2026-12-09). p: head, kicker, phase:
    'emit'    kiln breathes CO2 from the fire AND from the limestone (two coloured streams, all escaping)
    'capture' half the chimney stream bends into a glowing capture tower ("CAPTURED" vs "RELEASED")
    'store'   captured CO2 is liquefied, loaded on a ship and pumped into rock under the seabed.
    Optional labels: fire_lab, rock_lab, cap_lab, store_lab."""
    ph = p.get("phase", "emit")
    gy, sea_x, bed = 1060, 600, 1210
    a0 = ease(t / 0.4)
    # ground + sea + seabed rock
    c.set_source_rgb(0.1, 0.12, 0.16); c.rectangle(0, gy, sea_x, H - gy); c.fill()
    sg = cairo.LinearGradient(0, gy, 0, bed)
    sg.add_color_stop_rgb(0, 0.05, 0.2, 0.38); sg.add_color_stop_rgb(1, 0.02, 0.08, 0.18)
    c.set_source(sg); c.move_to(sea_x, gy)
    for x in range(sea_x, W + 40, 40):
        c.line_to(x, gy + 6 * math.sin(x / 50 + t * 3))
    c.line_to(W, bed); c.line_to(sea_x, bed); c.close_path(); c.fill()
    for i, col in enumerate([(0.22, 0.17, 0.13), (0.3, 0.22, 0.15), (0.24, 0.18, 0.14)]):
        y = bed + i * 45
        c.set_source_rgb(*col); c.move_to(sea_x - 40, y)
        for x in range(sea_x - 40, W + 60, 60):
            c.line_to(x, y + 8 * math.sin(x / 90 + i))
        c.line_to(W, 1340); c.line_to(sea_x - 40, 1340); c.close_path(); c.fill()
    # preheater tower + chimney
    tx = 210
    g = cairo.LinearGradient(tx - 80, 0, tx + 80, 0)
    g.add_color_stop_rgb(0, 0.16, 0.18, 0.24); g.add_color_stop_rgb(0.5, 0.34, 0.37, 0.46); g.add_color_stop_rgb(1, 0.14, 0.16, 0.22)
    c.set_source(g); c.rectangle(tx - 80, 720, 160, gy - 720); c.fill()
    for k in range(5):
        c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(3)
        c.move_to(tx - 80, 760 + k * 60); c.line_to(tx + 80, 760 + k * 60); c.stroke()
    c.set_source_rgb(0.22, 0.24, 0.32); c.rectangle(tx - 26, 600, 52, 125); c.fill()
    # rotating kiln (tilted cylinder) with flame
    c.save(); c.translate(400, 990); c.rotate(-0.1)
    kg = cairo.LinearGradient(0, -36, 0, 36)
    kg.add_color_stop_rgb(0, 0.45, 0.47, 0.55); kg.add_color_stop_rgb(0.5, 0.7, 0.72, 0.8); kg.add_color_stop_rgb(1, 0.3, 0.32, 0.4)
    c.set_source(kg); rounded(c, -190, -36, 380, 72, 30); c.fill()
    for k in range(7):
        xx = -170 + ((k * 55 + t * 60) % 380)
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(5); c.move_to(xx, -34); c.line_to(xx, 34); c.stroke()
    c.restore()
    fl = 0.6 + 0.4 * math.sin(t * 9)
    glow(c, 585, 975, 80 + 20 * fl, (1.0, 0.5, 0.1), 0.85)
    # limestone feed (pale rocks sliding into the top of the tower)
    for k in range(5):
        u = (k / 5 + t * 0.3) % 1
        c.set_source_rgba(0.88, 0.86, 0.78, 0.9 * a0); c.arc(tx - 170 + u * 90, 700 + u * 40, 13, 0, 6.283); c.fill()
    lab_a = ease((t - 0.3) / 0.5)
    text(c, p.get("rock_lab", "LIMESTONE"), tx - 40, 670 - 30, 30, (0.9, 0.88, 0.8), lab_a, spacing=2)
    # exhaust particles leaving the chimney
    cap = ph in ("capture", "store")
    capk = ease((t - 0.5) / 0.9) if ph == "capture" else (1.0 if cap else 0.0)
    ctx_, cty = 520, 700                      # capture tower
    for i in range(36):
        u = (i / 36 + t * 0.25) % 1
        rock = i % 2 == 0                      # alternate: from the rock (grey-white) / from the fire (orange)
        col = (0.82, 0.82, 0.86) if rock else (1.0, 0.55, 0.25)
        captured = cap and (i % 4 < 2) and capk > (i % 7) / 7
        if captured:                           # bend right into the capture tower
            x = tx + (ctx_ - tx) * ease(u * 1.4); y = 600 - 90 * math.sin(min(1, u * 1.4) * 3.14) + (cty - 600) * clamp(u * 1.4 - 0.6)
            glow(c, x, y, 18, CYAN, 0.85 * a0 * (1 - clamp(u * 1.4 - 0.95) * 20 if u * 1.4 > 0.95 else 1))
        else:
            x = tx + math.sin(u * 6 + i) * (15 + 90 * u) + 70 * u
            y = 590 - u * 170
            c.set_source_rgba(*col, 0.55 * (1 - u) * a0); c.arc(x, y, 16 + 40 * u, 0, 6.283); c.fill()
    if ph == "emit":
        text(c, p.get("fire_lab", "CO₂ FROM THE FIRE"), 760, 640, 40, (1.0, 0.6, 0.3), lab_a, spacing=2)
        text(c, p.get("rock_lab2", "CO₂ FROM THE ROCK"), 760, 720, 40, (0.85, 0.85, 0.9), ease((t - 0.9) / 0.5), spacing=2)
    if cap:
        ca = capk if ph == "capture" else 1.0
        c.set_source_rgba(0.75, 0.85, 0.95, 0.95 * ca); rounded(c, ctx_ - 45, cty - 10, 90, gy - cty + 10, 18); c.fill()
        glow(c, ctx_, cty + 120, 120, CYAN, 0.5 * ca * (0.8 + 0.2 * math.sin(t * 4)))
        for k in range(4):
            c.set_source_rgba(0.1, 0.5, 0.8, 0.6 * ca); c.rectangle(ctx_ - 30, cty + 40 + k * 80, 60, 10); c.fill()
        text(c, p.get("cap_lab", "CAPTURED"), ctx_ + 200, 640, 44, CYAN, ca, spacing=3)
    if ph == "store":
        sa = ease((t - 0.3) / 0.6)
        bob = 6 * math.sin(t * 2.5)
        sx = 820
        # pipe from capture tower to the quay
        c.set_source_rgba(*CYAN, 0.6 * sa); c.set_line_width(10)
        c.move_to(ctx_ + 45, gy - 40); c.line_to(sea_x + 20, gy - 40); c.stroke()
        # ship hull + tanks
        c.set_source_rgb(0.85, 0.3, 0.25); c.move_to(sx - 170, gy - 30 + bob); c.line_to(sx + 170, gy - 30 + bob)
        c.line_to(sx + 130, gy + 20 + bob); c.line_to(sx - 140, gy + 20 + bob); c.close_path(); c.fill()
        for k in range(3):
            c.set_source_rgb(0.9, 0.92, 0.96); c.arc(sx - 90 + k * 90, gy - 60 + bob, 38, math.pi, 0); c.fill()
        c.set_source_rgb(0.95, 0.95, 1); c.rectangle(sx + 120, gy - 110 + bob, 40, 80); c.fill()
        # injection well from the sea floor into the reservoir
        res_y = 1295
        glow(c, sx + 40, res_y, 150, CYAN, 0.35 * sa)
        c.set_source_rgba(0.85, 0.88, 0.95, 0.9 * sa); c.set_line_width(8)
        c.move_to(sx + 40, gy + 20 + bob); c.line_to(sx + 40, res_y); c.stroke()
        for i in range(14):
            u = (i / 14 + t * 0.5) % 1
            glow(c, sx + 40, gy + 20 + u * (res_y - gy - 20), 14, CYAN, 0.95 * sa)
        for i in range(30):                     # CO2 settling into pore space
            lr = (i * 0.618) % 1
            glow(c, sx - 110 + lr * 300, res_y - 25 + ((i * 37) % 50), 9, CYAN, 0.7 * sa * clamp(t * 0.8 - lr * 0.5))
        text(c, p.get("store_lab", "UNDER THE SEABED"), sx + 20, 1185, 32, CYAN, sa, spacing=3)
    if p.get("kicker"): kicker(c, p["kicker"], 185, t)
    headline(c, p.get("head", ""), 345, t, 80)

def sc_tower(c, p, t, dur):
    """Supertall skyscraper vs a reference tower, drawn to scale (added 2026-12-11). p: head, kicker, phase:
    'frozen' tower stuck at `built` (0-1 of its planned height), icy tint, idle crane, label `floor_lab`
    'climb'  tower grows from `from` to `built` with a working crane; reference tower appears beside it
    'full'   finished ghost-to-solid tower past the 1 km line, wind streaks at the top.
    Optional: ref_lab ("BURJ KHALIFA 828 m"), ref_h (fraction of the 1 km line), line_lab ("1 KILOMETRE")."""
    ph = p.get("phase", "climb")
    gy, top = 1270, 470                       # ground and the 1 km line
    km = gy - top
    a0 = ease(t / 0.4)
    # skyline + ground
    rng2 = random.Random(3)
    for k in range(26):
        bw = rng2.randint(40, 90); bh = rng2.randint(40, 190); bx = k * 44 - 20
        c.set_source_rgb(0.07, 0.09, 0.15); c.rectangle(bx, gy - bh, bw, bh); c.fill()
        for wy in range(gy - bh + 12, gy - 8, 22):
            if rng2.random() < 0.35:
                c.set_source_rgba(1.0, 0.8, 0.45, 0.5); c.rectangle(bx + 8 + rng2.randint(0, max(1, bw - 20)), wy, 6, 8); c.fill()
    c.set_source_rgb(0.04, 0.05, 0.09); c.rectangle(0, gy, W, H - gy); c.fill()
    # 1 km dashed line
    la = ease((t - 0.2) / 0.6)
    c.set_dash([18, 14]); c.set_source_rgba(*AMBER, 0.85 * la); c.set_line_width(4)
    c.move_to(60, top); c.line_to(W - 60, top); c.stroke(); c.set_dash([])
    text(c, p.get("line_lab", "1 KILOMETRE"), 70, top - 18, 30, AMBER, la, align="l", spacing=3)
    # reference tower (Burj-like stepped spire) on the left
    if ph in ("climb", "full"):
        ra = ease((t - 0.3) / 0.6) if ph == "climb" else 1.0
        rh = km * p.get("ref_h", 0.828) * ease((t - 0.3) / 0.9) if ph == "climb" else km * p.get("ref_h", 0.828)
        rx = 300
        for k, (wf, hf) in enumerate([(1.0, 0.0), (0.8, 0.22), (0.6, 0.45), (0.42, 0.65), (0.25, 0.8), (0.1, 0.92)]):
            y0 = gy - rh * hf
            y1 = gy - rh * (([0.22, 0.45, 0.65, 0.8, 0.92, 1.0])[k])
            hw = 60 * wf
            g = cairo.LinearGradient(rx - hw, 0, rx + hw, 0)
            g.add_color_stop_rgba(0, 0.3, 0.34, 0.42, ra); g.add_color_stop_rgba(0.5, 0.62, 0.66, 0.74, ra); g.add_color_stop_rgba(1, 0.24, 0.27, 0.35, ra)
            c.set_source(g); c.rectangle(rx - hw, y1, 2 * hw, y0 - y1); c.fill()
        c.set_source_rgba(0.75, 0.78, 0.85, ra); c.set_line_width(4)
        c.move_to(rx, gy - rh); c.line_to(rx, gy - rh - 6); c.stroke()
        text(c, p.get("ref_lab", "BURJ KHALIFA · 828 m"), rx, gy - rh - 26, 28, MUTED, ra, spacing=2)
    # main tower on the right: tapering blade, built part solid, rest a ghost outline
    tx, base_hw = 720, 95
    full_h = km * 1.03
    if ph == "frozen":
        bf = p.get("built", 0.27)
    elif ph == "climb":
        bf = p.get("from", 0.27) + (p.get("built", 0.47) - p.get("from", 0.27)) * ease((t - 0.2) / 1.6)
    else:
        bf = clamp(0.47 + 0.53 * ease((t - 0.1) / 1.4), 0, 1)
    def hw_at(h):                              # half width at height fraction h
        return base_hw * (1 - h) ** 0.85 + 3
    # ghost outline of the full design
    c.set_source_rgba(*CYAN, 0.35 * a0); c.set_line_width(3); c.set_dash([10, 10])
    c.move_to(tx - hw_at(0), gy)
    for i in range(41):
        h = i / 40; c.line_to(tx - hw_at(h), gy - full_h * h)
    for i in range(40, -1, -1):
        h = i / 40; c.line_to(tx + hw_at(h), gy - full_h * h)
    c.close_path(); c.stroke(); c.set_dash([])
    # built part
    bh = full_h * bf
    icy = ph == "frozen"
    g = cairo.LinearGradient(tx - base_hw, 0, tx + base_hw, 0)
    if icy:
        g.add_color_stop_rgb(0, 0.25, 0.35, 0.48); g.add_color_stop_rgb(0.45, 0.6, 0.75, 0.88); g.add_color_stop_rgb(1, 0.2, 0.28, 0.4)
    else:
        g.add_color_stop_rgb(0, 0.28, 0.34, 0.44); g.add_color_stop_rgb(0.45, 0.78, 0.84, 0.92); g.add_color_stop_rgb(1, 0.22, 0.26, 0.36)
    c.set_source(g)
    c.move_to(tx - hw_at(0), gy)
    for i in range(41):
        h = bf * i / 40; c.line_to(tx - hw_at(h), gy - full_h * h)
    for i in range(40, -1, -1):
        h = bf * i / 40; c.line_to(tx + hw_at(h), gy - full_h * h)
    c.close_path(); c.fill()
    # floor lines + twinkling windows on the built part
    for k in range(int(bh // 26)):
        y = gy - 13 - k * 26; h = (gy - y) / full_h; w = hw_at(h)
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(2); c.move_to(tx - w, y); c.line_to(tx + w, y); c.stroke()
        if not icy and (k * 7 + int(t * 3)) % 5 == 0:
            c.set_source_rgba(1.0, 0.85, 0.5, 0.7); c.rectangle(tx - w * 0.5 + (k * 13) % max(1, int(w)), y - 9, 8, 7); c.fill()
    # spine highlight
    c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(3); c.move_to(tx, gy); c.line_to(tx, gy - bh); c.stroke()
    ty = gy - bh
    if ph in ("frozen", "climb") and bf < 0.98:  # crane on top
        sw = 0.0 if icy else math.sin(t * 1.3) * 0.25
        c.set_source_rgba(*(MUTED if icy else AMBER), 1.0); c.set_line_width(6)
        c.move_to(tx, ty); c.line_to(tx, ty - 90); c.stroke()
        c.save(); c.translate(tx, ty - 85); c.rotate(sw)
        c.move_to(-60, 0); c.line_to(150, 0); c.stroke()
        c.set_line_width(2); c.move_to(120, 0); c.line_to(120, 50 + 15 * math.sin(t * 2)); c.stroke()
        c.restore()
        if not icy: glow(c, tx, ty - 90, 30, AMBER, 0.6 + 0.3 * math.sin(t * 6))
    if icy:
        lab = p.get("floor_lab", "FLOOR 63")
        rounded(c, tx + 70, ty - 30, 250, 64, 14); c.set_source_rgba(0.6, 0.8, 1.0, 0.2 * a0); c.fill()
        text(c, lab, tx + 195, ty + 14, 36, (0.75, 0.9, 1.0), a0, spacing=2)
        for i in range(30):                    # drifting dust/frost over a stalled site
            u = (i / 30 + t * 0.05) % 1
            c.set_source_rgba(0.8, 0.9, 1.0, 0.25); c.arc(tx - 200 + (i * 53) % 420, ty - 40 + u * 260, 3, 0, 6.283); c.fill()
    if ph == "full":
        tip_a = clamp((bf - 0.95) * 20)
        glow(c, tx, gy - full_h, 60, CYAN, 0.8 * tip_a)
        for i in range(14):                    # wind streaks across the top third
            u = (i / 14 + t * 0.6) % 1
            y = top - 30 + (i * 47) % 300
            c.set_source_rgba(0.75, 0.9, 1.0, 0.45 * (1 - abs(u - 0.5) * 2) * tip_a); c.set_line_width(3)
            c.move_to(-100 + u * (W + 200), y); c.line_to(-100 + u * (W + 200) + 140, y + 6 * math.sin(i)); c.stroke()
    if p.get("kicker"): kicker(c, p["kicker"], 185, t)
    headline(c, p.get("head", ""), 300, t, 84)

SCENES = dict(sun=sc_sun, torus=sc_torus, flow=sc_flow, scale=sc_scale, timeline=sc_timeline,
              earth=sc_earth, cta=sc_cta, furnace=sc_furnace, gauge=sc_gauge, drill=sc_drill, capture=sc_capture,
              tower=sc_tower)

def frame(sc, t, dur, g, total):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    background(c, g + t, tuple(sc.get("tint", (0, 0, 0))))
    SCENES[sc["type"]](c, sc, t, dur)
    if sc["type"] != "cta":
        caption(c, sc["cap"], t, dur)
    chrome(c, g + t, total)
    if LOGO_SMALL is not None:
        c.set_source_surface(LOGO_SMALL, W - 60 - LOGO_SMALL.get_width(), 52); c.paint_with_alpha(0.85)
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride() // 4, 4)[:, :W]
    return Image.fromarray(buf[:, :, [2, 1, 0]].copy())

LOGO_SMALL = None
def pil_to_surface(im):
    im = im.convert("RGBA")
    arr = np.array(im).astype(np.float32)
    a = arr[:, :, 3:4] / 255.0
    bgra = np.dstack([arr[:, :, 2:3] * a, arr[:, :, 1:2] * a, arr[:, :, 0:1] * a, arr[:, :, 3:4]]).astype(np.uint8)
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    data = np.zeros((h, stride // 4, 4), np.uint8); data[:, :w] = bgra
    return cairo.ImageSurface.create_for_data(bytearray(data.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)

def run(ep, scenes, lens, only_frames, logo, ff_scene, finish):
    global LOGO, LOGO_SMALL
    if logo:
        im = Image.open(logo).convert("RGBA")
        LOGO = pil_to_surface(im.resize((int(im.width * 230 / im.height), 230), Image.LANCZOS))
        LOGO_SMALL = pil_to_surface(im.resize((int(im.width * 110 / im.height), 110), Image.LANCZOS))
    total = sum(lens)
    work = os.path.join(ep, "build"); os.makedirs(work, exist_ok=True)
    g, parts = 0, []
    for i, (sc, L) in enumerate(zip(scenes, lens)):
        n = int(round(L * FPS))
        head = 1.6 if i == 0 else 0.0      # hook fully formed on frame 0
        if only_frames:
            f = int(n * 0.7)
            frame(sc, f / FPS + head, L + head, g, total).save(os.path.join(work, f"key{i:02d}.png"))
        else:
            path = os.path.join(work, f"s{i:02d}.mp4")
            ff_scene(path, (frame(sc, f / FPS + head, L + head, g + f / FPS, total) for f in range(n)))
            parts.append(path)
            print("scene", i, "done", flush=True)
        g += n / FPS
    if not only_frames:
        finish(parts, lens, total)
