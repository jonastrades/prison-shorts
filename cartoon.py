#!/usr/bin/env python3
"""Code-drawn cartoon Short renderer (1080x1920). No image services needed.

A story file (JSON) describes scenes; each scene picks a set ("bg"), characters, props,
an optional speech bubble and overlay text. Narration audio + word timings drive captions.

Usage: python cartoon.py story.json out.mp4
"""
import json, math, random, subprocess, sys, wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 2                       # supersampling for smooth edges
WORLD = (int(W * 1.12), int(H * 1.12))  # world canvas, camera crops into it
HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
F_HEAVY = str(FONTS / "InterDisplay-Black.otf")
F_XB = str(FONTS / "Inter-ExtraBold.otf")
F_MONO = str(FONTS / "JetBrainsMono-Bold.ttf")
INK = (28, 24, 30)
SKIN = [(246, 214, 178), (229, 190, 150), (196, 148, 108), (150, 104, 72), (112, 76, 52)]


def font(p, s):
    return ImageFont.truetype(p, s)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def vgrad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a
    return Image.fromarray(np.repeat(arr, w, 1).astype(np.uint8), "RGB")


def down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


# =====================================================================
# Characters
# =====================================================================
OUTFITS = {
    "prisoner": {"body": (240, 120, 40), "stripe": None, "hat": None},
    "striped": {"body": (235, 235, 230), "stripe": (40, 40, 45), "hat": None},
    "guard": {"body": (52, 72, 120), "stripe": None, "hat": "cap"},
    "agent": {"body": (48, 48, 56), "stripe": None, "hat": "fedora"},
    "police": {"body": (30, 50, 90), "stripe": None, "hat": "police"},
    "thief": {"body": (36, 36, 40), "stripe": None, "hat": "beanie"},
    "civilian": {"body": (110, 140, 90), "stripe": None, "hat": None},
    "suit": {"body": (70, 60, 90), "stripe": None, "hat": None},
}


