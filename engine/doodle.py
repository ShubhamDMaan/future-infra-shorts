"""SKETCHBOOK style (and BLUEPRINT: "style": "blueprint" re-inks every sketch scene as white drafting lines on
blue grid paper with an amber highlighter; Bolt keeps his colours; CHALKBOARD: "style": "chalkboard" chalks them
onto a green slate board with grainy chalk lines, yellow chalk highlights and a wooden ledge):

SKETCHBOOK style: hand-drawn doodles on paper, boiling ink lines, a mascot ("Bolt") who talks.

Selected when lines.json line 1 has "style": "sketch". Same lines.json scene specs as render.py
(title, counter, bars, profile, tubes, shift, cta) plus:
  icons:  {"type":"icons","title":"...","items":[{"icon":"train","label":"320 km/h"}, ...]}   (1-3 items)
  versus: {"type":"versus","left":{"icon":"ferry","label":"Today"},"right":{"icon":"car","label":"2033"}}
  any scene may add "icon": "<name>" (drawn as a doodle where there is room) and
  "mood": "talk" | "wow" | "think" | "happy" for Bolt.
Icons: train, tunnel, turbine, solar, bridge, rocket, city, globe, factory, ship, car, ferry, dam, satellite,
       pipe, bolt, plane, tree, drop, battery, road.
"""
import json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
PAD = 0.35
HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = (246, 241, 231)
INK = (31, 36, 48)
MUTED = (120, 112, 100)
HL = (255, 210, 63)        # highlighter
CORAL = (255, 107, 87)
TEAL = (46, 196, 182)
ORANGE = (255, 159, 28)
SKY = (120, 180, 235)
GRASS = (140, 200, 110)

_f = {}
def font(name, size, w=None):
    k = (name, size, w)
    if k not in _f:
        f = ImageFont.truetype(os.path.join(HERE, "fonts", name + ".ttf"), size)
        if w:
            try: f.set_variation_by_axes([w] if name != "Fredoka" else [100, w])
            except Exception: pass
        _f[k] = f
    return _f[k]
HAND = lambda s: font("Caveat", s, 700)
PEN = lambda s: font("PatrickHand", s)
BUB = lambda s: font("Fredoka", s, 600)

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

# ---------- paper ----------
_paper = None
def paper():
    global _paper
    if _paper is None:
        rng = np.random.default_rng(3)
        base = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
        noise = rng.normal(0, 4, (H // 4, W // 4)).astype(np.float32)
        noise = np.asarray(Image.fromarray(noise).resize((W, H), Image.BILINEAR))
        base += noise[..., None]
        img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(img)
        for y in range(60, H, 60):
            for x in range(60, W, 60):
                d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(222, 214, 198))
        # margin line
        d.line([(56, 0), (56, H)], fill=(240, 170, 160), width=3)
        _paper = img
    return _paper.copy()

# ---------- hand-drawn primitives ----------
def boil(t):
    return int(t * 8)  # redraw jitter 8x per second -> "boiling" lines

def _subdiv(pts, step=14):
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
        for i in range(n):
            out.append((x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n))
    out.append(pts[-1])
    return out

def wline(d, pts, seed, width=6, fill=INK, amp=2.2, prog=1.0):
    pts = _subdiv(pts)
    rng = random.Random(seed)
    j = [(x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)) for x, y in pts]
    if prog < 1:
        L = [0]
        for a, b in zip(j, j[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        cut = L[-1] * max(0, prog)
        k = [p for p, l in zip(j, L) if l <= cut]
        j = k
    if len(j) > 1:
        d.line(j, fill=fill, width=width, joint="curve")
        r = width / 2
        for p in (j[0], j[-1]):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)

def wrect(d, box, seed, width=6, fill=INK, prog=1.0):
    x0, y0, x1, y1 = box
    wline(d, [(x0, y0), (x1 + 3, y0 - 2), (x1, y1 + 2), (x0 - 2, y1), (x0, y0 - 3)], seed, width, fill, prog=prog)

def wcircle(d, cx, cy, rx, ry, seed, width=6, fill=INK, prog=1.0, turns=1.08):
    n = 48
    pts = [(cx + rx * math.cos(-1.9 + 2 * math.pi * turns * i / n) * (1 + 0.02 * i / n),
            cy + ry * math.sin(-1.9 + 2 * math.pi * turns * i / n)) for i in range(n + 1)]
    wline(d, pts, seed, width, fill, amp=1.6, prog=prog)

def blob(d, box, fill, seed):
    """Flat colour fill with slight offset (like marker colouring that misses the lines)."""
    x0, y0, x1, y1 = box
    rng = random.Random(seed)
    o = rng.uniform(-6, 6)
    d.rounded_rectangle([x0 + o, y0 + 5, x1 + o, y1 + 5], 10, fill=fill)

def highlight(img, box, prog=1.0, col=HL):
    x0, y0, x1, y1 = box
    x1 = x0 + (x1 - x0) * ease(prog)
    if x1 <= x0 + 2: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x0, y0, x1, y1], 12, fill=col + (150,))
    img.alpha_composite(lay)

