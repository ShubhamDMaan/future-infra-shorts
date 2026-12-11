"""Faceless Shorts renderer for Future Infrastructure.

Usage: python render.py episode_dir
episode_dir holds lines.json (scenes) and audio/ (from voice.py).
Writes episode_dir/short.mp4 (1080x1920, 30 fps, with voice + ambient bed).
Optional: python render.py episode_dir --frames  -> writes key-frame PNGs only.
"""
import json, math, os, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
PAD = 0.35  # silence after each line
BG1, BG2 = (7, 14, 28), (12, 30, 54)
CYAN = (61, 214, 245)
AMBER = (255, 181, 71)
WHITE = (244, 247, 251)
MUTED = (140, 160, 185)
SEA = (18, 70, 110)
ROCK = (46, 42, 40)

THEMES = {
    "navy":     dict(BG1=(7, 14, 28),   BG2=(12, 30, 54),  CYAN=(61, 214, 245), AMBER=(255, 181, 71)),
    "graphite": dict(BG1=(16, 17, 19),  BG2=(34, 36, 40),  CYAN=(190, 242, 100), AMBER=(56, 189, 248)),
    "forest":   dict(BG1=(6, 24, 20),   BG2=(14, 48, 40),  CYAN=(110, 231, 183), AMBER=(253, 224, 71)),
    "rust":     dict(BG1=(30, 12, 8),   BG2=(58, 24, 14),  CYAN=(255, 140, 90), AMBER=(255, 214, 150)),
    "steel":    dict(BG1=(14, 22, 34),  BG2=(36, 52, 72),  CYAN=(147, 197, 253), AMBER=(251, 113, 133)),
}
def apply_theme(name):
    g = globals()
    for k, v in THEMES.get(name, THEMES["navy"]).items():
        g[k] = v
    g["_bg"] = None

