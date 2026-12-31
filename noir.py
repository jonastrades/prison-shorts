#!/usr/bin/env python3
"""v7 "noir" Short renderer (1080x1920), code-drawn, no image services.

Look: dark cinematic sets, black silhouette people with a bright rim light and white eyes,
one accent colour per story, giant animated numbers, blueprint route maps, karaoke captions.
Motion: every shot slams in (zoom punch + tilt settle), the camera never stops drifting,
"hit" shots shake with a low boom, and a progress bar fills along the bottom.

Scene keys (all times are fractions of the scene, 0-1):
  say      narration (handled by make_video)
  shot     figure | big | route | versus            (default figure)
  set      prison | cell | city | sky | woods | sea | room | yard | vault | border  (figure shots)
  figs     [{"pose": stand|walk|run|crouch|squeeze|climb|cheer|point|sit|sleep,
             "x": 0-1, "y": 0-1 (feet), "s": scale, "path": [[f, x, y], ...], "flip": bool,
             "kind": person|guard}]
  objs     [{"kind": ..., "x", "y", "s", "at", "path"}]  see OBJ_KINDS
  text     big shot: the giant word/number; "count": [from, to] animates a number; "pre"/"post" wrap it
  sub      small label under the big text, or a caption tag on other shots
  walls    route shot: [[x0, y0, x1, y1], ...] in 0-1 screen units; "path": [[x, y], ...]
  left/right versus shot: {"h": 0-1 bar height, "label": "...", "value": "..."}
  stamp    a red rubber stamp word; "stamp_at"
  hit      true -> camera shake + boom at the start
Top-level: accent [r, g, b], hook_text, hook_until.
"""
import json, math, random, subprocess, sys, wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cartoon  # reuse fonts, ffmpeg, music bed

W, H, FPS = 1080, 1920, 30
WW, WH = int(W * 1.16), int(H * 1.16)
F_BLACK = cartoon.F_HEAVY
F_XB = cartoon.F_XB
INK = (14, 14, 20)
WHITE = (250, 248, 240)
RED = (226, 44, 44)


def font(path, size):
    return cartoon.font(path, int(size))


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def back_out(x, k=1.9):
    x = max(0.0, min(1.0, x)) - 1
    return 1 + x * x * ((k + 1) * x + k)


def keyed(keys, f):
    """[[f, a, b, ...], ...] -> interpolated values at fraction f."""
    if not keys:
        return None
    if f <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f <= b[0]:
            u = ease((f - a[0]) / max(1e-6, b[0] - a[0]))
            return [x + (y - x) * u for x, y in zip(a[1:], b[1:])]
    return keys[-1][1:]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


# ---------------------------------------------------------------- sets (cached backgrounds)

def _grad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8), "RGB").convert("RGBA")


def _halftone(im, color, alpha=40, step=26, r=5, region=(0.0, 1.0)):
    d = ImageDraw.Draw(im)
    y0, y1 = int(im.height * region[0]), int(im.height * region[1])
    for j, y in enumerate(range(y0, y1, step)):
        k = (y - y0) / max(1, y1 - y0)
        rr = r * (0.3 + 0.9 * k)
        for x in range((j % 2) * step // 2, im.width, step):
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color + (alpha,))


def _vignette(im, strength=0.75):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h * 0.45) / (h * 0.6)) ** 2)
    a = np.clip((dist - 0.55) * strength * 255, 0, 230).astype(np.uint8)
    v = Image.new("RGBA", im.size, (0, 0, 0, 0))
    v.putalpha(Image.fromarray(a, "L"))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255))
    blk.putalpha(Image.fromarray(a, "L"))
    im.alpha_composite(blk)


def _spot(im, cx, cy, rad, color, alpha=90):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=color + (alpha,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(rad * 0.45)))