def hatch(img, box, col, seed, gap=16, width=4):
    x0, y0, x1, y1 = [int(v) for v in box]
    if x1 - x0 < 4 or y1 - y0 < 4: return
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    hgt = y1 - y0
    for x in range(-hgt, x1 - x0, gap):
        d.line([(x, hgt), (x + hgt, 0)], fill=col + (255,), width=width)
    img.alpha_composite(lay, (x0, y0))

def text_c(d, xy, s, f, fill=INK, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def wrap(d, s, f, maxw):
    ws, lines, cur = s.split(), [], ""
    for w in ws:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

# ---------- doodle icons (drawn in a 200x200 box centred at cx,cy, scale s) ----------
def icon(d, img, name, cx, cy, s, seed, prog=1.0):
    P = lambda x, y: (cx + (x - 100) * s, cy + (y - 100) * s)
    L = lambda pts, w=6, c=INK, p=None: wline(d, [P(*q) for q in pts], seed + len(pts), max(2, int(w * s)), c, prog=prog if p is None else p)
    C = lambda x, y, r, w=6, c=INK: wcircle(d, *P(x, y), r * s, r * s, seed + int(x), max(2, int(w * s)), c, prog=prog)
    F = lambda x0, y0, x1, y1, c: blob(d, [*P(x0, y0), *P(x1, y1)], c, seed) if prog > 0.6 else None
    if name == "train":
        F(20, 70, 185, 140, TEAL)
        L([(20, 140), (20, 90), (60, 60), (185, 60), (185, 140), (20, 140)])
        L([(30, 160), (190, 160)], 5); C(55, 145, 14); C(150, 145, 14)
        for x in (75, 115, 150): L([(x, 75), (x + 25, 75), (x + 25, 100), (x, 100), (x, 75)], 4)
    elif name == "tunnel":
        F(10, 120, 190, 190, (170, 150, 125))
        L([(10, 190), (10, 110), (40, 60), (100, 40), (160, 60), (190, 110), (190, 190)])
        L([(50, 190), (50, 120), (100, 85), (150, 120), (150, 190)])
        L([(100, 140), (100, 160)], 4, ORANGE); L([(100, 175), (100, 190)], 4, ORANGE)
    elif name == "turbine":
        L([(100, 95), (92, 195), (108, 195), (100, 95)], 6)
        a0 = (seed % 7) + 0
        for k in range(3):
            a = a0 + k * 2.094 + (prog * 2)
            L([(100, 90), (100 + 75 * math.cos(a), 90 + 75 * math.sin(a))], 9, INK)
        C(100, 90, 9)
    elif name == "solar":
        F(25, 70, 175, 150, SKY)
        L([(25, 150), (55, 70), (175, 70), (145, 150), (25, 150)])
        L([(40, 110), (160, 110)], 4); L([(95, 70), (85, 150)], 4)
        L([(85, 150), (85, 190)], 6); C(165, 30, 18, 5, ORANGE)
    elif name == "bridge":
        F(0, 170, 200, 200, SKY)
        L([(0, 130), (200, 130)], 7)
        L([(50, 130), (50, 40)], 7); L([(150, 130), (150, 40)], 7)
        L([(0, 70), (50, 40), (100, 105), (150, 40), (200, 70)], 4)
        for x in (70, 85, 115, 130): L([(x, 130), (x, 70 + abs(x - 100) * -0.3 + 25)], 3)
    elif name == "rocket":
        F(70, 40, 130, 150, (235, 235, 235))
        L([(100, 10), (130, 50), (130, 150), (70, 150), (70, 50), (100, 10)])
        C(100, 80, 14, 5, SKY)
        L([(70, 120), (45, 160), (70, 150)], 5); L([(130, 120), (155, 160), (130, 150)], 5)
        L([(85, 160), (100, 195), (115, 160)], 6, CORAL)
    elif name == "city":
        F(15, 90, 70, 190, (200, 210, 225)); F(80, 40, 130, 190, (200, 210, 225))
        L([(15, 190), (15, 90), (70, 90), (70, 190)]); L([(80, 190), (80, 40), (130, 40), (130, 190)])
        L([(140, 190), (140, 120), (185, 120), (185, 190)]); L([(5, 190), (195, 190)])
        for y in (60, 90, 120, 150): L([(92, y), (118, y)], 3)
    elif name == "globe":
        F(40, 40, 160, 160, SKY)
        C(100, 100, 65); L([(35, 100), (165, 100)], 4)
        L([(100, 35), (75, 70), (70, 100), (75, 130), (100, 165)], 4)
        L([(100, 35), (125, 70), (130, 100), (125, 130), (100, 165)], 4)
    elif name == "factory":
        F(15, 110, 185, 190, (210, 200, 190))
        L([(15, 190), (15, 110), (60, 140), (60, 110), (105, 140), (105, 110), (150, 140), (150, 60), (180, 60), (180, 190), (15, 190)])
        C(150, 35, 14, 4, MUTED); C(178, 20, 10, 4, MUTED)
    elif name == "ship" or name == "ferry":
        F(20, 120, 180, 160, CORAL)
        L([(10, 120), (190, 120), (165, 165), (35, 165), (10, 120)])
        L([(60, 120), (60, 85), (140, 85), (140, 120)]); L([(90, 85), (90, 55), (110, 55), (110, 85)])
        L([(0, 185), (40, 178), (80, 188), (120, 178), (160, 188), (200, 180)], 4, SKY)
    elif name == "car":
        F(25, 95, 175, 150, ORANGE)
        L([(20, 150), (20, 110), (55, 105), (75, 75), (135, 75), (160, 105), (185, 112), (185, 150), (20, 150)])
        C(60, 152, 18); C(145, 152, 18); L([(80, 105), (85, 82), (130, 82), (145, 105)], 4)
    elif name == "dam":
        F(10, 40, 90, 190, SKY)
        L([(90, 190), (90, 40), (120, 40), (160, 190)])
        L([(120, 130), (190, 175)], 4, SKY); L([(10, 60), (90, 60)], 4, SKY)
    elif name == "satellite":
        F(80, 80, 120, 120, (220, 220, 220))
        L([(80, 80), (120, 80), (120, 120), (80, 120), (80, 80)])
        F(10, 85, 70, 115, SKY); F(130, 85, 190, 115, SKY)
        L([(10, 85), (70, 85), (70, 115), (10, 115), (10, 85)], 4); L([(130, 85), (190, 85), (190, 115), (130, 115), (130, 85)], 4)
        L([(100, 80), (100, 50)], 4); C(100, 45, 7, 4)
    elif name == "pipe":
        F(0, 85, 200, 125, (200, 200, 200))
        L([(0, 85), (200, 85)]); L([(0, 125), (200, 125)])
        for x in (50, 120): L([(x, 75), (x, 135)], 8)
        L([(150, 60), (160, 40), (170, 60)], 4, SKY)
    elif name == "bolt":
        F(70, 20, 140, 180, HL)
        L([(120, 15), (65, 110), (105, 110), (80, 185), (145, 85), (105, 85), (130, 15), (120, 15)])
    elif name == "plane":
        L([(20, 110), (180, 90)], 10); L([(80, 100), (120, 40)], 8); L([(85, 100), (130, 160)], 8); L([(30, 108), (20, 75)], 6)
    elif name == "tree":
        F(55, 30, 145, 130, GRASS)
        C(100, 80, 50); L([(100, 130), (100, 190)], 9)
    elif name == "drop":
        F(60, 60, 140, 175, SKY)
        L([(100, 15), (60, 110), (70, 160), (100, 178), (130, 160), (140, 110), (100, 15)])
    elif name == "battery":
        F(45, 60, 140, 180, GRASS)
        L([(40, 180), (40, 50), (160, 50), (160, 180), (40, 180)]); L([(80, 50), (80, 35), (120, 35), (120, 50)])
        L([(100, 80), (80, 120), (110, 120), (95, 160)], 5)
    elif name == "road":
        F(30, 40, 170, 195, (190, 190, 190))
        L([(30, 195), (80, 20)]); L([(170, 195), (120, 20)])
        for y in (40, 90, 140): L([(100, y), (100, y + 25)], 6, HL)
    else:
        C(100, 100, 60)

# ---------- Bolt the mascot ----------
def bolt(d, cx, cy, s, t, mouth, mood="talk", point=None, wave=False):
    bob = math.sin(t * 5) * 6 * s
    cy = cy + bob
    sd = boil(t)
    bw, bh = 150 * s, 170 * s
    # legs
    for dx in (-35, 35):
        wline(d, [(cx + dx * s, cy + bh / 2 - 10), (cx + dx * s, cy + bh / 2 + 35 * s)], sd + dx, int(9 * s))
        d.ellipse([cx + dx * s - 18 * s, cy + bh / 2 + 28 * s, cx + dx * s + 14 * s, cy + bh / 2 + 44 * s], fill=INK)
    # arms
    def arm(side, ang):
        sx = cx + side * bw / 2
        sy = cy + 10 * s
        ex = sx + math.cos(ang) * 70 * s
        ey = sy + math.sin(ang) * 70 * s
        wline(d, [(sx, sy), (ex, ey)], sd + side, int(9 * s))
        d.ellipse([ex - 12 * s, ey - 12 * s, ex + 12 * s, ey + 12 * s], fill=TEAL, outline=INK, width=max(2, int(5 * s)))
    if point:
        ang = math.atan2(point[1] - cy, point[0] - (cx + bw / 2))
        arm(1, ang); arm(-1, math.radians(120))
    elif wave:
        arm(1, math.radians(-60 + 25 * math.sin(t * 10))); arm(-1, math.radians(120))
    elif mood == "wow":
        arm(1, math.radians(-50)); arm(-1, math.radians(-130))
    else:
        arm(1, math.radians(50 + 8 * math.sin(t * 3))); arm(-1, math.radians(130 - 8 * math.sin(t * 3)))
    # body
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(60 * s), fill=TEAL, outline=INK, width=max(3, int(7 * s)))
    # hard hat
    hy = cy - bh / 2 + 8 * s
    d.chord([cx - 70 * s, hy - 70 * s, cx + 70 * s, hy + 50 * s], 180, 360, fill=ORANGE, outline=INK, width=max(3, int(6 * s)))
    wline(d, [(cx - 92 * s, hy - 8 * s), (cx + 92 * s, hy - 8 * s)], sd + 7, int(10 * s))
    wline(d, [(cx, hy - 58 * s), (cx, hy - 12 * s)], sd + 9, int(5 * s))
    # eyes
    blink = (t % 3.1) < 0.12
    ey = cy - 12 * s
    for dx in (-30, 30):
        ex = cx + dx * s
        if blink:
            wline(d, [(ex - 16 * s, ey), (ex + 16 * s, ey)], sd + dx, int(6 * s))
            continue
        r = (24 if mood == "wow" else 20) * s
        d.ellipse([ex - r, ey - r * 1.15, ex + r, ey + r * 1.15], fill=(255, 255, 255), outline=INK, width=max(2, int(5 * s)))
        px, py = (0, -8 * s) if mood == "think" else (4 * s if point else 0, 2 * s)
        pr = 9 * s
        d.ellipse([ex + px - pr, ey + py - pr, ex + px + pr, ey + py + pr], fill=INK)
        d.ellipse([ex + px - pr * 0.3, ey + py - pr * 0.7, ex + px + pr * 0.2, ey + py - pr * 0.2], fill=(255, 255, 255))
    # cheeks
    for dx in (-52, 52):
        d.ellipse([cx + dx * s - 11 * s, cy + 18 * s - 7 * s, cx + dx * s + 11 * s, cy + 18 * s + 7 * s], fill=(255, 150, 150))
    # mouth
    my = cy + 35 * s
    if mood == "wow" and mouth < 0.2:
        d.ellipse([cx - 12 * s, my - 14 * s, cx + 12 * s, my + 14 * s], fill=INK)
    elif mouth > 0.08:
        h = (8 + 30 * mouth) * s
        d.ellipse([cx - 22 * s, my - h / 2, cx + 22 * s, my + h / 2], fill=(120, 30, 40), outline=INK, width=max(2, int(5 * s)))
    else:
        d.arc([cx - 24 * s, my - 22 * s, cx + 24 * s, my + 10 * s], 20, 160, fill=INK, width=max(3, int(6 * s)))