FD = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/"
def _mont(size, wght=800):
    f = ImageFont.truetype(FD + "Montserrat[wght].ttf", size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f
_cache = {}
def font(size, w=800):
    k = (size, w)
    if k not in _cache:
        _cache[k] = _mont(size, w)
    return _cache[k]

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def lerp(a, b, t):
    return a + (b - a) * t

def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

# ---------- background ----------
_bg = None
def background():
    global _bg
    if _bg is None:
        y = np.linspace(0, 1, H)[:, None, None]
        arr = (np.array(BG1) * (1 - y) + np.array(BG2) * y).repeat(W, axis=1)
        img = Image.fromarray(arr.astype(np.uint8), "RGB")
        d = ImageDraw.Draw(img)
        for x in range(0, W, 90):
            d.line([(x, 0), (x, H)], fill=mix(BG2, (255, 255, 255), 0.06), width=1)
        for yy in range(0, H, 90):
            d.line([(0, yy), (W, yy)], fill=mix(BG2, (255, 255, 255), 0.06), width=1)
        _bg = img
    return _bg.copy()

LOGO = None  # set from --logo path
def load_logo(path, h=130, alpha=0.85):
    im = Image.open(path).convert("RGBA")
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    a = im.split()[3].point(lambda v: int(v * alpha))
    im.putalpha(a)
    return im

def chrome(img, d, progress):
    if LOGO is not None:
        img.paste(LOGO, (W - 80 - LOGO.width, 105), LOGO)
    # brand tag + progress bar
    d.rectangle([0, 0, W, 10], fill=(25, 40, 65))
    d.rectangle([0, 0, int(W * progress), 10], fill=CYAN)
    d.ellipse([80, 128, 102, 150], fill=CYAN)
    d.text((118, 120), "FUTURE INFRASTRUCTURE", font=font(34, 800), fill=WHITE)

def text_c(d, xy, s, f, fill, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def wrap(s, f, maxw, d):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines

def fit_lines(d, s, maxw, start, minsize=60, w=900):
    size = start
    while size > minsize:
        f = font(size, w)
        ls = wrap(s, f, maxw, d)
        if all(d.textlength(l, font=f) <= maxw for l in ls) and len(ls) <= 4:
            return f, ls
        size -= 6
    f = font(minsize, w)
    return f, wrap(s, f, maxw, d)

# ---------- captions (word highlight) ----------
def captions(d, text, t, dur):
    f = font(58, 800)
    words = text.split()
    weights = [len(w_) + 2 for w_ in words]
    total = sum(weights)
    speak = max(dur - PAD, 0.1)
    # current word index from elapsed time
    acc, cur = 0, len(words) - 1
    for i, wt in enumerate(weights):
        acc += wt
        if t < speak * acc / total:
            cur = i; break
    lines = wrap(text, f, 860, d)
    y0 = 1330
    lh = 78
    idx = 0
    for li, line in enumerate(lines[:4]):
        lw = d.textlength(line, font=f)
        x = (W - lw) / 2
        y = y0 + li * lh
        for w_ in line.split():
            col = AMBER if idx == cur else WHITE
            # shadow
            d.text((x + 3, y + 4), w_, font=f, fill=(0, 0, 0))
            d.text((x, y), w_, font=f, fill=col)
            x += d.textlength(w_ + " ", font=f)
            idx += 1

# ---------- scene types ----------
def sc_title(img, d, p, t, dur):
    k = ease(t / 0.5)
    if p.get("kicker"):
        text_c(d, (W / 2, p.get("y", 720) - 300), p["kicker"].upper(), font(40, 700), mix(BG1, CYAN, k))
    f, ls = fit_lines(d, p["text"].upper(), 880, p.get("size", 120))
    lh = f.size * 1.08
    y = p.get("y", 720) - (len(ls) - 1) * lh / 2
    for i, l in enumerate(ls):
        kk = ease((t - 0.08 * i) / 0.45)
        col = AMBER if p.get("accent_line") == i else WHITE
        text_c(d, (W / 2, y + i * lh + (1 - kk) * 60), l, f, mix(BG1, col, kk))
    if p.get("sub"):
        text_c(d, (W / 2, 1060), p["sub"], font(44, 600), mix(BG1, MUTED, ease((t - 0.4) / 0.5)))
    icon = p.get("icon")
    if icon == "roundabout":
        cx, cy, r = W / 2, 1060, 80
        a = ease(t / 1.5) * 360
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + a, fill=CYAN, width=18)
        for ang in (0, 90, 180, 270):
            if a > ang + 30:
                rad = math.radians(ang - 90)
                x1, y1 = cx + math.cos(rad) * r, cy + math.sin(rad) * r
                x2, y2 = cx + math.cos(rad) * (r + 90), cy + math.sin(rad) * (r + 90)
                d.line([(x1, y1), (x2, y2)], fill=CYAN, width=18)
        spin = t * 2.2
        for j in range(3):
            rad = spin + j * 2.094
            d.ellipse([cx + math.cos(rad) * r - 14, cy + math.sin(rad) * r - 14,
                       cx + math.cos(rad) * r + 14, cy + math.sin(rad) * r + 14], fill=AMBER)

def sc_counter(img, d, p, t, dur):
    k = ease(t / max(1.2, dur * 0.5))
    v = p["value"] * k
    s = (f"{v:,.{p.get('decimals', 0)}f}")
    if p.get("label"):
        text_c(d, (W / 2, 470), p["label"].upper(), font(44, 700), CYAN)
    unit = p.get("unit", "")
    fs = 260                                   # auto-shrink so number + unit stay inside the frame
    while True:
        numf = font(fs, 900); uf = font(int(fs * 110 / 260), 800)
        full = f"{p['value']:,.{p.get('decimals', 0)}f}"
        nw = d.textlength(s, font=numf)
        uw = d.textlength(unit, font=uf) + (20 if unit else 0)
        if d.textlength(full, font=numf) + uw <= 940 or fs <= 140: break
        fs -= 10
    x = (W - nw - uw) / 2
    d.text((x, 780), s, font=numf, fill=AMBER, anchor="lm")
    if unit:
        d.text((x + nw + 20, 810), unit, font=uf, fill=WHITE, anchor="lm")
    if p.get("bar"):
        bx0, bx1, by = 110, 970, 1000
        d.rounded_rectangle([bx0, by, bx1, by + 22], 11, fill=(30, 48, 75))
        d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * k, by + 22], 11, fill=CYAN)
    if p.get("sub"):
        text_c(d, (W / 2, 1110), p["sub"], font(46, 600), mix(BG1, WHITE, ease((t - 0.5) / 0.5)))