@lru_cache(maxsize=24)
def set_image(kind, accent):
    accent = tuple(accent)
    w, h = WW, WH
    gy = int(h * 0.78)  # ground line
    dark = (10, 12, 20)
    if kind in ("sky", "border"):
        im = _grad(w, h, (8, 14, 34), shade(accent, 0.35))
    elif kind == "sea":
        im = _grad(w, h, (6, 12, 28), (10, 40, 60))
    elif kind in ("cell", "room", "vault"):
        im = _grad(w, h, (26, 26, 34), (8, 8, 12))
    else:
        im = _grad(w, h, (12, 16, 30), shade(accent, 0.22))
    d = ImageDraw.Draw(im)
    rnd = random.Random(kind)
    if kind in ("sky", "city", "prison", "woods", "border", "yard", "sea"):
        for _ in range(110):  # stars
            x, y, r = rnd.randrange(w), rnd.randrange(int(h * 0.5)), rnd.choice((1, 1, 2, 3))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randrange(80, 220)))
        d.ellipse([w * 0.70, h * 0.10, w * 0.70 + 150, h * 0.10 + 150], fill=(250, 240, 210, 255))
    if kind == "city":
        x = -20
        while x < w:
            bw, bh = rnd.randrange(90, 200), rnd.randrange(250, 900)
            d.rectangle([x, gy - bh, x + bw, gy], fill=(16, 18, 28, 255))
            for wy in range(gy - bh + 30, gy - 30, 60):
                for wx in range(x + 20, x + bw - 20, 45):
                    if rnd.random() < 0.35:
                        d.rectangle([wx, wy, wx + 18, wy + 26], fill=accent + (200,))
            x += bw + rnd.randrange(4, 20)
    elif kind in ("prison", "yard", "border"):
        d.rectangle([0, gy - 560, w, gy], fill=(18, 20, 30, 255))  # wall
        for bx in range(0, w, 120):
            d.line([bx, gy - 560, bx, gy], fill=(26, 28, 40, 255), width=4)
        for tx in (0.12, 0.86):  # towers
            cx = int(w * tx)
            d.rectangle([cx - 70, gy - 980, cx + 70, gy - 560], fill=(14, 16, 24, 255))
            d.polygon([(cx - 110, gy - 980), (cx + 110, gy - 980), (cx, gy - 1080)], fill=(14, 16, 24, 255))
            d.rectangle([cx - 50, gy - 940, cx + 50, gy - 880], fill=accent + (230,))
        for x in range(0, w, 34):  # razor wire
            d.arc([x, gy - 610, x + 44, gy - 566], 0, 360, fill=(90, 95, 110, 255), width=3)
        if kind == "border":
            for x in range(0, w, 160):
                d.line([x, gy - 300, x + 60, gy], fill=(200, 200, 210, 140), width=5)
    elif kind == "woods":
        for i in range(26):
            x = rnd.randrange(-100, w)
            th = rnd.randrange(500, 1100)
            d.polygon([(x, gy), (x + 90, gy - th), (x + 180, gy)], fill=(10, 20, 22, 255))
    elif kind == "sea":
        for y in range(int(h * 0.55), h, 28):
            for x in range(0, w, 90):
                d.arc([x + (y % 56), y, x + 80 + (y % 56), y + 24], 200, 340, fill=(60, 110, 140, 200), width=4)
        gy = h + 10
    elif kind == "cell":
        for x in range(60, w, 130):  # bars
            d.rectangle([x, 0, x + 26, gy], fill=(48, 50, 62, 255))
            d.rectangle([x + 4, 0, x + 10, gy], fill=(90, 92, 108, 255))
        d.rectangle([0, 160, w, 190], fill=(48, 50, 62, 255))
    elif kind == "room":
        d.rectangle([w * 0.62, gy - 820, w * 0.92, gy - 420], fill=(30, 36, 60, 255))  # window
        d.line([w * 0.77, gy - 820, w * 0.77, gy - 420], fill=(10, 10, 16, 255), width=10)
        d.line([w * 0.62, gy - 620, w * 0.92, gy - 620], fill=(10, 10, 16, 255), width=10)
    elif kind == "vault":
        cx, cy = w * 0.5, gy - 600
        d.ellipse([cx - 420, cy - 420, cx + 420, cy + 420], fill=(40, 42, 52, 255), outline=(90, 92, 110, 255), width=16)
        d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=accent + (255,))
        for a in range(0, 360, 60):
            r = math.radians(a)
            d.line([cx, cy, cx + 300 * math.cos(r), cy + 300 * math.sin(r)], fill=(90, 92, 110, 255), width=18)
    if kind != "sea":
        d.rectangle([0, gy, w, h], fill=dark + (255,))
        d.line([0, gy, w, gy], fill=shade(accent, 0.7) + (255,), width=4)
    _spot(im, w * 0.5, h * 0.52, 520, accent, 60)
    _halftone(im, (0, 0, 0), 60, region=(0.55, 1.0))
    _vignette(im)
    return im


@lru_cache(maxsize=4)
def blueprint_image():
    im = _grad(WW, WH, (8, 34, 70), (4, 16, 38))
    d = ImageDraw.Draw(im)
    for x in range(0, WW, 60):
        d.line([x, 0, x, WH], fill=(40, 80, 130, 120), width=2 if x % 240 else 4)
    for y in range(0, WH, 60):
        d.line([0, y, WW, y], fill=(40, 80, 130, 120), width=2 if y % 240 else 4)
    _vignette(im, 0.6)
    return im