# ---------- chrome & captions ----------
LOGO = None
def chrome(img, d, progress, t):
    text_c(d, (90, 150), "Future Infrastructure", HAND(54), INK, "lm")
    wline(d, [(90, 182), (90 + 360 * progress, 186)], 11, 7, CORAL, amp=1.2)
    if LOGO is not None:
        img.alpha_composite(LOGO, (W - 80 - LOGO.width, 100))

def captions(img, d, text, t, dur):
    f = PEN(60)
    words = text.split()
    wts = [len(w) + 2 for w in words]
    speak = max(dur - PAD, 0.1)
    acc, cur = 0, len(words) - 1
    for i, wt in enumerate(wts):
        acc += wt
        if t < speak * acc / sum(wts): cur = i; break
    lines = wrap(d, text, f, 860)[:3]
    y0, lh, idx = 1390, 80, 0
    for li, line in enumerate(lines):
        x = (W - d.textlength(line, font=f)) / 2
        y = y0 + li * lh
        for w in line.split():
            ww = d.textlength(w, font=f)
            if idx == cur:
                highlight(img, (x - 6, y + 8, x + ww + 6, y + 70))
                d = ImageDraw.Draw(img)
            d.text((x, y), w, font=f, fill=INK)
            x += d.textlength(w + " ", font=f)
            idx += 1