@lru_cache(maxsize=256)
def character_sprite(outfit="prisoner", skin=0, hair="short", hair_color=(60, 40, 30),
                     mood="neutral", mouth="closed", eyes="open", pose="down", tag="", scale=1.0, facing="right"):
    """Return RGBA sprite (1x) ~ 400x900 * scale. Feet at bottom center."""
    s = SS
    cw, ch = 400 * s, 920 * s
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = OUTFITS[outfit]
    sk = SKIN[skin % len(SKIN)]
    lw = 7 * s
    cx = 200 * s

    def P(x, y):
        return (x * s, y * s)

    # legs
    for lx in (172, 228):
        d.line([P(lx, 600), P(lx + (lx - 200) * 0.25, 860)], fill=INK, width=lw)
        fx = lx + (lx - 200) * 0.25
        d.ellipse([P(fx - 26 + (8 if lx > 200 else -8), 846), P(fx + 26 + (8 if lx > 200 else -8), 880)], fill=INK)
    # arms (behind body when down)
    arm_sets = {
        "down": [((128, 400), (88, 560)), ((272, 400), (312, 560))],
        "up": [((128, 400), (60, 250)), ((272, 400), (340, 250))],
        "point": [((128, 400), (88, 560)), ((272, 400), (380, 330))],
        "hips": [((128, 400), (80, 480), (130, 540)), ((272, 400), (320, 480), (270, 540))],
        "hold": [((128, 400), (150, 520)), ((272, 400), (250, 520))],
    }
    arms = arm_sets.get(pose, arm_sets["down"])
    for arm in arms:
        d.line([P(*pt) for pt in arm], fill=INK, width=lw, joint="curve")
        hx, hy = arm[-1]
        d.ellipse([P(hx - 16, hy - 16), P(hx + 16, hy + 16)], fill=sk, outline=INK, width=4 * s)
    # body (bean)
    body_box = [P(118, 330), P(282, 620)]
    body = Image.new("L", im.size, 0)
    ImageDraw.Draw(body).rounded_rectangle(body_box, radius=80 * s, fill=255)
    fill = Image.new("RGBA", im.size, o["body"] + (255,))
    if o["stripe"]:
        fd = ImageDraw.Draw(fill)
        for y in range(330, 640, 44):
            fd.rectangle([P(0, y), P(400, y + 20)], fill=o["stripe"] + (255,))
    # soft shading on right side
    shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shade).rounded_rectangle([P(215, 330), P(282, 620)], radius=70 * s, fill=(0, 0, 0, 40))
    fill.alpha_composite(shade)
    im.paste(fill, (0, 0), body)
    d.rounded_rectangle(body_box, radius=80 * s, outline=INK, width=lw)
    if outfit in ("agent", "suit", "police", "guard"):
        d.polygon([P(200, 340), P(186, 380), P(200, 470), P(214, 380)], fill=(170, 30, 40) if outfit != "guard" else (20, 30, 60))
    if outfit in ("guard", "police"):
        d.regular_polygon((cx - 45 * s, 400 * s, 14 * s), 5, fill=(240, 200, 60))
    # head
    hx, hy, r = 200, 215, 108
    d.ellipse([P(hx - r, hy - r), P(hx + r, hy + r)], fill=sk, outline=INK, width=lw)
    # hair
    hc = tuple(hair_color)
    if hair == "short":
        d.chord([P(hx - r + 4, hy - r + 4), P(hx + r - 4, hy + r - 30)], 190, 350, fill=hc)
    elif hair == "slick":
        d.chord([P(hx - r + 2, hy - r + 2), P(hx + r - 2, hy + r - 10)], 180, 360, fill=hc)
        d.arc([P(hx - 60, hy - 100), P(hx + 80, hy - 30)], 200, 340, fill=mix(hc, (255, 255, 255), 0.3), width=5 * s)
    elif hair == "bald":
        d.arc([P(hx - 60, hy - 90), P(hx - 10, hy - 50)], 200, 300, fill=(255, 255, 255), width=5 * s)
    elif hair == "curly":
        for a in range(190, 350, 20):
            ax = hx + (r - 10) * math.cos(math.radians(a))
            ay = hy + (r - 10) * math.sin(math.radians(a))
            d.ellipse([P(ax - 30, ay - 30), P(ax + 30, ay + 30)], fill=hc)
    # hats
    hat = o["hat"]
    if hat == "cap":
        d.chord([P(hx - r - 4, hy - r - 20), P(hx + r + 4, hy + 40)], 180, 360, fill=(40, 56, 100), outline=INK, width=5 * s)
        d.rounded_rectangle([P(hx - r - 10, hy - 30), P(hx + r + 40, hy - 6)], 10 * s, fill=(25, 30, 50))
        d.regular_polygon((hx * s, (hy - 70) * s, 14 * s), 6, fill=(240, 200, 60))
    elif hat == "police":
        d.rounded_rectangle([P(hx - r + 5, hy - r - 30), P(hx + r - 5, hy - 40)], 20 * s, fill=(20, 30, 60), outline=INK, width=5 * s)
        d.rounded_rectangle([P(hx - r - 10, hy - 48), P(hx + r + 30, hy - 28)], 10 * s, fill=(15, 15, 20))
    elif hat == "fedora":
        d.ellipse([P(hx - r - 40, hy - 70), P(hx + r + 40, hy - 40)], fill=(40, 38, 44), outline=INK, width=4 * s)
        d.rounded_rectangle([P(hx - 70, hy - r - 50), P(hx + 70, hy - 50)], 30 * s, fill=(40, 38, 44), outline=INK, width=4 * s)
        d.rectangle([P(hx - 70, hy - 80), P(hx + 70, hy - 62)], fill=(120, 30, 40))
    elif hat == "beanie":
        d.chord([P(hx - r - 2, hy - r - 10), P(hx + r + 2, hy + 30)], 180, 360, fill=(30, 30, 34), outline=INK, width=5 * s)
        d.rounded_rectangle([P(hx - r - 4, hy - 30), P(hx + r + 4, hy - 4)], 10 * s, fill=(45, 45, 50))
    # eyes
    for ex in (hx - 36, hx + 36):
        if eyes == "open":
            d.ellipse([P(ex - 9, hy - 2), P(ex + 9, hy + 24)], fill=INK)
            d.ellipse([P(ex - 3, hy + 2), P(ex + 3, hy + 9)], fill=(255, 255, 255))
        elif eyes == "wide":
            d.ellipse([P(ex - 20, hy - 10), P(ex + 20, hy + 30)], fill=(255, 255, 255), outline=INK, width=4 * s)
            d.ellipse([P(ex - 8, hy + 2), P(ex + 8, hy + 20)], fill=INK)
        else:  # closed / blink
            d.arc([P(ex - 14, hy + 2), P(ex + 14, hy + 22)], 200, 340, fill=INK, width=5 * s)
    # brows
    bw = 5 * s
    if mood == "angry":
        d.line([P(hx - 54, hy - 22), P(hx - 18, hy - 8)], fill=INK, width=bw)
        d.line([P(hx + 54, hy - 22), P(hx + 18, hy - 8)], fill=INK, width=bw)
    elif mood == "worried":
        d.line([P(hx - 54, hy - 10), P(hx - 18, hy - 24)], fill=INK, width=bw)
        d.line([P(hx + 54, hy - 10), P(hx + 18, hy - 24)], fill=INK, width=bw)
    elif mood == "sly":
        d.line([P(hx - 54, hy - 14), P(hx - 18, hy - 14)], fill=INK, width=bw)
        d.line([P(hx + 54, hy - 26), P(hx + 18, hy - 12)], fill=INK, width=bw)
    elif mood == "shock":
        d.arc([P(hx - 58, hy - 44), P(hx - 14, hy - 10)], 200, 340, fill=INK, width=bw)
        d.arc([P(hx + 14, hy - 44), P(hx + 58, hy - 10)], 200, 340, fill=INK, width=bw)
    # cheeks
    d.ellipse([P(hx - 78, hy + 34), P(hx - 50, hy + 50)], fill=mix(sk, (230, 110, 110), 0.45))
    d.ellipse([P(hx + 50, hy + 34), P(hx + 78, hy + 50)], fill=mix(sk, (230, 110, 110), 0.45))
    # mouth
    my = hy + 60
    if mouth == "open":
        d.ellipse([P(hx - 22, my - 12), P(hx + 22, my + 26)], fill=(80, 20, 30), outline=INK, width=4 * s)
        d.ellipse([P(hx - 12, my + 8), P(hx + 12, my + 22)], fill=(220, 90, 100))
    elif mood in ("sly", "neutral") and mouth == "closed":
        d.arc([P(hx - 24, my - 16), P(hx + 24, my + 10)], 20, 160, fill=INK, width=5 * s) if mood == "sly" else \
            d.line([P(hx - 18, my), P(hx + 18, my)], fill=INK, width=5 * s)
    elif mood in ("worried", "angry"):
        d.arc([P(hx - 22, my), P(hx + 22, my + 24)], 200, 340, fill=INK, width=5 * s)
    elif mood == "shock":
        d.ellipse([P(hx - 12, my - 6), P(hx + 12, my + 22)], fill=(80, 20, 30), outline=INK, width=4 * s)
    else:
        d.arc([P(hx - 24, my - 16), P(hx + 24, my + 10)], 20, 160, fill=INK, width=5 * s)
    if facing == "left":
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        d = ImageDraw.Draw(im)
    if outfit in ("prisoner", "striped") and tag:
        d.rectangle([P(160, 420), P(240, 460)], fill=(250, 250, 245), outline=INK, width=3 * s)
        d.text(P(200, 440), tag, font=font(F_MONO, 26 * s), fill=INK, anchor="mm")
    out = down(im)
    if scale != 1.0:
        out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    return out