def sc_profile(img, d, p, t, dur):
    """Sea-crossing cross-section: tunnel dips to p['depth'] metres."""
    depth = p["depth"]
    top, bot = 420, 1200
    surf = 520
    seabed_y = lambda x: surf + 230 + 70 * math.sin(x / 160) + 40 * math.sin(x / 57)
    # sea
    poly = [(0, surf)] + [(x, seabed_y(x)) for x in range(0, W + 1, 20)] + [(W, surf)]
    d.polygon(poly, fill=SEA)
    # rock
    poly = [(x, seabed_y(x)) for x in range(0, W + 1, 20)] + [(W, bot), (0, bot)]
    d.polygon(poly, fill=ROCK)
    d.line([(0, surf), (W, surf)], fill=CYAN, width=4)
    text_c(d, (100, surf - 30), "SEA LEVEL", font(30, 700), CYAN, "lm")
    # tunnel path: from left shore down to max and up
    low = 1120
    k = ease(t / max(1.5, dur * 0.7))
    pts = []
    n = 60
    for i in range(int(n * k) + 1):
        u = i / n
        x = 60 + u * (W - 120)
        y = surf - 20 + (low - surf + 20) * math.sin(math.pi * u) ** 0.8
        pts.append((x, y))
    if len(pts) > 1:
        d.line(pts, fill=AMBER, width=14, joint="curve")
    # depth readout following the head
    if pts:
        hx, hy = pts[-1]
        frac = (hy - (surf - 20)) / (low - surf + 20)
        cur = depth * max(0, frac)
        d.ellipse([hx - 18, hy - 18, hx + 18, hy + 18], fill=WHITE)
    maxk = min(1, k * 2)
    shown = depth * ease(maxk)
    text_c(d, (W / 2, 330), f"−{shown:,.0f} m", font(150, 900), AMBER)
    if p.get("label"):
        text_c(d, (W / 2, 450), p["label"].upper(), font(36, 700), WHITE)

def sc_bars(img, d, p, t, dur):
    items = p["items"]
    mx = max(i["value"] for i in items)
    if p.get("title"):
        text_c(d, (W / 2, 380), p["title"].upper(), font(52, 800), WHITE)
    y = 520
    for n, it in enumerate(items):
        k = ease((t - 0.25 * n) / 1.0)
        col = AMBER if it.get("hi") else mix(BG2, (255, 255, 255), 0.28)
        d.text((110, y), it["name"], font=font(46, 700), fill=WHITE)
        bw = (860 - 0) * it["value"] / mx * k
        d.rounded_rectangle([110, y + 70, 110 + max(bw, 24), y + 150], 14, fill=col)
        d.text((110 + max(bw, 24) + 20 if bw < 600 else 110 + bw - 20, y + 110),
               f"{it['value'] * k:,.{p.get('decimals', 0)}f}{p.get('unit','')}", font=font(48, 900),
               fill=WHITE if bw < 600 else BG1, anchor="lm" if bw < 600 else "rm")
        y += 240

def sc_tubes(img, d, p, t, dur):
    text_c(d, (W / 2, 400), p.get("title", "").upper(), font(52, 800), WHITE)
    tubes = p.get("tubes", 2); lanes = p.get("lanes", 2)
    r = 210
    cs = [W / 2 - 235, W / 2 + 235] if tubes == 2 else [W / 2]
    for n, cx in enumerate(cs):
        k = ease((t - 0.3 * n) / 0.7)
        cy = 800
        rr = r * (0.6 + 0.4 * k)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(30, 48, 75), outline=CYAN, width=10)
        road_y = cy + rr * 0.45
        d.rectangle([cx - rr * 0.85, road_y, cx + rr * 0.85, road_y + 14], fill=MUTED)
        for l in range(lanes):
            lx = cx - rr * 0.85 + (l + 0.5) * (rr * 1.7 / lanes)
            car_k = ease((t - 0.6 - 0.2 * (n * lanes + l)) / 0.4)
            if car_k > 0:
                cw = 70 * car_k
                d.rounded_rectangle([lx - cw / 2, road_y - 46, lx + cw / 2, road_y - 4], 10, fill=AMBER)
        if lanes == 2:
            for yy in range(int(road_y - 40), int(road_y), 14):
                pass
    text_c(d, (W / 2, 1110), p.get("sub", ""), font(46, 600), mix(BG1, MUTED, ease((t - 0.8) / 0.5)))