# ---------- scenes (return where Bolt should stand / what he does) ----------
def headline(img, d, s, y, t, size=110, accent=None, maxw=900):
    f = HAND(size)
    ls = wrap(d, s, f, maxw)
    while len(ls) > 3 and size > 70:
        size -= 10; f = HAND(size); ls = wrap(d, s, f, maxw)
    lh = size * 0.95
    y0 = y - (len(ls) - 1) * lh / 2
    for i, l in enumerate(ls):
        k = ease((t - 0.12 * i) / 0.35)
        if k <= 0: continue
        if accent == i:
            lw = d.textlength(l, font=f)
            highlight(img, (W / 2 - lw / 2 - 10, y0 + i * lh - size * 0.25, W / 2 + lw / 2 + 10, y0 + i * lh + size * 0.38), (t - 0.12 * i - 0.2) / 0.4)
            d = ImageDraw.Draw(img)
        text_c(d, (W / 2, y0 + i * lh + (1 - k) * 30), l, f, INK)
    return y0 + len(ls) * lh

def sc_title(img, d, p, t, dur):
    if p.get("kicker"):
        text_c(d, (W / 2, 330), p["kicker"], PEN(48), CORAL)
    yb = headline(img, d, p["text"], p.get("y", 520), t, p.get("size", 115), p.get("accent_line"))
    if p.get("sub"):
        text_c(d, (W / 2, yb + 30), p["sub"], PEN(50), MUTED)
    if p.get("icon"):
        icon(d, img, p["icon"], 760, 1060, 1.15, boil(t), ease((t - 0.3) / 1.2))
        return dict(cx=300, cy=1100, s=1.15, mood=p.get("mood", "wow"), point=(700, 1000))
    return dict(cx=W / 2, cy=1080, s=1.35, mood=p.get("mood", "wow"))