# =====================================================================
# Props
# =====================================================================
@lru_cache(maxsize=64)
def prop_sprite(kind, scale=1.0):
    s = SS
    im = Image.new("RGBA", (500 * s, 500 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda x, y: (x * s, y * s)
    lw = 7 * s
    if kind == "spoon":
        d.ellipse([P(180, 40), P(320, 230)], fill=(200, 205, 215), outline=INK, width=lw)
        d.ellipse([P(215, 80), P(260, 160)], fill=(240, 244, 250))
        d.rounded_rectangle([P(232, 220), P(268, 470)], 16 * s, fill=(200, 205, 215), outline=INK, width=lw)
    elif kind == "drill":
        d.rounded_rectangle([P(60, 170), P(300, 330)], 40 * s, fill=(110, 130, 110), outline=INK, width=lw)
        for x in range(90, 280, 30):
            d.line([P(x, 190), P(x, 310)], fill=(80, 95, 80), width=4 * s)
        d.rectangle([P(300, 230), P(460, 270)], fill=(200, 205, 215), outline=INK, width=lw)
        d.polygon([P(460, 225), P(495, 250), P(460, 275)], fill=(200, 205, 215), outline=INK)
        d.line([P(120, 330), P(80, 440)], fill=INK, width=10 * s)
    elif kind == "dummy_head":
        d.ellipse([P(140, 120), P(360, 360)], fill=(232, 200, 170), outline=INK, width=lw)
        d.chord([P(140, 110), P(360, 330)], 180, 360, fill=(70, 50, 35))
        d.arc([P(195, 230), P(235, 260)], 200, 340, fill=INK, width=5 * s)
        d.arc([P(265, 230), P(305, 260)], 200, 340, fill=INK, width=5 * s)
        d.line([P(230, 300), P(270, 300)], fill=INK, width=5 * s)
        d.rounded_rectangle([P(60, 330), P(440, 420)], 30 * s, fill=(200, 200, 210), outline=INK, width=lw)
    elif kind == "raft":
        d.ellipse([P(20, 260), P(480, 420)], fill=(230, 190, 60), outline=INK, width=lw)
        d.ellipse([P(70, 285), P(430, 380)], fill=(200, 160, 40), outline=INK, width=4 * s)
        for x in (120, 200, 280, 360):
            d.line([P(x, 270), P(x - 20, 410)], fill=(160, 120, 30), width=4 * s)
    elif kind == "raincoat":
        d.polygon([P(150, 80), P(350, 80), P(420, 440), P(80, 440)], fill=(230, 190, 60), outline=INK)
        d.line([P(250, 90), P(250, 440)], fill=INK, width=5 * s)
        d.polygon([P(150, 80), P(90, 260), P(120, 270), P(170, 150)], fill=(210, 170, 50), outline=INK)
        d.polygon([P(350, 80), P(410, 260), P(380, 270), P(330, 150)], fill=(210, 170, 50), outline=INK)
    elif kind == "letter":
        d.polygon([P(40, 60), P(460, 40), P(470, 460), P(50, 470)], fill=(245, 238, 220), outline=INK)
        for i, y in enumerate(range(110, 430, 42)):
            d.line([P(90, y), P(410 - (i % 3) * 40, y - 4)], fill=(90, 90, 120), width=5 * s)
    elif kind == "diamond":
        d.polygon([P(250, 420), P(70, 200), P(150, 110), P(350, 110), P(430, 200)], fill=(170, 230, 250), outline=INK)
        d.line([P(70, 200), P(430, 200)], fill=INK, width=5 * s)
        d.line([P(150, 110), P(250, 420), P(350, 110)], fill=INK, width=4 * s)
    elif kind == "money":
        for i in range(4):
            y = 300 - i * 50
            d.rounded_rectangle([P(80, y), P(420, y + 70)], 10 * s, fill=(110, 170, 90), outline=INK, width=5 * s)
            d.ellipse([P(220, y + 15), P(280, y + 55)], outline=(60, 110, 50), width=5 * s)
    elif kind == "helicopter":
        d.ellipse([P(100, 180), P(330, 330)], fill=(220, 60, 50), outline=INK, width=lw)
        d.ellipse([P(230, 200), P(320, 280)], fill=(170, 220, 240), outline=INK, width=5 * s)
        d.rectangle([P(20, 240), P(110, 260)], fill=(220, 60, 50), outline=INK)
        d.line([P(60, 150), P(400, 150)], fill=INK, width=10 * s)
        d.line([P(215, 150), P(215, 180)], fill=INK, width=10 * s)
        d.line([P(130, 360), P(320, 360)], fill=INK, width=8 * s)
    elif kind == "shovel":
        d.line([P(250, 40), P(250, 330)], fill=(140, 100, 60), width=16 * s)
        d.polygon([P(190, 320), P(310, 320), P(300, 440), P(250, 470), P(200, 440)], fill=(170, 175, 185), outline=INK)
    elif kind == "key":
        d.ellipse([P(60, 160), P(220, 320)], outline=(220, 180, 50), width=24 * s)
        d.rectangle([P(210, 225), P(440, 255)], fill=(220, 180, 50))
        d.rectangle([P(380, 255), P(400, 300)], fill=(220, 180, 50))
        d.rectangle([P(420, 255), P(440, 290)], fill=(220, 180, 50))
    elif kind == "question":
        d.text(P(250, 250), "?", font=font(F_HEAVY, 420 * s), fill=(255, 200, 40), anchor="mm", stroke_width=10 * s, stroke_fill=INK)
    out = down(im)
    if scale != 1.0:
        out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    return out


# =====================================================================
# Sets (backgrounds) drawn at world size
# =====================================================================
def _stars(d, w, h, n, seed=1):
    rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.randrange(w), rng.randrange(int(h * 0.45))
        r = rng.choice([1, 1, 2, 3]) * SS
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230))


def _waves(d, w, y0, y1, col, seed=2):
    rng = random.Random(seed)
    for _ in range(int((y1 - y0) / (14 * SS))):
        y = rng.randrange(y0, y1)
        x = rng.randrange(-100, w)
        L = rng.randrange(60, 220) * SS
        d.arc([x, y, x + L, y + 30 * SS], 200, 340, fill=col, width=4 * SS)