def sc_shift(img, d, p, t, dur):
    """Before -> after."""
    a, b = p["before"], p["after"]
    k1 = ease(t / 0.5)
    k2 = ease((t - dur * 0.45) / 0.5)
    text_c(d, (W / 2, 470), a["when"].upper(), font(44, 700), mix(BG1, MUTED, k1))
    f1 = font(110, 900)
    for fs in range(110, 60, -6):
        f1 = font(fs, 900)
        if d.textlength(a["what"].upper(), font=f1) <= 940: break
    text_c(d, (W / 2, 590), a["what"].upper(), f1, mix(BG1, WHITE, k1))
    if k2 > 0:
        lw = d.textlength(a["what"].upper(), font=f1)
        d.line([(W / 2 - lw / 2 * k2, 595), (W / 2 + lw / 2 * k2, 595)], fill=AMBER, width=12)
    d.polygon([(W / 2 - 40, 720), (W / 2 + 40, 720), (W / 2, 790)], fill=mix(BG1, CYAN, k2))
    text_c(d, (W / 2, 880), b["when"].upper(), font(60, 800), mix(BG1, CYAN, k2))
    f2 = font(130, 900)
    for fs in range(130, 60, -6):
        f2 = font(fs, 900)
        if d.textlength(b["what"].upper(), font=f2) <= 940: break
    text_c(d, (W / 2 + (1 - k2) * 80, 1020), b["what"].upper(), f2, mix(BG1, AMBER, k2))

def sc_cta(img, d, p, t, dur):
    k = ease(t / 0.5)
    text_c(d, (W / 2, 620), "FOLLOW", font(150, 900), mix(BG1, WHITE, k))
    text_c(d, (W / 2, 760), "FUTURE INFRASTRUCTURE", font(64, 900), mix(BG1, CYAN, k))
    text_c(d, (W / 2, 840), p.get("text", "for more such future concepts"), font(46, 600), mix(BG1, WHITE, k))
    pulse = 1 + 0.06 * math.sin(t * 6)
    r = 70 * pulse
    cx, cy = W / 2, 960
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(BG1, (230, 40, 40), k))
    d.polygon([(cx - 22, cy - 32), (cx - 22, cy + 32), (cx + 34, cy)], fill=WHITE)

SCENES = dict(title=sc_title, counter=sc_counter, profile=sc_profile, bars=sc_bars,
              tubes=sc_tubes, shift=sc_shift, cta=sc_cta)

_bgimg = {}
def photo_bg(path, t, dur, seed=0):
    """Real photo, cover-cropped, slow Ken Burns zoom/pan, darkened for legible text."""
    if path not in _bgimg:
        im = Image.open(path).convert("RGB")
        s = max(W * 1.15 / im.width, H * 1.15 / im.height)
        _bgimg[path] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = _bgimg[path]
    u = t / max(dur, 0.1)
    z = 1.0 + 0.10 * u
    cw, ch = W / z * 1.0, H / z * 1.0
    cw, ch = min(cw, im.width), min(ch, im.height)
    dx = (im.width - cw) * (0.5 + (0.25 if seed % 2 else -0.25) * (u - 0.5))
    dy = (im.height - ch) * 0.5
    crop = im.crop((int(dx), int(dy), int(dx + cw), int(dy + ch))).resize((W, H), Image.BILINEAR)
    # dark navy wash: stronger at top (headline) and bottom (captions)
    y = np.linspace(0, 1, H)[:, None, None]
    a = 0.55 + 0.30 * np.abs(y - 0.5) * 2
    arr = np.asarray(crop).astype(np.float32) * (1 - a) + np.array(BG1, np.float32) * a
    return Image.fromarray(arr.astype(np.uint8), "RGB")