def sc_counter(img, d, p, t, dur):
    k = ease(t / max(1.0, dur * 0.45))
    if p.get("label"): text_c(d, (W / 2, 330), p["label"], PEN(54), CORAL)
    v = p["value"] * k
    s = f"{v:,.{p.get('decimals', 0)}f}"
    nf, uf = HAND(260), HAND(120)
    unit = p.get("unit", "")
    nw = d.textlength(s, font=nf); uw = d.textlength(unit, font=uf) + (24 if unit else 0)
    x = (W - nw - uw) / 2
    highlight(img, (x - 20, 560, x + nw + 20, 690), (t - 0.4) / 0.6, HL)
    d = ImageDraw.Draw(img)
    d.text((x, 590), s, font=nf, fill=INK, anchor="lm")
    if unit: d.text((x + nw + 24, 620), unit, font=uf, fill=CORAL, anchor="lm")
    wcircle(d, W / 2, 600, (nw + uw) / 2 + 70, 170, boil(t), 7, CORAL, prog=ease((t - 0.6) / 0.8))
    if p.get("sub"): text_c(d, (W / 2, 850), p["sub"], PEN(52), INK)
    if p.get("icon"):
        icon(d, img, p["icon"], 780, 1080, 1.0, boil(t), ease((t - 0.5) / 1.0))
    return dict(cx=260, cy=1110, s=1.0, mood=p.get("mood", "talk"), point=(W / 2, 700))

def sc_bars(img, d, p, t, dur):
    items = p["items"]; mx = max(i["value"] for i in items)
    if p.get("title"): text_c(d, (W / 2, 320), p["title"], HAND(80), INK)
    y = 430
    cols = [CORAL, SKY, GRASS, ORANGE]
    for n, it in enumerate(items):
        k = ease((t - 0.3 * n) / 0.9)
        d.text((110, y), it["name"], font=PEN(50), fill=INK)
        bw = 660 * it["value"] / mx * k
        box = (110, y + 65, 110 + max(bw, 20), y + 135)
        hatch(img, box, cols[n % 4] if not it.get("hi") else CORAL, n + boil(t) % 2, gap=14, width=5)
        d = ImageDraw.Draw(img)
        if it.get("hi"): highlight(img, (box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4), 1, HL); d = ImageDraw.Draw(img)
        wrect(d, box, boil(t) + n, 5)
        dec = p.get("decimals", 0)
        d.text((box[2] + 18, y + 100), f"{it['value'] * k:,.{dec}f}{p.get('unit','')}", font=HAND(64), fill=INK, anchor="lm")
        y += 190
    return dict(cx=880, cy=1130, s=0.9, mood=p.get("mood", "think"))