# ---------------------------------------------------------------- silhouette people

POSES = {
    # joint angles in degrees (0 = straight down): (torso_lean, l_arm, r_arm, l_leg, r_leg, head_dy)
    "stand": (0, 22, -22, 6, -6, 0),
    "point": (0, 10, -95, 4, -4, 0),
    "cheer": (0, 160, -160, 8, -8, 0),
    "climb": (0, 170, -150, 25, -10, 0),
    "crouch": (25, 50, 20, 70, 40, 30),
    "sit": (0, 30, -30, 90, 90, 0),
}


def _limb(d, x, y, ang, ln, wdt, col):
    r = math.radians(ang)
    x2, y2 = x + ln * math.sin(r), y + ln * math.cos(r)
    d.line([x, y, x2, y2], fill=col, width=wdt)
    d.ellipse([x2 - wdt / 2, y2 - wdt / 2, x2 + wdt / 2, y2 + wdt / 2], fill=col)
    return x2, y2


def figure_sprite(pose, phase, accent, kind="person"):
    """Silhouette with rim light. Returns RGBA image with feet at bottom-centre (2x drawn, halved)."""
    S = 2
    w, h = 300 * S, 520 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, hip = w / 2, h - 210 * S
    if pose in ("walk", "run"):
        sw = (28 if pose == "walk" else 50) * math.sin(phase)
        lean = 0 if pose == "walk" else 14
        angs = (lean, 25 * math.sin(phase + math.pi) * (1.6 if pose == "run" else 1), -25 * math.sin(phase + math.pi),
                sw, -sw, 0)
    elif pose in ("squeeze", "sleep"):
        angs = None
    else:
        angs = POSES.get(pose, POSES["stand"])

    def draw(d, col, dx, dy):
        if angs is None:  # lying horizontal, head left
            y = h - 70 * S + dy
            d.rounded_rectangle([60 * S + dx, y - 70 * S, 290 * S + dx, y + 10 * S], 40 * S, fill=col)
            d.ellipse([0 * S + dx, y - 90 * S, 100 * S + dx, y + 10 * S], fill=col)
            if pose == "squeeze":
                d.line([60 * S + dx, y - 30 * S, -10 * S + dx, y - 40 * S], fill=col, width=20 * S)
            return
        lean, la, ra, ll, rl, hdy = angs
        top = hip - 170 * S
        sx = cx + 170 * S * math.sin(math.radians(lean))
        d.line([cx + dx, hip + dy, sx + dx, top + dy], fill=col, width=120 * S)  # torso
        d.ellipse([cx - 60 * S + dx, hip - 60 * S + dy, cx + 60 * S + dx, hip + 60 * S + dy], fill=col)
        hx, hy = sx, top - 62 * S + hdy * S
        d.ellipse([hx - 60 * S + dx, hy - 60 * S + dy, hx + 60 * S + dx, hy + 60 * S + dy], fill=col)
        for a in (la, ra):
            _limb(d, sx + dx, top + 10 * S + dy, a, 150 * S, 40 * S, col)
        for a in (ll, rl):
            _limb(d, cx + dx, hip + dy, a, 190 * S, 50 * S, col)
        if kind == "guard":  # peaked cap
            d.rectangle([hx - 58 * S + dx, hy - 70 * S + dy, hx + 58 * S + dx, hy - 40 * S + dy], fill=col)
            d.rectangle([hx - 20 * S + dx, hy - 44 * S + dy, hx + 80 * S + dx, hy - 32 * S + dy], fill=col)
        return hx, hy

    d = ImageDraw.Draw(im)
    draw(d, accent + (255,), 7 * S, -5 * S)       # rim light
    head = draw(d, INK + (255,), 0, 0)
    if head and pose != "sleep":                   # eyes
        hx, hy = head
        for ex in (-16, 16):
            d.ellipse([hx + (ex - 8 + 10) * S, hy - 12 * S, hx + (ex + 8 + 10) * S, hy + 8 * S], fill=WHITE + (255,))
    elif pose == "squeeze":
        y = h - 70 * S
        d.ellipse([34 * S, y - 46 * S, 50 * S, y - 26 * S], fill=WHITE + (255,))
    im = im.resize((w // S, h // S), Image.LANCZOS)
    return im


# ---------------------------------------------------------------- objects

def obj_sprite(kind, accent, extra=None):
    S = 2
    s = 420 * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    A = accent + (255,)
    G = (60, 64, 80, 255)
    L = (120, 124, 140, 255)
    K = INK + (255,)
    Wt = WHITE + (255,)
    if kind == "slot":       # cell door with glowing food slot
        d.rectangle([60 * S, 10 * S, 360 * S, 410 * S], fill=G, outline=L, width=8 * S)
        d.rectangle([110 * S, 250 * S, 310 * S, 290 * S], fill=A)
        for y in (60, 120):
            d.rectangle([110 * S, y * S, 310 * S, y * S + 20 * S], fill=L)
    elif kind == "bars":
        for x in range(30, 400, 60):
            d.rectangle([x * S, 10 * S, x * S + 24 * S, 410 * S], fill=L)
    elif kind == "wall":
        d.rectangle([0, 0, s, s], fill=(34, 36, 48, 255))
        for y in range(0, 420, 60):
            off = 0 if (y // 60) % 2 else 50
            for x in range(-off, 420, 100):
                d.rectangle([x * S + 3 * S, y * S + 3 * S, x * S + 97 * S, y * S + 57 * S], outline=(20, 22, 30, 255), width=4 * S)
    elif kind == "money":
        for i in range(4):
            o = i * 22 * S
            d.rounded_rectangle([40 * S + o, 150 * S - o, 330 * S + o, 300 * S - o], 14 * S, fill=(70, 150, 90, 255), outline=K, width=6 * S)
            d.ellipse([155 * S + o, 190 * S - o, 215 * S + o, 260 * S - o], outline=K, width=6 * S)
    elif kind == "clock":
        d.ellipse([40 * S, 40 * S, 380 * S, 380 * S], fill=Wt, outline=K, width=14 * S)
        d.line([210 * S, 210 * S, 210 * S, 90 * S], fill=K, width=14 * S)
        d.line([210 * S, 210 * S, 300 * S, 250 * S], fill=A, width=12 * S)
    elif kind == "train":
        d.rectangle([20 * S, 160 * S, 260 * S, 330 * S], fill=K)
        d.rectangle([180 * S, 90 * S, 260 * S, 180 * S], fill=K)
        d.rectangle([60 * S, 110 * S, 100 * S, 160 * S], fill=K)
        d.rectangle([270 * S, 180 * S, 410 * S, 330 * S], fill=(30, 30, 40, 255))
        for x in (60, 150, 230, 320, 380):
            d.ellipse([x * S - 30 * S, 300 * S, x * S + 30 * S, 360 * S], fill=L)
        d.rectangle([195 * S, 110 * S, 245 * S, 150 * S], fill=A)
    elif kind == "balloon":
        d.ellipse([60 * S, 0, 360 * S, 300 * S], fill=A)
        for x in (110, 210, 310):
            d.arc([x * S - 60 * S, 0, x * S + 60 * S, 300 * S], 0, 360, fill=shade(accent, 0.7) + (255,), width=6 * S)
        d.line([130 * S, 270 * S, 170 * S, 350 * S], fill=K, width=6 * S)
        d.line([290 * S, 270 * S, 250 * S, 350 * S], fill=K, width=6 * S)
        d.rectangle([160 * S, 350 * S, 260 * S, 410 * S], fill=K)
    elif kind == "box":
        d.rectangle([40 * S, 120 * S, 380 * S, 400 * S], fill=(150, 104, 60, 255), outline=K, width=10 * S)
        d.line([40 * S, 180 * S, 380 * S, 180 * S], fill=K, width=8 * S)
    elif kind == "rope":
        for y in range(0, 420, 40):
            d.ellipse([190 * S, y * S, 230 * S, y * S + 50 * S], outline=(210, 180, 120, 255), width=10 * S)
    elif kind == "window":
        d.rectangle([60 * S, 40 * S, 360 * S, 380 * S], fill=(30, 50, 90, 255), outline=L, width=14 * S)
        d.line([210 * S, 40 * S, 210 * S, 380 * S], fill=L, width=12 * S)
        d.line([60 * S, 210 * S, 360 * S, 210 * S], fill=L, width=12 * S)
    elif kind == "siren":
        d.rounded_rectangle([110 * S, 200 * S, 310 * S, 330 * S], 30 * S, fill=(220, 40, 40, 255))
        d.rectangle([80 * S, 320 * S, 340 * S, 370 * S], fill=K)
    elif kind == "car":
        d.rounded_rectangle([20 * S, 200 * S, 400 * S, 320 * S], 30 * S, fill=K)
        d.rounded_rectangle([90 * S, 120 * S, 320 * S, 220 * S], 30 * S, fill=K)
        d.rectangle([110 * S, 140 * S, 300 * S, 200 * S], fill=A)
        for x in (100, 320):
            d.ellipse([x * S - 45 * S, 280 * S, x * S + 45 * S, 370 * S], fill=L)
    elif kind == "bottle":  # ointment tube
        d.rounded_rectangle([150 * S, 80 * S, 270 * S, 380 * S], 30 * S, fill=Wt, outline=K, width=8 * S)
        d.rectangle([175 * S, 30 * S, 245 * S, 90 * S], fill=A)
        d.rectangle([150 * S, 200 * S, 270 * S, 250 * S], fill=A)
    elif kind == "tray":
        d.rounded_rectangle([20 * S, 220 * S, 400 * S, 280 * S], 16 * S, fill=L)
        for x in (90, 210, 330):
            d.ellipse([x * S - 45 * S, 170 * S, x * S + 45 * S, 240 * S], fill=Wt)
    elif kind == "zzz":
        f = font(F_BLACK, 140 * S)
        for i, (x, y) in enumerate(((80, 300), (190, 200), (300, 90))):
            d.text((x * S, y * S), "Z", font=f, fill=WHITE + (255,), anchor="mm")
    elif kind == "question":
        d.text((s / 2, s / 2), "?", font=font(F_BLACK, 360 * S), fill=A, anchor="mm", stroke_width=10 * S, stroke_fill=K)
    elif kind == "exclaim":
        d.text((s / 2, s / 2), "!", font=font(F_BLACK, 360 * S), fill=A, anchor="mm", stroke_width=10 * S, stroke_fill=K)
    elif kind == "helicopter":
        d.ellipse([100 * S, 160 * S, 330 * S, 300 * S], fill=K)
        d.rectangle([300 * S, 210 * S, 420 * S, 240 * S], fill=K)
        d.line([60 * S, 140 * S, 380 * S, 140 * S], fill=L, width=10 * S)
        d.line([215 * S, 140 * S, 215 * S, 170 * S], fill=K, width=12 * S)
        d.line([140 * S, 320 * S, 300 * S, 320 * S], fill=K, width=10 * S)
        d.ellipse([130 * S, 190 * S, 200 * S, 250 * S], fill=A)
    elif kind == "dog":
        d.ellipse([110 * S, 200 * S, 330 * S, 300 * S], fill=K)
        d.ellipse([280 * S, 130 * S, 380 * S, 230 * S], fill=K)
        d.polygon([(300 * S, 140 * S), (320 * S, 80 * S), (340 * S, 140 * S)], fill=K)
        for x in (140, 180, 270, 300):
            d.rectangle([x * S, 280 * S, x * S + 22 * S, 380 * S], fill=K)
        d.ellipse([340 * S, 160 * S, 356 * S, 176 * S], fill=Wt)
    else:
        d.ellipse([60 * S, 60 * S, 360 * S, 360 * S], fill=A)
    return im.resize((s // S, s // S), Image.LANCZOS)


obj_cached = lru_cache(maxsize=64)(obj_sprite)
fig_static = lru_cache(maxsize=64)(figure_sprite)


# ---------------------------------------------------------------- text sprites

@lru_cache(maxsize=64)
def text_sprite(text, size, color, stroke=0, stroke_col=INK, path=None):
    f = font(path or F_BLACK, size * 2)
    dd = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    b = dd.textbbox((0, 0), text, font=f, stroke_width=stroke * 2)
    w, h = b[2] - b[0] + 40, b[3] - b[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2), text, font=f, fill=tuple(color) + (255,), anchor="mm",
                            stroke_width=stroke * 2, stroke_fill=tuple(stroke_col) + (255,))
    return im.resize((max(1, w // 2), max(1, h // 2)), Image.LANCZOS)


def fit(sp, max_w):
    if sp.width <= max_w:
        return sp
    k = max_w / sp.width
    return sp.resize((int(sp.width * k), int(sp.height * k)), Image.LANCZOS)


def paste_c(dst, sp, x, y, k=1.0, alpha=1.0, rot=0.0):
    if k != 1.0:
        sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BILINEAR)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        sp = sp.copy()
        sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))


@lru_cache(maxsize=16)
def stamp_sprite(text):
    sp = text_sprite(text, 120, RED, 0, path=F_BLACK)
    pad = 30
    im = Image.new("RGBA", (sp.width + pad * 2, sp.height + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, im.width - 6, im.height - 6], 18, outline=RED + (255,), width=12)
    im.alpha_composite(sp, (pad, pad // 2))
    return im.rotate(-8, resample=Image.BICUBIC, expand=True)


# ---------------------------------------------------------------- shots

def shot_figure(sc, f, t, accent):
    img = set_image(sc.get("set", "prison"), accent).copy()
    gy = WH * 0.78
    for o in sc.get("objs", []):
        at = o.get("at", 0.0)
        if f < at:
            continue
        x, y = o.get("x", 0.5), o.get("y", 0.6)
        if o.get("path"):
            x, y = keyed(o["path"], f)
        k = back_out((f - at) / 0.12) * o.get("s", 1.0)
        bob = 6 * math.sin(t * 3) if o.get("float") else 0
        paste_c(img, obj_cached(o["kind"], accent), WW * x, WH * y + bob, k)
    for fg in sc.get("figs", []):
        x, y = fg.get("x", 0.5), fg.get("y", 0.78)
        if fg.get("path"):
            v = keyed(fg["path"], f)
            x = v[0]
            y = v[1] if len(v) > 1 else y
        pose = fg.get("pose", "stand")
        kind = fg.get("kind", "person")
        if pose in ("walk", "run"):
            sp = figure_sprite(pose, t * (7 if pose == "walk" else 12), accent, kind)
            y -= abs(math.sin(t * (7 if pose == "walk" else 12))) * 0.006
        else:
            sp = fig_static(pose, 0.0, accent, kind)
            sp = sp.resize((sp.width, int(sp.height * (1 + 0.012 * math.sin(t * 2.2)))), Image.BILINEAR)  # breathing
        if fg.get("flip"):
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        s = fg.get("s", 1.0) * 1.75
        sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.BILINEAR)
        img.alpha_composite(sp, (int(WW * x - sp.width / 2), int(WH * y - sp.height)))
    return img


def shot_big(sc, f, t, accent):
    img = Image.new("RGBA", (WW, WH), tuple(accent) + (255,))
    _halftone(img, (0, 0, 0), 46, step=30, r=7)
    d = ImageDraw.Draw(img)
    for i in range(-WH, WW, 140):  # speed stripes
        d.line([i + (t * 300) % 140, WH, i + WH * 0.6 + (t * 300) % 140, 0], fill=shade(accent, 0.85) + (255,), width=40)
    txt = sc.get("text", "")
    if sc.get("count"):
        a, b = sc["count"]
        v = a + (b - a) * ease(f / 0.6)
        num = f"{int(round(v)):,}"
        txt = sc.get("pre", "") + num + sc.get("post", "")
    sp = fit(text_sprite(txt, 300, WHITE, 14, INK), W - 160)
    k = back_out(f / 0.1) * (1 + 0.04 * f)
    paste_c(img, sp, WW / 2, WH * 0.40, k)
    if sc.get("sub"):
        ss = fit(text_sprite(sc["sub"].upper(), 84, INK, 0), W - 200)
        paste_c(img, ss, WW / 2, WH * 0.40 + sp.height * 0.62 + 40, back_out((f - 0.12) / 0.12) if f > 0.12 else 0.001)
    return img


def shot_route(sc, f, t, accent):
    img = blueprint_image().copy()
    d = ImageDraw.Draw(img)
    ox, oy, sw, sh = WW * 0.1, WH * 0.2, WW * 0.8, WH * 0.55
    P = lambda p: (ox + p[0] * sw, oy + p[1] * sh)
    for i, wl in enumerate(sc.get("walls", [])):
        k = ease((f - i * 0.04) / 0.15)
        if k <= 0:
            continue
        x0, y0 = P(wl[:2]); x1, y1 = P(wl[2:])
        d.rectangle([x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k], outline=WHITE + (255,), width=10)
    pts = [P(p) for p in sc.get("path", [])]
    if len(pts) > 1:
        seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        total = sum(seg)
        prog = total * ease((f - 0.15) / 0.7)
        done, cur = 0.0, pts[0]
        for (a, b), L in zip(zip(pts, pts[1:]), seg):
            if done >= prog:
                break
            u = min(1.0, (prog - done) / L)
            cur = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            n = int(L * u / 34)
            for j in range(n + 1):
                q = j / max(1, n) * u
                if j % 2 == 0:
                    p1 = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
                    q2 = min(u, q + 17 / L)
                    p2 = (a[0] + (b[0] - a[0]) * q2, a[1] + (b[1] - a[1]) * q2)
                    d.line([p1, p2], fill=accent + (255,), width=14)
            done += L
        r = 26 + 6 * math.sin(t * 10)
        d.ellipse([cur[0] - r, cur[1] - r, cur[0] + r, cur[1] + r], fill=accent + (255,), outline=WHITE + (255,), width=6)
        x, y = pts[-1]
        d.line([x - 40, y - 40, x + 40, y + 40], fill=RED + (255,), width=14)
        d.line([x - 40, y + 40, x + 40, y - 40], fill=RED + (255,), width=14)
    if sc.get("sub"):
        paste_c(img, fit(text_sprite(sc["sub"].upper(), 70, WHITE, 8), WW - 200), WW / 2, WH * 0.82)
    return img


def shot_versus(sc, f, t, accent):
    img = set_image("cell", accent).copy()
    d = ImageDraw.Draw(img)
    base = WH * 0.74
    for i, side in enumerate(("left", "right")):
        v = sc.get(side, {})
        cx = WW * (0.32 if i == 0 else 0.68)
        hh = WH * 0.5 * v.get("h", 0.5) * ease((f - 0.1 * i) / 0.25)
        col = tuple(accent) if i == 0 else (200, 200, 210)
        d.rectangle([cx - 130, base - hh, cx + 130, base], fill=col + (255,), outline=INK + (255,), width=8)
        if v.get("value"):
            paste_c(img, text_sprite(v["value"], 110, WHITE, 10), cx, base - hh - 80)
        if v.get("label"):
            paste_c(img, fit(text_sprite(v["label"].upper(), 60, WHITE, 6), 460), cx, base + 70)
    return img


SHOTS = {"figure": shot_figure, "big": shot_big, "route": shot_route, "versus": shot_versus}


# ---------------------------------------------------------------- captions, hook, progress

def caption_groups(words, n=3):
    groups, cur = [], []
    for i, w_ in enumerate(words):
        cur.append(w_)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w_["w"][-1] in ".?!,;:" or len(cur) == n or nxt is None or nxt["s"] - w_["e"] > 0.35:
            groups.append(cur)
            cur = []
    return groups


@lru_cache(maxsize=256)
def caption_img(words, active, accent):
    f = font(F_BLACK, 92 * 2)
    dd = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    widths = [dd.textbbox((0, 0), w_, font=f, stroke_width=20)[2] for w_ in words]
    gap = 34 * 2
    tw = sum(widths) + gap * (len(words) - 1)
    im = Image.new("RGBA", (tw + 80, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 40
    for i, (w_, ww) in enumerate(zip(words, widths)):
        col = tuple(accent) if i == active else WHITE
        d.text((x, 150), w_, font=f, fill=col + (255,), anchor="lm", stroke_width=20, stroke_fill=INK + (255,))
        x += ww + gap
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


def draw_captions(img, groups, t, accent, y=0.70):
    for gi, g in enumerate(groups):
        s = g[0]["s"]
        e = g[-1]["e"] + 0.12
        if gi + 1 < len(groups):
            e = min(e, groups[gi + 1][0]["s"])
        if s <= t < e:
            act = 0
            for i, w_ in enumerate(g):
                if t >= w_["s"]:
                    act = i
            words = tuple(x["w"].upper().strip(".,;:\"") for x in g)
            sp = fit(caption_img(words, act, tuple(accent)), W - 70)
            k = back_out((t - s) / 0.09, 1.4) if t - s < 0.09 else 1.0
            paste_c(img, sp, W / 2, H * y, max(0.6, k))
            return


@lru_cache(maxsize=4)
def hook_img(text, accent):
    words, lines, cur = text.upper().split(), [], ""
    f = font(F_BLACK, 96)
    dd = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    for w_ in words:
        tt = (cur + " " + w_).strip()
        if dd.textbbox((0, 0), tt, font=f)[2] > W - 200 and cur:
            lines.append(cur); cur = w_
        else:
            cur = tt
    lines.append(cur)
    lh = 112
    im = Image.new("RGBA", (W - 100, lh * len(lines) + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 28, fill=tuple(accent) + (255,), outline=INK + (255,), width=8)
    for i, ln in enumerate(lines):
        d.text((im.width / 2, 35 + lh * i + lh / 2), ln, font=f, fill=INK + (255,), anchor="mm")
    return im


def draw_hook(img, st, t, accent):
    txt, until = st.get("hook_text"), st.get("hook_until", 3.0)
    if not txt or t >= until:
        return
    k = back_out(t / 0.15)
    a = 1.0 if t < until - 0.2 else max(0.0, (until - t) / 0.2)
    paste_c(img, hook_img(txt, tuple(accent)), W / 2, H * 0.15, k, a, rot=-2 * (1 - min(1, t / 0.2)))


def draw_progress(img, t, dur, accent):
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 14, W, H], fill=(0, 0, 0, 160))
    d.rectangle([0, H - 14, W * min(1, t / dur), H], fill=tuple(accent) + (255,))


# ---------------------------------------------------------------- audio

def make_hits(duration, booms, path, sr=44100):
    n = int(duration * sr) + sr
    out = np.zeros(n)
    for b in booms:
        i0 = int(b * sr)
        L = min(int(0.9 * sr), n - i0)
        if L <= 0:
            continue
        x = np.arange(L) / sr
        out[i0:i0 + L] += 0.8 * np.sin(2 * np.pi * (70 - 30 * x) * x) * np.exp(-x * 5)
        out[i0:i0 + L] += 0.15 * np.random.default_rng(int(b * 100)).normal(0, 1, L) * np.exp(-x * 30)
    pcm = (np.clip(out * 0.8, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- render

def render(story_path, out_path):
    story_path = Path(story_path)
    base = story_path.parent
    st = json.loads(story_path.read_text())
    accent = tuple(st.get("accent", (255, 128, 32)))
    scenes = st["scenes"]
    duration = scenes[-1]["end"] + st.get("tail", 0.6)
    scenes[-1]["end"] = duration
    work = base / "_render"
    work.mkdir(exist_ok=True)
    groups = caption_groups(st["words"])
    pops, booms = [], []
    for sc in scenes:
        d_ = sc["end"] - sc["start"]
        pops.append(sc["start"])
        for o in sc.get("objs", []):
            pops.append(sc["start"] + o.get("at", 0) * d_)
        if sc.get("stamp"):
            booms.append(sc["start"] + sc.get("stamp_at", 0.4) * d_)
        if sc.get("hit"):
            booms.append(sc["start"])
    cartoon.make_bed(duration, [], pops, work / "bed.wav")
    make_hits(duration, booms, work / "sfx.wav")
    cmd = [cartoon.ffmpeg_exe(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(base / st["voice"]), "-i", str(work / "bed.wav"), "-i", str(work / "sfx.wav"),
           "-filter_complex",
           "[1:a]aresample=44100,apad[a1];[2:a]volume=0.18[a2];[3:a]volume=0.5[a3];"
           "[a1][a2][a3]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]",
           "-map", "0:v", "-map", "[a]", "-t", f"{duration:.2f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_path)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(duration * FPS)
    si = 0
    rnd = random.Random(7)
    for fi in range(n):
        t = fi / FPS
        while si + 1 < len(scenes) and t >= scenes[si]["end"]:
            si += 1
        sc = scenes[si]
        lt = t - sc["start"]
        dur = max(0.01, sc["end"] - sc["start"])
        f = lt / dur
        world = SHOTS[sc.get("shot", "figure")](sc, f, t, accent)
        if sc.get("stamp") and f >= sc.get("stamp_at", 0.4):
            u = (f - sc.get("stamp_at", 0.4)) * dur
            k = 1.0 + max(0.0, 0.6 * (1 - u / 0.12))
            paste_c(world, stamp_sprite(sc["stamp"]), WW * 0.5, WH * 0.30, k)
        # camera: slam-in punch + tilt settle, then constant drift; shake on hits
        z = 1.0 + 0.06 * ease(f) + 0.18 * max(0.0, 1 - lt / 0.22) ** 2
        rot = 2.5 * max(0.0, 1 - lt / 0.25) ** 2 * (1 if si % 2 else -1)
        cx = WW / 2 + (W * 0.03) * math.sin(t * 0.7 + si)
        cy = WH / 2 + (H * 0.015) * math.cos(t * 0.5 + si)
        if (sc.get("hit") and lt < 0.45) or (sc.get("stamp") and 0 <= (f - sc.get("stamp_at", 0.4)) * dur < 0.25):
            cx += rnd.uniform(-18, 18); cy += rnd.uniform(-18, 18)
        cw, ch = W / z, H / z
        if rot:
            world = world.rotate(rot, resample=Image.BILINEAR, center=(cx, cy))
        img = world.transform((W, H), Image.AFFINE, (cw / W, 0, cx - cw / 2, 0, ch / H, cy - ch / 2),
                              resample=Image.BILINEAR)
        if lt < 0.06:  # flash on cut
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lt / 0.06))))
            img.alpha_composite(fl)
        draw_hook(img, st, t, accent)
        cy_ = 0.70 if sc.get("shot", "figure") == "big" else st.get("caption_y", 0.70)
        draw_captions(img, groups, t, accent, sc.get("cap_y", cy_))
        draw_progress(img, t, duration, accent)
        ff.stdin.write(img.convert("RGB").tobytes())
        if fi % 300 == 0:
            print(f"frame {fi}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        sys.exit("ffmpeg failed")
    print("wrote", out_path)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