def frame(sc, t, dur, gstart, gtotal):
    img = photo_bg(sc["bg"], t, dur, sc.get("_i", 0)) if sc.get("bg") else background()
    d = ImageDraw.Draw(img)
    chrome(img, d, (gstart + t) / gtotal)
    ta = t + HOOK_HEAD if sc.get("_i") == 0 else t   # hook frame fully drawn at 0 s (no fade from black)
    SCENES[sc["type"]](img, d, sc, ta, dur)
    if sc.get("cap"):
        captions(d, sc["cap"], t, dur)
    # fade in from previous scene (first 4 frames)
    return img

HOOK_HEAD = 0.9  # seconds of intro animation skipped on scene 0

def camera(im, f):
    """Constant motion: punch-in at each cut (1.07 -> 1.0 in ~0.3 s) then a slow push-in."""
    t = f / FPS
    z = 1.0 + 0.07 * math.exp(-t * 10) + min(0.045, 0.012 * t)
    if z <= 1.001:
        return im
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) / 2
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def ff_scene(path, frames_iter):
    tmp = path[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset",
                          "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f, im in enumerate(frames_iter):
        p.stdin.write(camera(im, f).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    os.replace(tmp, path)

def ambient(seconds, sr=44100):
    t = np.arange(int(seconds * sr)) / sr
    freqs = [55.0, 82.41, 110.0, 164.81, 220.0]
    sig = sum(np.sin(2 * np.pi * f * t + i) * (0.5 / (i + 1)) for i, f in enumerate(freqs))
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    sig = sig * lfo
    fade = np.minimum(1, np.minimum(t / 1.5, (seconds - t) / 1.5))
    sig = sig / np.abs(sig).max() * 0.08 * fade
    return sig.astype(np.float32), sr

def plucky(seconds, sr=44100):
    """Light, playful bed for the sketch style: soft plucked notes on a C-major pentatonic loop."""
    n = int(seconds * sr)
    out = np.zeros(n, np.float32)
    notes = [261.63, 329.63, 392.0, 440.0, 392.0, 329.63, 293.66, 392.0]
    step = 0.32
    i = 0
    tt = np.arange(int(0.9 * sr)) / sr
    while i * step < seconds:
        f = notes[i % len(notes)] * (0.5 if i % 8 in (0, 4) else 1)
        tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 6)
        s0 = int(i * step * sr)
        e = min(n, s0 + len(tone))
        out[s0:e] += tone[:e - s0].astype(np.float32)
        i += 1
    t = np.arange(n) / sr
    fade = np.minimum(1, np.minimum(t / 1.0, (seconds - t) / 1.5))
    out = out / (np.abs(out).max() + 1e-6) * 0.06 * fade
    return out.astype(np.float32), sr

SCENE_TYPES = []

def sfx_track(lens, seconds, sr=44100):
    """Sound design: impact on the hook, whoosh into every cut, a bright tick when a number lands."""
    n = int(seconds * sr); out = np.zeros(n, np.float32); rng = np.random.default_rng(7)
    def add(sig, at):
        s0 = int(at * sr); e = min(n, s0 + len(sig))
        if s0 < n: out[s0:e] += sig[:e - s0]
    def whoosh(L=0.38):
        m = int(L * sr); x = rng.normal(0, 1, m).astype(np.float32)
        k = np.ones(24, np.float32) / 24; x = np.convolve(x, k, "same")      # soften to an air rush
        tt = np.linspace(0, 1, m); env = (np.sin(np.pi * tt ** 0.6)) ** 2
        return (x * env * 0.9).astype(np.float32)
    def impact():
        m = int(0.7 * sr); tt = np.arange(m) / sr
        f = 48 + 40 * np.exp(-tt * 20)
        boom = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 5)
        click = rng.normal(0, 1, m) * np.exp(-tt * 80) * 0.4
        return ((boom + click) * 0.9).astype(np.float32)
    def tick():
        m = int(0.35 * sr); tt = np.arange(m) / sr
        return ((np.sin(2 * np.pi * 1320 * tt) + 0.5 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-tt * 14) * 0.35).astype(np.float32)
    add(impact(), 0.0)
    g = 0.0
    for i, L in enumerate(lens):
        if i > 0:
            add(whoosh(), max(0, g - 0.18))
        if i < len(SCENE_TYPES) and SCENE_TYPES[i] in ("counter", "bars") and i > 0:
            add(tick(), g + 0.55)
        g += L
    return out * 0.22, sr