def sc_profile(img, d, p, t, dur):
    surf, low = 470, 1000
    k = ease(t / max(1.5, dur * 0.7))
    sd = boil(t)
    # water
    d.polygon([(70, surf), (1010, surf), (1010, 760), (70, 760)], fill=(205, 228, 245))
    wline(d, [(70, surf + 8 * math.sin(x / 40 + t * 3)) if False else (x, surf + 6 * math.sin(x / 45 + t * 4)) for x in range(70, 1011, 30)], sd, 6, SKY, amp=0.5)
    wline(d, [(x, 760 + 30 * math.sin(x / 120)) for x in range(70, 1011, 30)], sd + 1, 6, (150, 120, 90))
    for x in range(90, 1000, 55):
        wline(d, [(x, 800 + 20 * math.sin(x)), (x + 25, 780 + 20 * math.sin(x))], sd + x, 3, (190, 160, 130))
    text_c(d, (100, surf - 30), "sea level", PEN(40), SKY, "lm")
    pts = [(90 + u * 900, surf - 10 + (low - surf) * math.sin(math.pi * u) ** 0.8) for u in [i / 40 for i in range(41)]]
    wline(d, pts, sd + 3, 12, CORAL, prog=k)
    shown = p["depth"] * ease(min(1, k * 1.6))
    text_c(d, (W / 2, 310), f"-{shown:,.0f} m", HAND(150), INK)
    if p.get("label"): text_c(d, (W / 2, 400), p["label"], PEN(44), MUTED)
    return dict(cx=180, cy=1160, s=0.85, mood="wow", point=(W / 2, low))

def sc_tubes(img, d, p, t, dur):
    text_c(d, (W / 2, 320), p.get("title", ""), HAND(90), INK)
    n = p.get("tubes", 2); lanes = p.get("lanes", 2)
    cs = [W / 2 - 220, W / 2 + 220] if n == 2 else [W / 2]
    for i, cx in enumerate(cs):
        k = ease((t - 0.3 * i) / 0.8)
        cy, r = 690, 190
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 218, 205))
        wcircle(d, cx, cy, r, r, boil(t) + i, 8, INK, prog=k)
        ry = cy + r * 0.45
        wline(d, [(cx - r * 0.85, ry), (cx + r * 0.85, ry)], boil(t) + 5, 7)
        for l in range(lanes):
            lx = cx - r * 0.85 + (l + 0.5) * (r * 1.7 / lanes)
            if ease((t - 0.7 - 0.2 * l) / 0.3) > 0.5:
                icon(d, img, "car", lx, ry - 32, 0.36, boil(t) + l)
    if p.get("sub"): text_c(d, (W / 2, 950), p["sub"], PEN(50), MUTED)
    return dict(cx=880, cy=1140, s=0.85, mood="happy")

def sc_shift(img, d, p, t, dur):
    a, b = p["before"], p["after"]
    k2 = ease((t - dur * 0.4) / 0.5)
    text_c(d, (W / 2, 330), a["when"], PEN(54), MUTED)
    text_c(d, (W / 2, 440), a["what"], HAND(130), INK)
    if k2 > 0:
        fw = d.textlength(a["what"], font=HAND(130))
        wline(d, [(W / 2 - fw / 2 - 20, 470), (W / 2 + fw / 2 + 20, 410)], boil(t), 10, CORAL, prog=k2)
        wline(d, [(W / 2 - fw / 2 - 20, 410), (W / 2 + fw / 2 + 20, 470)], boil(t) + 1, 10, CORAL, prog=max(0, k2 * 2 - 1))
    wline(d, [(W / 2, 540), (W / 2, 640)], boil(t) + 2, 8, INK, prog=k2)
    wline(d, [(W / 2 - 30, 610), (W / 2, 645), (W / 2 + 30, 610)], boil(t) + 3, 8, INK, prog=k2)
    if k2 > 0:
        text_c(d, (W / 2, 720), b["when"], PEN(56), CORAL)
        headline(img, d, b["what"], 850, max(0, t - dur * 0.45), 130, accent=0)
    return dict(cx=180, cy=1140, s=0.9, mood="happy" if k2 > 0 else "think")

def sc_icons(img, d, p, t, dur):
    if p.get("title"): text_c(d, (W / 2, 330), p["title"], HAND(88), INK)
    items = p["items"][:3]
    n = len(items)
    xs = [W / 2] if n == 1 else ([W / 2 - 230, W / 2 + 230] if n == 2 else [220, W / 2, 860])
    sc = 1.5 if n == 1 else (1.2 if n == 2 else 0.95)
    for i, (x, it) in enumerate(zip(xs, items)):
        k = ease((t - 0.45 * i) / 0.9)
        if k <= 0: continue
        icon(d, img, it["icon"], x, 640, sc, boil(t) + i * 10, k)
        if it.get("label") and k > 0.7:
            text_c(d, (x, 640 + 130 * sc), it["label"], HAND(int(70 if n < 3 else 56)), INK)
    return dict(cx=W / 2, cy=1130, s=0.95, mood=p.get("mood", "talk"))