def _brick_wall(d, w, h, base, mortar, y0=0, y1=None, bw=180, bh=70):
    y1 = y1 or h
    d.rectangle([0, y0, w, y1], fill=mortar)
    rng = random.Random(5)
    for row, y in enumerate(range(y0, y1, bh * SS)):
        off = (bw * SS // 2) if row % 2 else 0
        for x in range(-off, w, bw * SS):
            c = mix(base, (0, 0, 0), rng.random() * 0.15)
            d.rounded_rectangle([x + 4 * SS, y + 4 * SS, x + bw * SS - 4 * SS, y + bh * SS - 4 * SS], 6 * SS, fill=c)


@lru_cache(maxsize=32)
def background(kind):
    w, h = WORLD[0] * SS, WORLD[1] * SS
    if kind in ("island_night", "bay_night"):
        im = vgrad(w, h, (12, 18, 48), (40, 60, 110))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 220)
        d.ellipse([w * 0.70, h * 0.08, w * 0.70 + 180 * SS, h * 0.08 + 180 * SS], fill=(250, 245, 210))
        d.ellipse([w * 0.70 + 40 * SS, h * 0.08 - 10 * SS, w * 0.70 + 220 * SS, h * 0.08 + 170 * SS], fill=(22, 30, 64))
        sea_y = int(h * (0.52 if kind == "island_night" else 0.42))
        sea = vgrad(w, h - sea_y, (20, 50, 90), (8, 22, 45))
        im.paste(sea, (0, sea_y))
        d = ImageDraw.Draw(im)
        if kind == "island_night":
            # rock
            d.polygon([(w * 0.05, sea_y + 20 * SS), (w * 0.15, sea_y - 160 * SS), (w * 0.45, sea_y - 220 * SS),
                       (w * 0.80, sea_y - 170 * SS), (w * 0.97, sea_y + 20 * SS)], fill=(58, 62, 58), outline=INK)
            # cellhouse
            d.rectangle([w * 0.22, sea_y - 420 * SS, w * 0.72, sea_y - 190 * SS], fill=(196, 190, 170), outline=INK, width=6 * SS)
            d.rectangle([w * 0.22, sea_y - 450 * SS, w * 0.72, sea_y - 410 * SS], fill=(160, 150, 130), outline=INK, width=6 * SS)
            for i in range(9):
                x = w * 0.25 + i * (w * 0.47 / 9)
                for j in range(3):
                    y = sea_y - 390 * SS + j * 65 * SS
                    lit = (i * 7 + j * 3) % 5 == 0
                    d.rectangle([x, y, x + 32 * SS, y + 40 * SS], fill=(255, 220, 120) if lit else (60, 60, 70))
            # lighthouse
            lx = w * 0.80
            d.polygon([(lx - 40 * SS, sea_y - 170 * SS), (lx + 40 * SS, sea_y - 170 * SS), (lx + 22 * SS, sea_y - 560 * SS), (lx - 22 * SS, sea_y - 560 * SS)],
                      fill=(225, 220, 205), outline=INK)
            d.rectangle([lx - 36 * SS, sea_y - 610 * SS, lx + 36 * SS, sea_y - 560 * SS], fill=(255, 230, 140), outline=INK, width=5 * SS)
            d.polygon([(lx - 44 * SS, sea_y - 610 * SS), (lx + 44 * SS, sea_y - 610 * SS), (lx, sea_y - 660 * SS)], fill=(150, 40, 40), outline=INK)
        _waves(d, w, sea_y + 30 * SS, h, (70, 110, 160))
        return down(im)
    if kind == "cell":
        im = Image.new("RGB", (w, h), (120, 128, 118))
        d = ImageDraw.Draw(im)
        _brick_wall(d, w, h, (150, 156, 140), (110, 116, 104), 0, int(h * 0.80))
        d.rectangle([0, h * 0.80, w, h], fill=(90, 86, 80))
        d.line([0, h * 0.80, w, h * 0.80], fill=INK, width=8 * SS)
        # bed
        d.rounded_rectangle([w * 0.04, h * 0.68, w * 0.46, h * 0.80], 20 * SS, fill=(200, 200, 195), outline=INK, width=6 * SS)
        d.rectangle([w * 0.04, h * 0.77, w * 0.46, h * 0.82], fill=(90, 90, 100), outline=INK, width=6 * SS)
        # sink + vent
        d.rounded_rectangle([w * 0.66, h * 0.64, w * 0.86, h * 0.70], 16 * SS, fill=(235, 235, 235), outline=INK, width=6 * SS)
        d.rectangle([w * 0.74, h * 0.70, w * 0.78, h * 0.80], fill=(180, 180, 185), outline=INK, width=5 * SS)
        d.rectangle([w * 0.70, h * 0.72, w * 0.82, h * 0.80], fill=(70, 72, 70), outline=INK, width=5 * SS)
        for x in np.linspace(w * 0.71, w * 0.81, 8):
            d.line([x, h * 0.72, x, h * 0.77], fill=(150, 150, 150), width=4 * SS)
        # lamp glow
        glow = Image.new("L", (w, h), 0)
        ImageDraw.Draw(glow).ellipse([w * 0.2, -h * 0.2, w * 0.9, h * 0.58], fill=90)
        glow = glow.filter(ImageFilter.GaussianBlur(120 * SS))
        im = Image.composite(Image.new("RGB", (w, h), (255, 230, 170)), im, glow)
        return down(im)
    if kind == "cell_block":
        im = Image.new("RGB", (w, h), (90, 96, 92))
        d = ImageDraw.Draw(im)
        for tier in range(3):
            y = int(h * (0.10 + tier * 0.2))
            d.rectangle([0, y, w, y + 30 * SS], fill=(60, 64, 62), outline=INK, width=4 * SS)
            for x in range(0, w, 220 * SS):
                d.rectangle([x + 10 * SS, y + 40 * SS, x + 200 * SS, y + h * 0.18], fill=(40, 42, 44))
                for bx in range(x + 20 * SS, x + 200 * SS, 26 * SS):
                    d.line([bx, y + 40 * SS, bx, y + h * 0.18], fill=(150, 155, 150), width=6 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(150, 140, 120))
        d.line([0, h * 0.80, w, h * 0.80], fill=INK, width=8 * SS)
        return down(im)
    if kind == "corridor":
        im = vgrad(w, h, (30, 32, 36), (60, 62, 60))
        d = ImageDraw.Draw(im)
        for i, x in enumerate(np.linspace(w * 0.05, w * 0.95, 7)):
            d.rectangle([x - 20 * SS, 0, x + 20 * SS, h], fill=(80 + i * 6, 70, 60), outline=INK, width=4 * SS)
        for y in np.linspace(h * 0.1, h * 0.6, 5):
            d.rectangle([0, y, w, y + 28 * SS], fill=(110, 90, 70), outline=INK, width=4 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(50, 48, 46))
        return down(im)
    if kind == "roof":
        im = vgrad(w, h, (12, 18, 48), (35, 50, 95))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 160, 9)
        d.rectangle([0, h * 0.80, w, h], fill=(110, 104, 96))
        d.line([0, h * 0.80, w, h * 0.80], fill=INK, width=8 * SS)
        d.rectangle([w * 0.80, h * 0.40, w * 0.84, h], fill=(90, 90, 96), outline=INK, width=5 * SS)
        d.rounded_rectangle([w * 0.10, h * 0.56, w * 0.30, h * 0.66], 10 * SS, fill=(140, 134, 124), outline=INK, width=6 * SS)
        return down(im)
    if kind == "office":
        im = Image.new("RGB", (w, h), (176, 160, 130))
        d = ImageDraw.Draw(im)
        for x in range(0, w, 90 * SS):
            d.line([x, 0, x, h * 0.80], fill=(160, 144, 116), width=6 * SS)
        d.rectangle([w * 0.10, h * 0.12, w * 0.48, h * 0.34], fill=(240, 236, 220), outline=INK, width=6 * SS)
        d.text((w * 0.29, h * 0.23), "FBI", font=font(F_HEAVY, 120 * SS), fill=(30, 50, 110), anchor="mm")
        d.rectangle([w * 0.62, h * 0.30, w * 0.88, h * 0.80], fill=(110, 116, 120), outline=INK, width=6 * SS)
        for y in np.linspace(h * 0.34, h * 0.62, 4):
            d.rectangle([w * 0.66, y, w * 0.84, y + 50 * SS], fill=(140, 146, 150), outline=INK, width=4 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(110, 80, 60))
        d.line([0, h * 0.80, w, h * 0.80], fill=INK, width=8 * SS)
        return down(im)
    if kind == "desk":
        im = vgrad(w, h, (70, 50, 40), (40, 28, 22))
        d = ImageDraw.Draw(im)
        lamp = Image.new("L", (w, h), 0)
        ImageDraw.Draw(lamp).ellipse([w * 0.1, h * 0.2, w * 0.9, h * 0.8], fill=140)
        lamp = lamp.filter(ImageFilter.GaussianBlur(160 * SS))
        im = Image.composite(Image.new("RGB", (w, h), (230, 190, 130)), im, lamp)
        return down(im)
    if kind == "vault":
        im = vgrad(w, h, (60, 64, 70), (30, 32, 36))
        d = ImageDraw.Draw(im)
        cx, cy, r = w * 0.5, h * 0.40, w * 0.36
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 156, 162), outline=INK, width=10 * SS)
        d.ellipse([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], fill=(120, 126, 132), outline=INK, width=8 * SS)
        for a in range(0, 360, 60):
            x2, y2 = cx + r * 0.6 * math.cos(math.radians(a)), cy + r * 0.6 * math.sin(math.radians(a))
            d.line([cx, cy, x2, y2], fill=INK, width=18 * SS)
        d.ellipse([cx - 60 * SS, cy - 60 * SS, cx + 60 * SS, cy + 60 * SS], fill=(200, 170, 60), outline=INK, width=8 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(80, 80, 86))
        return down(im)
    if kind == "yard":
        im = vgrad(w, h, (120, 170, 220), (200, 220, 230))
        d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.40, w, h * 0.66], fill=(170, 160, 140), outline=INK, width=6 * SS)
        for x in range(0, w, 60 * SS):
            d.line([x, h * 0.34, x, h * 0.40], fill=(80, 80, 80), width=4 * SS)
        d.line([0, h * 0.34, w, h * 0.34], fill=(80, 80, 80), width=4 * SS)
        for x in range(0, w, 40 * SS):
            d.line([x, h * 0.33, x + 20 * SS, h * 0.35], fill=(120, 120, 120), width=3 * SS)
        d.rectangle([w * 0.78, h * 0.12, w * 0.92, h * 0.40], fill=(150, 140, 120), outline=INK, width=6 * SS)
        d.rectangle([w * 0.75, h * 0.08, w * 0.95, h * 0.14], fill=(100, 90, 80), outline=INK, width=6 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(150, 130, 90))
        return down(im)
    if kind == "tunnel":
        im = Image.new("RGB", (w, h), (70, 50, 35))
        d = ImageDraw.Draw(im)
        cx, cy = w / 2, h * 0.45
        for i in range(10, 0, -1):
            r = i * w * 0.07
            d.ellipse([cx - r, cy - r * 1.2, cx + r, cy + r * 1.2], fill=mix((120, 90, 60), (10, 8, 6), 1 - i / 10))
        for i in range(12):
            y = cy + (i - 6) * 120 * SS
            d.line([cx - w * 0.5, y, cx + w * 0.5, y], fill=(90, 70, 50), width=3 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(80, 60, 40))
        return down(im)
    if kind == "street_night":
        im = vgrad(w, h, (20, 24, 50), (60, 60, 90))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 60, 4)
        rng = random.Random(8)
        x = 0
        while x < w:
            bw_ = rng.randrange(180, 320) * SS
            bh_ = rng.randrange(int(h * 0.25), int(h * 0.55))
            d.rectangle([x, h * 0.80 - bh_, x + bw_, h * 0.80], fill=mix((40, 44, 70), (0, 0, 0), rng.random() * 0.4), outline=INK, width=4 * SS)
            for wy in range(int(h * 0.80 - bh_ + 30 * SS), int(h * 0.68), 70 * SS):
                for wx in range(x + 24 * SS, x + bw_ - 30 * SS, 60 * SS):
                    if rng.random() < 0.35:
                        d.rectangle([wx, wy, wx + 28 * SS, wy + 36 * SS], fill=(255, 215, 120))
            x += bw_ + 10 * SS
        d.rectangle([0, h * 0.80, w, h], fill=(50, 50, 56))
        return down(im)
    if kind == "black":
        return Image.new("RGB", WORLD, (10, 10, 14))
    raise ValueError(f"unknown set {kind}")