def main():
    global LOGO
    ep = sys.argv[1]
    if "--logo" in sys.argv:
        LOGO = load_logo(sys.argv[sys.argv.index("--logo") + 1])
    only_frames = "--frames" in sys.argv
    scenes = json.load(open(os.path.join(ep, "lines.json")))
    SCENE_TYPES[:] = [sc_["type"] for sc_ in scenes]
    apply_theme(scenes[0].get("theme", "navy"))
    durs = json.load(open(os.path.join(ep, "audio", "durs.json")))
    lens = [dd + PAD for dd in durs]
    total = sum(lens)
    work = os.path.join(ep, "build"); os.makedirs(work, exist_ok=True)
    if scenes[0].get("style") == "cinema":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cinema
        logo = sys.argv[sys.argv.index("--logo") + 1] if "--logo" in sys.argv else None
        cinema.run(ep, scenes, lens, only_frames, logo, ff_scene,
                   lambda parts, lens_, total_: finish(ep, work, parts, lens_, total_))
        return
    if scenes[0].get("style") in ("sketch", "blueprint", "chalkboard"):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import doodle
        doodle.BLUEPRINT = scenes[0].get("style") == "blueprint"
        doodle.CHALK = scenes[0].get("style") == "chalkboard"
        logo = sys.argv[sys.argv.index("--logo") + 1] if "--logo" in sys.argv else None
        if logo and os.path.basename(logo) == "logo_white.png":
            logo = os.path.join(os.path.dirname(logo), "logo_dark.png")
        doodle.run(ep, scenes, lens, only_frames, logo, ff_scene,
                   lambda parts, lens_, total_: finish(ep, work, parts, lens_, total_, bed_style="sketch"))
        return
    if only_frames:
        g = 0
        for i, (sc, L) in enumerate(zip(scenes, lens)):
            sc["_i"] = i
            if sc.get("bg") and not os.path.isabs(sc["bg"]):
                sc["bg"] = os.path.join(ep, sc["bg"])
            frame(sc, L * 0.7, L, g, total).save(os.path.join(work, f"key{i:02d}.png"))
            g += L
        return
    g = 0
    parts = []
    for i, (sc, L) in enumerate(zip(scenes, lens)):
        sc["_i"] = i
        if sc.get("bg") and not os.path.isabs(sc["bg"]):
            sc["bg"] = os.path.join(ep, sc["bg"])
        n = int(round(L * FPS))
        path = os.path.join(work, f"s{i:02d}.mp4")
        ff_scene(path, (frame(sc, f / FPS, L, g, total) for f in range(n)))
        parts.append(path)
        g += n / FPS
        print("scene", i, "done", flush=True)
    finish(ep, work, parts, lens, total)

def finish(ep, work, parts, lens, total, bed_style="ambient"):
    with open(os.path.join(work, "list.txt"), "w") as fh:
        for pth in parts:
            fh.write(f"file '{os.path.abspath(pth)}'\n")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                           os.path.join(work, "list.txt"), "-c", "copy", os.path.join(work, "video.mp4")])
    # voice track with padding
    import soundfile as sf
    sr = 24000
    voice = []
    for i, L in enumerate(lens):
        a, sr = sf.read(os.path.join(ep, "audio", f"l{i:02d}.wav"), dtype="float32")
        pad = np.zeros(int(round(L * FPS)) * sr // FPS - len(a), dtype=np.float32)
        voice.append(np.concatenate([a, pad]))
    voice = np.concatenate(voice)
    sf.write(os.path.join(work, "voice.wav"), voice, sr)
    bed, bsr = (plucky if bed_style == "sketch" else ambient)(len(voice) / sr)
    fx, _ = sfx_track(lens, len(bed) / bsr, bsr)
    bed = bed + fx[:len(bed)]
    sf.write(os.path.join(work, "bed.wav"), bed, bsr)
    tmp = os.path.join(ep, "short.tmp.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(work, "video.mp4"),
                           "-i", os.path.join(work, "voice.wav"), "-i", os.path.join(work, "bed.wav"),
                           "-filter_complex", "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=1.0[b];[v][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", tmp])
    os.replace(tmp, os.path.join(ep, "short.mp4"))
    print("total", round(total, 1), "s")

if __name__ == "__main__":
    main()