def sc_versus(img, d, p, t, dur):
    l, r = p["left"], p["right"]
    if p.get("title"): text_c(d, (W / 2, 320), p["title"], HAND(84), INK)
    icon(d, img, l["icon"], 280, 640, 1.2, boil(t), ease(t / 0.8))
    if t > dur * 0.3:
        icon(d, img, r["icon"], 800, 640, 1.2, boil(t) + 4, ease((t - dur * 0.3) / 0.8))
    text_c(d, (W / 2, 640), "vs", HAND(130), CORAL)
    text_c(d, (280, 820), l.get("label", ""), HAND(64), INK)
    if t > dur * 0.3: text_c(d, (800, 820), r.get("label", ""), HAND(64), INK)
    return dict(cx=W / 2, cy=1140, s=0.9, mood="think" if t < dur * 0.5 else "wow")

def sc_cta(img, d, p, t, dur):
    k = ease(t / 0.5)
    headline(img, d, "Follow Future Infrastructure", 400, t, 110, accent=1)
    text_c(d, (W / 2, 590), p.get("text", "for more such future concepts"), PEN(54), MUTED)
    # stamp-like subscribe button
    bx0, by0, bx1, by1 = W / 2 - 230, 680, W / 2 + 230, 800
    d.rounded_rectangle([bx0, by0 + 6, bx1, by1 + 6], 30, fill=(200, 60, 50))
    d.rounded_rectangle([bx0, by0, bx1, by1], 30, fill=(235, 70, 60))
    wrect(d, (bx0, by0, bx1, by1), boil(t), 6)
    text_c(d, (W / 2, 735), "Subscribe", HAND(84), (255, 255, 255))
    return dict(cx=W / 2, cy=1100, s=1.3, mood="happy", wave=True)

SCENES = dict(title=sc_title, counter=sc_counter, bars=sc_bars, profile=sc_profile, tubes=sc_tubes,
              shift=sc_shift, icons=sc_icons, versus=sc_versus, cta=sc_cta)

# ---------- BLUEPRINT style (2026-12-08): the sketch scenes re-inked as white lines on drafting-blue paper ----------
BLUEPRINT = False
BP_BG = np.array((16, 58, 122), np.float32)
BP_LINE = np.array((238, 246, 255), np.float32)
BP_AMBER = np.array((255, 168, 40), np.float32)
_bp = {}
def blueprint_paper():
    if "bg" not in _bp:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
        base = BP_BG[None, None, :] * (1.12 - 0.5 * r[..., None] ** 2)
        img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(img)
        for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=(36, 84, 150) if x % 200 else (58, 108, 172), width=1 if x % 200 else 2)
        for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=(36, 84, 150) if y % 200 else (58, 108, 172), width=1 if y % 200 else 2)
        # title block, bottom right, like a real drawing sheet
        d.rectangle([W - 380, H - 150, W - 40, H - 50], outline=(120, 160, 210), width=2)
        d.line([(W - 380, H - 100), (W - 40, H - 100)], fill=(120, 160, 210), width=2)
        d.text((W - 365, H - 140), "FUTURE INFRASTRUCTURE", font=PEN(30), fill=(150, 185, 225))
        d.text((W - 365, H - 92), "DWG. NO. FI-BP  ·  SCALE: NONE", font=PEN(26), fill=(150, 185, 225))
        _bp["bg"] = np.asarray(img, np.float32)
        _bp["paper"] = np.asarray(paper(), np.float32)
    return _bp["bg"], _bp["paper"]

def blueprint_grade(img):
    bg, pap = blueprint_paper()
    a = np.asarray(img.convert("RGB"), np.float32)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    Lp = pap @ np.array([0.299, 0.587, 0.114], np.float32)
    dark = np.clip((Lp - L) / np.maximum(Lp - 45, 1), 0, 1)[..., None]
    chroma = (a.max(2) - a.min(2))
    keep = np.clip((chroma - 45) / 40, 0, 1)[..., None]
    yellow = ((a[..., 0] > 190) & (a[..., 1] > 150) & (a[..., 0] - a[..., 2] > 70) & (a[..., 1] - a[..., 2] > 40))[..., None]
    out = bg * (1 - dark) + BP_LINE * dark
    col = np.where(yellow, bg * 0.4 + BP_AMBER * 0.6, a)
    out = out * (1 - keep) + col * keep
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