# =====================================================================
# Speech bubble / text
# =====================================================================
def text_size(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0], b[3] - b[1]


def wrap(d, s, f, max_w):
    lines, cur = [], ""
    for w_ in s.split():
        t = (cur + " " + w_).strip()
        if text_size(d, t, f)[0] <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


@lru_cache(maxsize=64)
def bubble_sprite(text, tail_x_frac=0.5):
    f = font(F_XB, 56 * SS)
    dd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines = wrap(dd, text, f, 640 * SS)
    lh = 70 * SS
    tw = max(text_size(dd, ln, f)[0] for ln in lines)
    bw, bh = tw + 90 * SS, lh * len(lines) + 60 * SS
    im = Image.new("RGBA", (bw + 20 * SS, bh + 80 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tx = 10 * SS + bw * tail_x_frac
    d.polygon([(tx - 30 * SS, bh - 10 * SS), (tx + 30 * SS, bh - 10 * SS), (tx - 10 * SS, bh + 70 * SS)], fill=(255, 255, 255), outline=INK)
    d.rounded_rectangle([10 * SS, 0, 10 * SS + bw, bh], 50 * SS, fill=(255, 255, 255), outline=INK, width=7 * SS)
    d.polygon([(tx - 24 * SS, bh - 14 * SS), (tx + 24 * SS, bh - 14 * SS), (tx - 8 * SS, bh + 58 * SS)], fill=(255, 255, 255))
    for i, ln in enumerate(lines):
        d.text((10 * SS + bw / 2, 30 * SS + lh * i + lh / 2), ln, font=f, fill=INK, anchor="mm")
    return down(im)


@lru_cache(maxsize=64)
def title_sprite(text, kicker=""):
    im = Image.new("RGBA", (W * SS, 520 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 80 * SS
    if kicker:
        fk = font(F_XB, 52 * SS)
        tw, _ = text_size(d, kicker, fk)
        d.rounded_rectangle([W * SS / 2 - tw / 2 - 30 * SS, y - 46 * SS, W * SS / 2 + tw / 2 + 30 * SS, y + 46 * SS], 20 * SS, fill=(220, 50, 40), outline=INK, width=6 * SS)
        d.text((W * SS / 2, y), kicker, font=fk, fill=(255, 255, 255), anchor="mm")
        y += 150 * SS
    size = 180
    while size > 60 and text_size(d, text, font(F_HEAVY, size * SS))[0] > (W - 100) * SS:
        size -= 6
    d.text((W * SS / 2, y + 40 * SS), text, font=font(F_HEAVY, size * SS), fill=(255, 210, 40), anchor="mm",
           stroke_width=12 * SS, stroke_fill=INK)
    return down(im)


@lru_cache(maxsize=32)
def stamp_sprite(text):
    f = font(F_HEAVY, 110 * SS)
    dd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw, th = text_size(dd, text, f)
    im = Image.new("RGBA", (tw + 120 * SS, th + 120 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10 * SS, 10 * SS, im.width - 10 * SS, im.height - 10 * SS], 20 * SS, outline=(215, 30, 30), width=14 * SS)
    d.text((im.width / 2, im.height / 2), text, font=f, fill=(215, 30, 30), anchor="mm")
    out = down(im)
    if out.width > W * 0.80:
        k = W * 0.80 / out.width
        out = out.resize((int(out.width * k), int(out.height * k)), Image.LANCZOS)
    return out.rotate(10, expand=True, resample=Image.BICUBIC)


@lru_cache(maxsize=32)
def nametag_sprite(text):
    f = font(F_XB, 34 * SS)
    dd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw, th = text_size(dd, text, f)
    im = Image.new("RGBA", (tw + 40 * SS, 66 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 20 * SS, fill=(255, 210, 40), outline=INK, width=5 * SS)
    d.text((im.width / 2, im.height / 2), text, font=f, fill=INK, anchor="mm")
    return down(im)


# =====================================================================
# Effects
# =====================================================================
def searchlight_layer(t, origin=(0.80, 0.18)):
    lw, lh = WORLD[0] // 3, WORLD[1] // 3
    im = Image.new("L", (lw, lh), 0)
    d = ImageDraw.Draw(im)
    ox, oy = lw * origin[0], lh * origin[1]
    ang = math.radians(180 + 40 * math.sin(t * 0.8) - 25)
    sp, L = math.radians(8), lw * 2.2
    d.polygon([(ox, oy), (ox + L * math.cos(ang - sp), oy + L * math.sin(ang - sp)), (ox + L * math.cos(ang + sp), oy + L * math.sin(ang + sp))], fill=110)
    return im.filter(ImageFilter.GaussianBlur(8)).resize(WORLD, Image.BILINEAR)


def puff(frame, x, y, k):
    """Cartoon dust puff, k in 0..1."""
    d = ImageDraw.Draw(frame)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        r = 30 + 120 * k
        cx, cy = x + r * math.cos(a), y + r * math.sin(a) * 0.7
        rr = 60 * (1 - k) + 10
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(235, 235, 235, int(230 * (1 - k))))


# =====================================================================
# Captions + audio
# =====================================================================
def ass_time(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(words, path):
    """Reference style: 1-2 words, bold white lowercase, thick dark outline, centered ~68% down."""
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00201818,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    groups, cur = [], []
    for i, w_ in enumerate(words):
        cur.append(w_)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w_["w"][-1] in ".?!,;:" or len(cur) == 2 or nxt is None or nxt["s"] - w_["e"] > 0.35:
            groups.append(cur)
            cur = []
    out = []
    for gi, g in enumerate(groups):
        end = g[-1]["e"] + 0.15
        if gi + 1 < len(groups):
            end = min(end, groups[gi + 1][0]["s"])
        txt = " ".join(x["w"].lower().strip(".,;:\"") for x in g).replace("{", "").replace("}", "")
        tag = r"{\pos(%d,%d)\fscx85\fscy85\t(0,80,\fscx100\fscy100)}" % (W // 2, int(H * 0.68))
        out.append(f"Dialogue: 0,{ass_time(g[0]['s'])},{ass_time(end)},Cap,,0,0,0,,{tag}{txt}")
    Path(path).write_text(hdr + "\n".join(out) + "\n", encoding="utf-8")


def make_bed(duration, hits, pops, path, sr=44100):
    """Light, playful-tense music bed: plucked bass ostinato + soft pad, whooshes at cuts, pops."""
    n = int(duration * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    bpm = 96
    beat = 60 / bpm
    notes = [55.0, 55.0, 65.41, 61.74, 55.0, 55.0, 73.42, 65.41]  # A1-ish minor walk
    i = 0
    tt = 0.0
    while tt < duration:
        f0 = notes[i % len(notes)]
        i0 = int(tt * sr)
        L = min(int(beat * sr), n - i0)
        x = np.arange(L) / sr
        env = np.exp(-x * 6)
        out[i0:i0 + L] += 0.22 * env * (np.sin(2 * np.pi * f0 * x) + 0.4 * np.sin(2 * np.pi * 2 * f0 * x))
        if i % 2 == 1:  # soft tick
            Lk = min(int(0.03 * sr), n - i0)
            out[i0:i0 + Lk] += 0.04 * np.random.default_rng(i).normal(0, 1, Lk) * np.linspace(1, 0, Lk)
        tt += beat / 2
        i += 1
    pad = 0.05 * (np.sin(2 * np.pi * 110 * t) + np.sin(2 * np.pi * 130.8 * t) + np.sin(2 * np.pi * 164.8 * t))
    pad *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 8) ** 2
    out += pad
    rng = np.random.default_rng(1)
    for h in hits:  # whoosh
        i0 = int(max(0, h - 0.25) * sr)
        L = min(int(0.5 * sr), n - i0)
        if L <= 0:
            continue
        nz = rng.normal(0, 1, L)
        nz = np.convolve(nz, np.ones(30) / 30, mode="same")
        out[i0:i0 + L] += 0.5 * nz * np.sin(np.linspace(0, np.pi, L)) ** 2
    for p in pops:  # cartoon pop
        i0 = int(p * sr)
        L = min(int(0.12 * sr), n - i0)
        if L <= 0:
            continue
        x = np.arange(L) / sr
        out[i0:i0 + L] += 0.35 * np.sin(2 * np.pi * (900 - 5000 * x) * x) * np.exp(-x * 40)
    fade = int(1.0 * sr)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(out * 0.7, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


# =====================================================================
# Scene rendering
# =====================================================================
def ease(x):
    x = min(1, max(0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def back_out(x):
    x = min(1, max(0, x))
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def draw_scene(sc, t, fi):
    """Return world-size RGBA frame for scene `sc` at absolute time t."""
    lt = t - sc["start"]
    dur = sc["end"] - sc["start"]
    frame = background(sc.get("bg", "black")).convert("RGBA")
    if sc.get("searchlight"):
        sl = searchlight_layer(t)
        frame.alpha_composite(Image.new("RGBA", WORLD, (255, 250, 210, 0)) if False else Image.merge("RGBA", (
            Image.new("L", WORLD, 255), Image.new("L", WORLD, 250), Image.new("L", WORLD, 210), sl)))
    ox = (WORLD[0] - W) // 2
    oy = (WORLD[1] - H) // 2
    # props
    for p in sc.get("props", []):
        if lt < p.get("at", 0):
            continue
        k = back_out((lt - p.get("at", 0)) / 0.35)
        sp = prop_sprite(p["kind"], p.get("scale", 1.0))
        if k < 1:
            sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BICUBIC)
        x = ox + p["x"] * W
        y = oy + p["y"] * H
        if p.get("move"):
            mx, my = p["move"]
            m = ease(lt / dur)
            x += mx * W * m
            y += my * H * m
        y += math.sin(t * 2.2 + p["x"] * 5) * p.get("bob", 6)
        rot = p.get("wobble", 0) * math.sin(t * 3)
        if rot:
            sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
        frame.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))
    # characters
    bub = sc.get("bubble")
    talking = bub and bub.get("at", 0.3) <= lt <= bub.get("until", dur)
    for ci, c in enumerate(sc.get("chars", [])):
        if "exit_at" in c and lt >= c["exit_at"]:
            k = (lt - c["exit_at"]) / 0.45
            if k < 1:
                puff(frame, ox + c["x"] * W, oy + c.get("y", 0.82) * H - 250 * c.get("scale", 1.25), k)
            continue
        if lt < c.get("enter_at", 0):
            continue
        blink = "closed" if ((fi + ci * 37) % 110) < 4 else c.get("eyes", "open")
        is_talker = talking and bub.get("who") == ci
        mouth = "open" if (is_talker and (fi // 4) % 2 == 0) else c.get("mouth", "closed")
        sp = character_sprite(c.get("outfit", "prisoner"), c.get("skin", 0), c.get("hair", "short"),
                              tuple(c.get("hair_color", (60, 40, 30))), c.get("mood", "neutral"),
                              mouth, blink, c.get("pose", "down"), c.get("tag", ""), c.get("scale", 1.25), c.get("facing", "right"))
        x = c["x"] * W
        if c.get("walk"):
            x += c["walk"] * W * ease(lt / dur)
        ein = lt - c.get("enter_at", 0)
        if c.get("enter") == "pop" and ein < 0.4:
            k = back_out(ein / 0.4)
            sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BICUBIC)
        if c.get("enter") == "slide" and ein < 0.5:
            x += (1 - ease(ein / 0.5)) * (-0.6 if c["x"] < 0.5 else 0.6) * W
        # breathing squash + bob (hop when walking)
        breath = 1 + 0.012 * math.sin(t * 3 + ci)
        hop = abs(math.sin(t * 9 + ci)) * 18 if c.get("walk") else 0
        if breath != 1:
            sp = sp.resize((sp.width, max(1, int(sp.height * breath))), Image.BILINEAR)
        fx = ox + x - sp.width / 2
        fy = oy + c.get("y", 0.82) * H - sp.height + 40 - hop
        # ground shadow
        sh = Image.new("RGBA", (int(sp.width * 0.6), 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width, 40], fill=(0, 0, 0, 70))
        frame.alpha_composite(sh, (int(ox + x - sh.width / 2), int(oy + c.get("y", 0.82) * H + 10)))
        frame.alpha_composite(sp, (int(fx), int(fy)))
        if c.get("name"):
            nt = nametag_sprite(c["name"])
            frame.alpha_composite(nt, (int(ox + x - nt.width / 2), int(fy - 40)))
    # bubble
    if talking:
        who = sc["chars"][bub.get("who", 0)]
        k = back_out((lt - bub.get("at", 0.3)) / 0.25)
        bs = bubble_sprite(bub["text"], 0.3 if who["x"] < 0.5 else 0.7)
        if k < 1:
            bs = bs.resize((max(1, int(bs.width * k)), max(1, int(bs.height * k))), Image.BICUBIC)
        sc_ = who.get("scale", 1.25)
        head_top = oy + who.get("y", 0.82) * H - 900 * sc_ + 40
        bx = ox + min(max(who["x"] * W + (who.get("walk", 0) * W * ease(lt / dur)), bs.width / 2 + 30), W - bs.width / 2 - 30)
        frame.alpha_composite(bs, (int(bx - bs.width / 2), int(max(oy + 140, head_top - bs.height + 30))))
    # title
    if sc.get("title"):
        k = back_out(lt / 0.4)
        ts = title_sprite(sc["title"], sc.get("kicker", ""))
        if k < 1:
            ts = ts.resize((max(1, int(ts.width * k)), max(1, int(ts.height * k))), Image.BICUBIC)
        frame.alpha_composite(ts, (int(ox + W / 2 - ts.width / 2), int(oy + 200)))
    if sc.get("stamp") and lt >= sc.get("stamp_at", 0.5):
        k = min(1, (lt - sc.get("stamp_at", 0.5)) / 0.15)
        st = stamp_sprite(sc["stamp"])
        s_ = 1.8 - 0.8 * k
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.BICUBIC)
        frame.alpha_composite(st, (int(ox + W / 2 - st.width / 2), int(oy + H * 0.22 - st.height / 2)))
    if sc.get("letter_text") and lt >= 0.4:
        f = font(F_MONO, 50)
        card = Image.new("RGBA", (880, 520), (246, 238, 218, 255))
        cd = ImageDraw.Draw(card)
        cd.rectangle([0, 0, 879, 519], outline=INK, width=6)
        ly = 60
        shown = sc["letter_text"][: int(len(sc["letter_text"]) * min(1, (lt - 0.4) / max(0.5, dur * 0.6)))]
        for ln in wrap(cd, shown, f, 780):
            cd.text((50, ly), ln, font=f, fill=(40, 34, 60))
            ly += 72
        card = card.rotate(-3, expand=True, resample=Image.BICUBIC)
        frame.alpha_composite(card, (int(ox + W / 2 - card.width / 2), int(oy + 330)))
    return frame


def ffmpeg_exe():
    """System ffmpeg if present, else the one bundled with the imageio-ffmpeg package."""
    import shutil
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def caption_groups(words):
    """1-2 words per caption, like the reference: [(start, end, text)]."""
    groups, cur = [], []
    for i, w_ in enumerate(words):
        cur.append(w_)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if w_["w"][-1] in ".?!,;:" or len(cur) == 2 or nxt is None or nxt["s"] - w_["e"] > 0.35:
            groups.append(cur)
            cur = []
    out = []
    for gi, g in enumerate(groups):
        end = g[-1]["e"] + 0.15
        if gi + 1 < len(groups):
            end = min(end, groups[gi + 1][0]["s"])
        txt = " ".join(x["w"].lower().strip(".,;:\"") for x in g)
        out.append((g[0]["s"], end, txt))
    return out


@lru_cache(maxsize=512)
def caption_sprite(text):
    f = font(F_XB, 86 * SS)
    dd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw, th = text_size(dd, text, f)
    pad = 40 * SS
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((im.width / 2 + 5 * SS, im.height / 2 + 6 * SS), text, font=f, fill=(0, 0, 0, 150), anchor="mm",
                            stroke_width=14 * SS, stroke_fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * SS)))
    ImageDraw.Draw(im).text((im.width / 2, im.height / 2), text, font=f, fill=(255, 255, 255), anchor="mm",
                            stroke_width=12 * SS, stroke_fill=(24, 24, 32))
    return down(im)


def draw_caption(img, caps, t):
    for s, e, txt in caps:
        if s <= t < e:
            sp = caption_sprite(txt)
            if sp.width > W - 80:
                k = (W - 80) / sp.width
                sp = sp.resize((int(sp.width * k), int(sp.height * k)), Image.LANCZOS)
            k = min(1.0, 0.85 + (t - s) / 0.08 * 0.15)
            if k < 1:
                sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BILINEAR)
            img.paste(sp, (int(W / 2 - sp.width / 2), int(H * 0.68 - sp.height / 2)), sp)
            return


def render(story_path, out_path):
    story_path = Path(story_path)
    base = story_path.parent
    st = json.loads(story_path.read_text())
    scenes = st["scenes"]
    duration = scenes[-1]["end"] + st.get("tail", 1.0)
    scenes[-1]["end"] = duration
    work = base / "_render"
    work.mkdir(exist_ok=True)
    caps = caption_groups(st["words"])
    pops = []
    for sc in scenes:
        for c in sc.get("chars", []):
            if "exit_at" in c:
                pops.append(sc["start"] + c["exit_at"])
            if c.get("enter") == "pop":
                pops.append(sc["start"] + c.get("enter_at", 0))
        for p in sc.get("props", []):
            pops.append(sc["start"] + p.get("at", 0))
        if sc.get("bubble"):
            pops.append(sc["start"] + sc["bubble"].get("at", 0.3))
    # Jonas (2026-11-30): keep pops and ticks, but no whoosh on scene changes
    make_bed(duration, [], pops, work / "bed.wav")
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(base / st["voice"]), "-i", str(work / "bed.wav"),
           "-filter_complex",
           "[1:a]aresample=44100,apad[a1];[2:a]volume=0.35[a2];"
           "[a1][a2]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
           "-map", "0:v", "-map", "[a]", "-t", f"{duration:.2f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_path)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(duration * FPS)
    si = 0
    for fi in range(n):
        t = fi / FPS
        while si + 1 < len(scenes) and t >= scenes[si]["end"]:
            si += 1
        sc = scenes[si]
        world = draw_scene(sc, t, fi)
        # camera: gentle push-in, optional punch on scene start
        lt = t - sc["start"]
        p = lt / max(0.01, sc["end"] - sc["start"])
        z = 1.0 + sc.get("zoom", 0.06) * ease(p) + 0.04 * max(0, 1 - lt / 0.25)
        cw, ch = W / z, H / z
        cx = WORLD[0] / 2 + sc.get("pan", 0) * W * (ease(p) - 0.5)
        cy = WORLD[1] / 2 + sc.get("tilt", 0) * H * (ease(p) - 0.5)
        if sc.get("shake") and lt < sc.get("shake_len", 0.4):
            cx += random.uniform(-14, 14)
            cy += random.uniform(-14, 14)
        img = world.transform((W, H), Image.AFFINE, (cw / W, 0, cx - cw / 2, 0, ch / H, cy - ch / 2), resample=Image.BILINEAR)
        draw_caption(img, caps, t)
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