# ---------- CHALKBOARD style (2026-12-12): the sketch scenes chalked onto a green slate board ----------
CHALK = False
CK_BG = np.array((38, 66, 54), np.float32)
CK_LINE = np.array((240, 241, 232), np.float32)
CK_YEL = np.array((252, 226, 120), np.float32)
_ck = {}
def chalk_board():
    if "bg" not in _ck:
        rng = np.random.default_rng(11)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
        base = CK_BG[None, None, :] * (1.10 - 0.55 * r[..., None] ** 2)
        # erased-chalk haze: big soft smudges of old lessons
        sm = rng.normal(0, 1, (H // 64, W // 64)).astype(np.float32)
        sm = np.asarray(Image.fromarray(sm).resize((W, H), Image.BICUBIC))
        base += np.clip(sm, 0, None)[..., None] * 9
        fine = rng.normal(0, 3.5, (H, W)).astype(np.float32)
        base += fine[..., None]
        img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(img)
        # faint ghost of an old equation, half erased, top left (texture, not content)
        d.text((60, 210), "v = d / t", font=HAND(70), fill=(62, 92, 78))
        d.text((W - 330, 1500), "E = mc²", font=HAND(64), fill=(60, 90, 76))
        # wooden frame + chalk ledge
        wood = (120, 78, 44)
        for k, c in enumerate([(92, 58, 32), wood, (140, 94, 56)]):
            d.rectangle([k * 6, k * 6, W - 1 - k * 6, H - 1 - k * 6], outline=c, width=6)
        d.rectangle([0, H - 46, W, H], fill=wood)
        d.rectangle([0, H - 46, W, H - 40], fill=(150, 104, 62))
        for x0, c in [(120, (245, 245, 238)), (210, (252, 226, 120)), (W - 260, (255, 150, 150))]:
            d.rounded_rectangle([x0, H - 62, x0 + 70, H - 46], 6, fill=c)
        _ck["bg"] = np.asarray(img, np.float32)
        _ck["paper"] = np.asarray(paper(), np.float32)
        g = rng.uniform(0.62, 1.0, (H, W)).astype(np.float32)
        _ck["grain"] = g[..., None]
    return _ck["bg"], _ck["paper"], _ck["grain"]

def chalk_grade(img):
    bg, pap, grain = chalk_board()
    a = np.asarray(img.convert("RGB"), np.float32)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    Lp = pap @ np.array([0.299, 0.587, 0.114], np.float32)
    dark = np.clip((Lp - L) / np.maximum(Lp - 45, 1), 0, 1)[..., None] * grain
    chroma = (a.max(2) - a.min(2))
    keep = np.clip((chroma - 45) / 40, 0, 1)[..., None]
    yellow = ((a[..., 0] > 190) & (a[..., 1] > 150) & (a[..., 0] - a[..., 2] > 70) & (a[..., 1] - a[..., 2] > 40))[..., None]
    out = bg * (1 - dark) + CK_LINE * dark
    pastel = a * 0.7 + 255 * 0.3
    col = np.where(yellow, bg * (1 - 0.55 * grain) + CK_YEL * 0.55 * grain, bg * 0.15 + pastel * 0.85)
    out = out * (1 - keep) + col * keep
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

def frame(sc, t, dur, g, total, mouth, ta=None):
    ta = t if ta is None else ta
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    chrome(img, d, (g + t) / total, t)
    b = SCENES[sc["type"]](img, d, sc, ta, dur) or {}
    if BLUEPRINT or CHALK:
        if sc.get("cap"):
            captions(img, ImageDraw.Draw(img), sc["cap"], t, dur)
        img = blueprint_grade(img) if BLUEPRINT else chalk_grade(img)
    d = ImageDraw.Draw(img)
    if b:
        bolt(d, b["cx"], b["cy"], b["s"], t + g, mouth, sc.get("mood", b.get("mood", "talk")), b.get("point"), b.get("wave", False))
    if sc.get("cap") and not (BLUEPRINT or CHALK):
        captions(img, d, sc["cap"], t, dur)
    return img.convert("RGB")

def envelope(wav, n):
    import soundfile as sf
    a, sr = sf.read(wav, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(a) else 0 for i in range(n)])
    m = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1
    return np.clip(rms / (m + 1e-6), 0, 1)

def run(ep, scenes, lens, only_frames, logo, ff_scene, finish):
    global LOGO
    if logo:
        im = Image.open(logo).convert("RGBA")
        h = 120; LOGO = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    total = sum(lens)
    work = os.path.join(ep, "build"); os.makedirs(work, exist_ok=True)
    g, parts = 0, []
    for i, (sc, L) in enumerate(zip(scenes, lens)):
        n = int(round(L * FPS))
        env = envelope(os.path.join(ep, "audio", f"l{i:02d}.wav"), n)
        if only_frames:
            f = int(n * 0.7)
            frame(sc, f / FPS, L, g, total, env[f]).save(os.path.join(work, f"key{i:02d}.png"))
        else:
            path = os.path.join(work, f"s{i:02d}.mp4")
            head = 1.5 if i == 0 else 0.0   # hook fully drawn on the very first frame
            ff_scene(path, (frame(sc, f / FPS, L, g, total, env[f], f / FPS + head) for f in range(n)))
            parts.append(path)
            print("scene", i, "done", flush=True)
        g += n / FPS
    if not only_frames:
        finish(parts, lens, total)
