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
    "dress": {"body": (200, 80, 120), "stripe": None, "hat": None},
    "captain": {"body": (30, 40, 70), "stripe": None, "hat": "police"},
    "crook": {"body": (36, 36, 40), "stripe": None, "hat": None},
    "rebel": {"body": (125, 125, 130), "stripe": None, "hat": "cap"},
    "scrubs": {"body": (90, 170, 140), "stripe": None, "hat": None},
    "soldier": {"body": (85, 100, 60), "stripe": None, "hat": "cap"},
    "smock": {"body": (238, 238, 232), "stripe": None, "hat": None},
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
        "dig": [((128, 400), (200, 470), (300, 520)), ((272, 400), (330, 480), (380, 560))],
        "run": [((128, 400), (60, 330)), ((272, 400), (340, 500))],
        "cover": [((128, 400), (160, 300), (180, 250)), ((272, 400), (240, 300), (220, 250))],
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
    elif hair == "long":
        d.chord([P(hx - r + 2, hy - r + 2), P(hx + r - 2, hy + r - 10)], 180, 360, fill=hc)
        d.rounded_rectangle([P(hx - r - 14, hy - 40), P(hx - r + 34, hy + 150)], 24 * s, fill=hc)
        d.rounded_rectangle([P(hx + r - 34, hy - 40), P(hx + r + 14, hy + 150)], 24 * s, fill=hc)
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
def _font_for_prop(px):
    return font(F_XB, int(px))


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
    elif kind == "cctv":  # security camera on a wall bracket, lens pointing right
        d.rectangle([P(20, 200), P(60, 300)], fill=(120, 120, 130), outline=INK, width=lw)
        d.line([P(60, 250), P(150, 250)], fill=INK, width=14 * s)
        d.rounded_rectangle([P(140, 190), P(400, 310)], 26 * s, fill=(225, 228, 235), outline=INK, width=lw)
        d.rectangle([P(400, 210), P(460, 290)], fill=(60, 60, 70), outline=INK, width=lw)
        d.ellipse([P(410, 225), P(450, 275)], fill=(40, 120, 200), outline=INK, width=4 * s)
        d.ellipse([P(170, 215), P(200, 245)], fill=(230, 40, 40))
    elif kind == "motorbike":
        for cx in (110, 390):
            d.ellipse([P(cx - 85, 300), P(cx + 85, 470)], fill=(40, 40, 46), outline=INK, width=lw)
            d.ellipse([P(cx - 35, 350), P(cx + 35, 420)], fill=(170, 175, 185), outline=INK, width=4 * s)
        d.polygon([P(110, 385), P(200, 250), P(330, 250), P(390, 385)], fill=(220, 60, 50), outline=INK)
        d.rounded_rectangle([P(160, 215), P(300, 255)], 14 * s, fill=(40, 40, 46), outline=INK, width=5 * s)
        d.line([P(330, 250), P(370, 170)], fill=INK, width=10 * s)
        d.line([P(350, 170), P(410, 170)], fill=INK, width=10 * s)
    elif kind == "bulb":
        d.ellipse([P(150, 120), P(350, 330)], fill=(255, 235, 120), outline=INK, width=lw)
        d.rectangle([P(205, 320), P(295, 390)], fill=(170, 175, 185), outline=INK, width=lw)
        d.line([P(250, 0), P(250, 120)], fill=INK, width=8 * s)
    elif kind == "dirt":
        rng_ = random.Random(3)
        for _ in range(9):
            cx, cy, r = rng_.randrange(80, 420), rng_.randrange(80, 420), rng_.randrange(25, 60)
            d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], fill=(120, 85, 50), outline=INK, width=4 * s)
    elif kind == "hole":
        d.ellipse([P(30, 200), P(470, 330)], fill=(20, 16, 14), outline=INK, width=lw)
        d.ellipse([P(80, 225), P(420, 300)], fill=(8, 6, 6))
    elif kind == "floppy":
        d.rectangle([P(80, 80), P(420, 420)], fill=(40, 60, 120), outline=INK, width=lw)
        d.rectangle([P(160, 80), P(340, 190)], fill=(190, 195, 205), outline=INK, width=5 * s)
        d.rectangle([P(280, 100), P(320, 175)], fill=(40, 60, 120))
        d.rectangle([P(130, 260), P(370, 420)], fill=(245, 245, 240), outline=INK, width=5 * s)
        for y in (300, 340, 380):
            d.line([P(160, y), P(340, y)], fill=(120, 120, 140), width=4 * s)
    elif kind == "ticket":
        d.polygon([P(110, 40), P(390, 60), P(380, 460), P(100, 440)], fill=(255, 240, 150), outline=INK)
        d.text(P(245, 120), "TICKET", font=font(F_HEAVY, 64 * s), fill=(200, 40, 40), anchor="mm")
        for y in range(190, 420, 45):
            d.line([P(140, y), P(350, y + 4)], fill=(90, 90, 110), width=5 * s)
    elif kind == "newspaper":
        d.rectangle([P(40, 60), P(460, 440)], fill=(240, 236, 224), outline=INK, width=lw)
        d.rectangle([P(70, 90), P(430, 160)], fill=(30, 30, 36))
        d.rectangle([P(70, 190), P(230, 320)], fill=(170, 170, 170), outline=INK, width=4 * s)
        for y in range(195, 420, 32):
            d.line([P(250, y), P(430, y)], fill=(110, 110, 120), width=5 * s)
        for y in range(345, 420, 32):
            d.line([P(70, y), P(230, y)], fill=(110, 110, 120), width=5 * s)
    elif kind == "car":
        d.rounded_rectangle([P(20, 230), P(480, 380)], 40 * s, fill=(70, 110, 170), outline=INK, width=lw)
        d.polygon([P(110, 230), P(170, 140), P(340, 140), P(400, 230)], fill=(70, 110, 170), outline=INK)
        d.polygon([P(140, 225), P(185, 160), P(250, 160), P(250, 225)], fill=(180, 220, 240), outline=INK)
        d.polygon([P(265, 225), P(265, 160), P(330, 160), P(375, 225)], fill=(180, 220, 240), outline=INK)
        for cx in (120, 380):
            d.ellipse([P(cx - 60, 320), P(cx + 60, 440)], fill=(40, 40, 46), outline=INK, width=lw)
            d.ellipse([P(cx - 22, 358), P(cx + 22, 402)], fill=(170, 175, 185))
    elif kind == "ship":
        d.polygon([P(20, 300), P(480, 300), P(420, 420), P(70, 420)], fill=(40, 44, 60), outline=INK)
        d.rectangle([P(120, 220), P(380, 300)], fill=(240, 240, 235), outline=INK, width=lw)
        d.rectangle([P(180, 120), P(230, 220)], fill=(200, 60, 50), outline=INK, width=lw)
        d.rectangle([P(270, 120), P(320, 220)], fill=(200, 60, 50), outline=INK, width=lw)
        for x in range(140, 380, 45):
            d.ellipse([P(x, 245), P(x + 22, 267)], fill=(120, 170, 220), outline=INK, width=3 * s)
    elif kind == "magnifier":
        d.line([P(320, 320), P(450, 450)], fill=(120, 80, 50), width=40 * s)
        d.ellipse([P(60, 60), P(350, 350)], fill=(200, 230, 245), outline=INK, width=22 * s)
    elif kind == "dna":
        for i in range(12):
            y = 40 + i * 36
            a = math.sin(i * 0.7)
            x1, x2 = 250 - 150 * a, 250 + 150 * a
            d.line([P(x1, y), P(x2, y)], fill=(150, 150, 170), width=6 * s)
            d.ellipse([P(x1 - 18, y - 18), P(x1 + 18, y + 18)], fill=(80, 160, 240), outline=INK, width=4 * s)
            d.ellipse([P(x2 - 18, y - 18), P(x2 + 18, y + 18)], fill=(240, 90, 120), outline=INK, width=4 * s)
    elif kind == "telegraph":
        d.rectangle([P(60, 300), P(440, 400)], fill=(120, 80, 50), outline=INK, width=lw)
        d.line([P(150, 300), P(150, 200), P(330, 250)], fill=INK, width=12 * s)
        d.ellipse([P(300, 220), P(360, 280)], fill=(30, 30, 36))
        for i, r in enumerate((60, 100, 140)):
            d.arc([P(380 - r, 120 - r), P(380 + r, 120 + r)], 300, 360, fill=(255, 200, 40), width=10 * s)
    elif kind == "envelope":
        d.rectangle([P(50, 120), P(450, 390)], fill=(245, 238, 220), outline=INK, width=lw)
        d.line([P(50, 120), P(250, 270), P(450, 120)], fill=INK, width=6 * s)
        d.rectangle([P(370, 140), P(430, 200)], fill=(200, 60, 50), outline=INK, width=4 * s)
    elif kind == "hydrant":
        d.rounded_rectangle([P(170, 150), P(330, 440)], 40 * s, fill=(210, 50, 40), outline=INK, width=lw)
        d.ellipse([P(160, 90), P(340, 210)], fill=(210, 50, 40), outline=INK, width=lw)
        d.rectangle([P(110, 250), P(390, 310)], fill=(190, 40, 35), outline=INK, width=lw)
        d.rectangle([P(140, 430), P(360, 470)], fill=(150, 30, 28), outline=INK, width=lw)
    elif kind == "dog":
        d.ellipse([P(120, 230), P(380, 360)], fill=(190, 140, 90), outline=INK, width=lw)
        d.ellipse([P(320, 150), P(450, 270)], fill=(190, 140, 90), outline=INK, width=lw)
        d.ellipse([P(330, 160), P(370, 240)], fill=(140, 100, 60))
        d.ellipse([P(405, 190), P(420, 205)], fill=INK)
        for lx in (150, 200, 300, 340):
            d.line([P(lx, 340), P(lx, 440)], fill=INK, width=14 * s)
        d.line([P(130, 260), P(70, 200)], fill=INK, width=12 * s)
    elif kind == "police_car":
        d.rounded_rectangle([P(20, 230), P(480, 380)], 40 * s, fill=(245, 245, 245), outline=INK, width=lw)
        d.polygon([P(110, 230), P(170, 140), P(340, 140), P(400, 230)], fill=(30, 40, 70), outline=INK)
        d.polygon([P(140, 225), P(185, 160), P(250, 160), P(250, 225)], fill=(180, 220, 240), outline=INK)
        d.polygon([P(265, 225), P(265, 160), P(330, 160), P(375, 225)], fill=(180, 220, 240), outline=INK)
        d.rectangle([P(200, 110), P(240, 140)], fill=(230, 40, 40), outline=INK, width=4 * s)
        d.rectangle([P(260, 110), P(300, 140)], fill=(40, 90, 230), outline=INK, width=4 * s)
        d.rectangle([P(20, 290), P(480, 320)], fill=(30, 40, 70))
        for cx in (120, 380):
            d.ellipse([P(cx - 60, 320), P(cx + 60, 440)], fill=(40, 40, 46), outline=INK, width=lw)
            d.ellipse([P(cx - 22, 358), P(cx + 22, 402)], fill=(170, 175, 185))
    elif kind == "board":  # investigation board with pinned notes and string
        d.rectangle([P(10, 40), P(490, 460)], fill=(176, 130, 82), outline=INK, width=lw)
        pts = [(80, 110), (230, 90), (390, 130), (120, 300), (300, 270), (420, 360), (220, 400)]
        for a_, b_ in zip(pts, pts[1:]):
            d.line([P(*a_), P(*b_)], fill=(200, 30, 30), width=4 * s)
        for i, (x_, y_) in enumerate(pts):
            d.rectangle([P(x_ - 45, y_ - 35), P(x_ + 45, y_ + 35)], fill=(250, 246, 220) if i % 2 else (255, 240, 150), outline=INK, width=3 * s)
            d.ellipse([P(x_ - 9, y_ - 44), P(x_ + 9, y_ - 26)], fill=(220, 40, 40))
    elif kind == "rifle":  # plain silhouette, no detail
        d.rounded_rectangle([P(30, 230), P(470, 262)], 14 * s, fill=(30, 28, 34))
        d.polygon([P(30, 240), P(130, 240), P(120, 320), P(40, 320)], fill=(30, 28, 34))
    elif kind == "calendar":
        d.rectangle([P(70, 70), P(430, 450)], fill=(250, 248, 240), outline=INK, width=lw)
        d.rectangle([P(70, 70), P(430, 170)], fill=(200, 50, 50), outline=INK, width=lw)
        for x in (150, 350):
            d.rounded_rectangle([P(x - 14, 40), P(x + 14, 110)], 8 * s, fill=(90, 90, 100), outline=INK, width=4 * s)
    elif kind == "tower":  # guard tower
        d.rectangle([P(170, 160), P(330, 470)], fill=(110, 80, 55), outline=INK, width=lw)
        for y in range(200, 470, 70):
            d.line([P(170, y), P(330, y + 60)], fill=INK, width=5 * s)
        d.rectangle([P(120, 70), P(380, 170)], fill=(130, 96, 66), outline=INK, width=lw)
        d.polygon([P(100, 75), P(250, 10), P(400, 75)], fill=(80, 60, 44), outline=INK)
        d.rectangle([P(150, 95), P(350, 145)], fill=(40, 44, 70))
    elif kind == "eiffel":  # iron lattice tower
        IRON = (120, 92, 70)
        d.polygon([P(250, 0), P(270, 60), P(230, 60)], fill=IRON, outline=INK)
        d.polygon([P(230, 60), P(270, 60), P(310, 230), P(190, 230)], fill=IRON, outline=INK)
        d.rectangle([P(180, 222), P(320, 244)], fill=IRON, outline=INK, width=4 * s)
        d.polygon([P(190, 244), P(310, 244), P(420, 490), P(345, 490), P(250, 330), P(155, 490), P(80, 490)], fill=IRON, outline=INK)
        d.rectangle([P(150, 330), P(350, 352)], fill=IRON, outline=INK, width=4 * s)
        for y in range(80, 230, 30):
            d.line([P(238 - (y - 60) * 0.25, y), P(262 + (y - 60) * 0.25, y + 25)], fill=INK, width=3 * s)
            d.line([P(262 + (y - 60) * 0.25, y), P(238 - (y - 60) * 0.25, y + 25)], fill=INK, width=3 * s)
    elif kind == "apc":  # army armoured personnel carrier facing right
        OLV, OLD = (92, 110, 62), (70, 86, 46)
        d.polygon([P(20, 170), P(360, 170), P(470, 260), P(480, 370), P(20, 370)], fill=OLV, outline=INK)
        d.polygon([P(360, 170), P(470, 260), P(380, 260)], fill=OLD, outline=INK)
        d.rectangle([P(390, 270), P(450, 300)], fill=(40, 44, 50), outline=INK, width=4 * s)
        for x in (60, 150, 240):
            d.rectangle([P(x, 200), P(x + 60, 225)], fill=(40, 44, 50))
        d.polygon([P(180 + (38 if i % 2 == 0 else 16) * math.sin(i * math.pi / 5), 295 - (38 if i % 2 == 0 else 16) * math.cos(i * math.pi / 5)) for i in range(10)], fill=(220, 40, 40))
        for cx in (90, 230, 390):
            d.ellipse([P(cx - 55, 320), P(cx + 55, 430)], fill=(40, 40, 46), outline=INK, width=lw)
            d.ellipse([P(cx - 20, 355), P(cx + 20, 395)], fill=(150, 155, 120))
    elif kind == "padlock":
        d.arc([P(160, 60), P(340, 260)], 180, 360, fill=(150, 155, 165), width=34 * s)
        d.line([P(176, 160), P(176, 240)], fill=(150, 155, 165), width=34 * s)
        d.line([P(324, 160), P(324, 240)], fill=(150, 155, 165), width=34 * s)
        d.rounded_rectangle([P(120, 220), P(380, 450)], 30 * s, fill=(220, 175, 60), outline=INK, width=lw)
        d.ellipse([P(230, 300), P(270, 340)], fill=INK)
        d.rectangle([P(242, 330), P(258, 390)], fill=INK)
    elif kind == "cabinet":  # heavy steel cabinet, bolted down
        d.rectangle([P(100, 20), P(400, 480)], fill=(120, 128, 138), outline=INK, width=lw)
        for y in (40, 150, 260, 370):
            d.rectangle([P(125, y), P(375, y + 95)], fill=(140, 148, 158), outline=INK, width=5 * s)
            d.rounded_rectangle([P(220, y + 38), P(280, y + 56)], 8 * s, fill=(70, 74, 82))
        for x in (115, 385):
            d.ellipse([P(x - 14, 455), P(x + 14, 483)], fill=(200, 170, 60), outline=INK, width=4 * s)
    elif kind == "hole_cabinet":  # rough hole in concrete with grey steel right behind it
        d.polygon([P(70, 150), P(150, 60), P(300, 50), P(430, 130), P(450, 300), P(360, 440), P(180, 450), P(60, 330)],
                  fill=(20, 18, 18), outline=INK)
        d.polygon([P(110, 170), P(170, 100), P(300, 95), P(395, 155), P(405, 290), P(335, 395), P(195, 405), P(105, 315)],
                  fill=(128, 136, 146), outline=INK)
        for y in (170, 260, 350):
            d.line([P(120, y), P(400, y)], fill=INK, width=6 * s)
            d.rounded_rectangle([P(225, y - 50), P(285, y - 34)], 8 * s, fill=(70, 74, 82))
    elif kind == "boxes" or kind == "boxes_open":  # wall of safety deposit boxes
        d.rectangle([P(20, 40), P(480, 460)], fill=(150, 156, 164), outline=INK, width=lw)
        rng_ = random.Random(11)
        for r in range(5):
            for c_ in range(4):
                x0, y0 = 40 + c_ * 110, 60 + r * 80
                if kind == "boxes_open" and rng_.random() < 0.5:
                    d.rectangle([P(x0, y0), P(x0 + 100, y0 + 70)], fill=(30, 30, 36), outline=INK, width=4 * s)
                    d.ellipse([P(x0 + 20, y0 + 30), P(x0 + 80, y0 + 66)], fill=(240, 200, 60), outline=INK, width=3 * s)
                else:
                    d.rectangle([P(x0, y0), P(x0 + 100, y0 + 70)], fill=(185, 190, 198), outline=INK, width=4 * s)
                    d.ellipse([P(x0 + 42, y0 + 27), P(x0 + 58, y0 + 43)], fill=(200, 170, 60))
    elif kind == "bug":  # tiny listening device with antenna
        d.rounded_rectangle([P(130, 220), P(370, 360)], 20 * s, fill=(36, 36, 42), outline=INK, width=lw)
        d.line([P(330, 220), P(400, 70)], fill=INK, width=10 * s)
        d.ellipse([P(380, 50), P(420, 90)], fill=(60, 60, 70))
        d.ellipse([P(170, 260), P(210, 300)], fill=(240, 50, 50))
        for i, r in enumerate((50, 90)):
            d.arc([P(400 - r, 70 - r), P(400 + r, 70 + r)], 300, 360, fill=(120, 220, 140), width=8 * s)
    elif kind == "headphones":
        d.arc([P(100, 60), P(400, 380)], 180, 360, fill=INK, width=24 * s)
        for x in (85, 330):
            d.rounded_rectangle([P(x, 200), P(x + 85, 330)], 30 * s, fill=(60, 60, 70), outline=INK, width=lw)
    elif kind == "pump":  # bigger, better equipment: hydraulic ram on a stand
        d.rounded_rectangle([P(40, 300), P(460, 400)], 20 * s, fill=(210, 60, 50), outline=INK, width=lw)
        d.rectangle([P(120, 200), P(380, 300)], fill=(230, 180, 50), outline=INK, width=lw)
        d.rectangle([P(380, 230), P(480, 270)], fill=(200, 205, 215), outline=INK, width=lw)
        d.line([P(120, 250), P(30, 180)], fill=INK, width=12 * s)
        d.text(P(250, 350), "NEW", font=font(F_HEAVY, 60 * s), fill=(255, 255, 255), anchor="mm")
    elif kind == "plate":  # number plate frozen by a camera
        d.rounded_rectangle([P(30, 170), P(470, 330)], 18 * s, fill=(255, 255, 255), outline=INK, width=lw)
        for i, x in enumerate(range(70, 440, 55)):
            if i != 3:
                d.rounded_rectangle([P(x, 205), P(x + 40, 295)], 6 * s, fill=INK)
    elif kind in ("pistol", "pistol_wood"):  # plain handgun shape; the wood one shows grain
        col = (30, 28, 34) if kind == "pistol" else (170, 115, 60)
        d.polygon([P(60, 170), P(450, 170), P(450, 250), P(250, 250), P(230, 290), P(200, 290),
                   P(190, 250), P(170, 250), P(130, 440), P(40, 440), P(80, 250), P(60, 250)], fill=col, outline=INK)
        if kind == "pistol_wood":
            for y in (195, 225):
                d.arc([P(90, y - 30), P(430, y + 30)], 200, 340, fill=(120, 75, 35), width=5 * s)
            d.line([P(80, 300), P(110, 420)], fill=(120, 75, 35), width=5 * s)
            d.line([P(105, 290), P(125, 400)], fill=(120, 75, 35), width=4 * s)
    elif kind == "wood":  # rough block of wood
        d.polygon([P(90, 200), P(400, 170), P(420, 330), P(100, 360)], fill=(180, 125, 70), outline=INK)
        for y in (230, 270, 310):
            d.arc([P(120, y - 25), P(390, y + 25)], 200, 340, fill=(130, 85, 40), width=5 * s)
    elif kind == "polish":  # round tin of shoe polish
        d.ellipse([P(90, 260), P(410, 400)], fill=(30, 30, 34), outline=INK, width=lw)
        d.rectangle([P(90, 200), P(410, 330)], fill=(40, 40, 46))
        d.ellipse([P(90, 140), P(410, 280)], fill=(210, 170, 60), outline=INK, width=lw)
        d.text(P(250, 210), "POLISH", font=font(F_HEAVY, 52 * s), fill=INK, anchor="mm")
    elif kind in ("painting", "painting2"):  # canvas only (fits inside the museum frames)
        if kind == "painting":  # stormy sea with a small boat
            d.rectangle([P(10, 10), P(490, 490)], fill=(70, 90, 110))
            d.polygon([P(10, 10), P(490, 10), P(490, 200), P(10, 260)], fill=(150, 160, 150))
            for y in (300, 360, 420):
                d.arc([P(-40, y - 60), P(260, y + 40)], 200, 340, fill=(220, 230, 230), width=10 * s)
                d.arc([P(220, y - 50), P(540, y + 50)], 200, 340, fill=(220, 230, 230), width=10 * s)
            d.polygon([P(150, 330), P(370, 300), P(330, 380), P(180, 390)], fill=(110, 70, 40), outline=INK)
            d.polygon([P(250, 310), P(270, 120), P(360, 290)], fill=(230, 220, 190), outline=INK)
        else:  # quiet portrait
            d.rectangle([P(10, 10), P(490, 490)], fill=(60, 50, 40))
            d.ellipse([P(170, 110), P(330, 290)], fill=(230, 200, 170), outline=INK, width=4 * s)
            d.rounded_rectangle([P(110, 290), P(390, 520)], 80 * s, fill=(30, 30, 34))
            d.chord([P(160, 90), P(340, 250)], 180, 360, fill=(90, 60, 40))
    elif kind == "frame":  # ornate gold frame, empty
        d.rectangle([P(20, 20), P(480, 480)], fill=(205, 160, 60), outline=INK, width=lw)
        d.rectangle([P(55, 55), P(445, 445)], fill=(225, 185, 80), outline=INK, width=5 * s)
        d.rectangle([P(85, 85), P(415, 415)], fill=(60, 44, 40), outline=INK, width=lw)
        for x, y in ((20, 20), (480, 20), (20, 480), (480, 480)):
            d.ellipse([P(x - 30, y - 30), P(x + 30, y + 30)], fill=(225, 185, 80), outline=INK, width=4 * s)
    elif kind == "time":  # time card: clock icon above a white panel (text via text_keys)
        d.rounded_rectangle([P(20, 180), P(480, 400)], 30 * s, fill=(250, 250, 245), outline=INK, width=lw)
        d.ellipse([P(190, 30), P(310, 150)], fill=(250, 250, 245), outline=INK, width=lw)
        d.line([P(250, 90), P(250, 50)], fill=INK, width=8 * s)
        d.line([P(250, 90), P(285, 105)], fill=INK, width=8 * s)
    elif kind == "handcuffs":
        for cx in (160, 340):
            d.ellipse([P(cx - 90, 180), P(cx + 90, 360)], outline=(170, 175, 185), width=26 * s)
            d.ellipse([P(cx - 90, 180), P(cx + 90, 360)], outline=INK, width=5 * s)
        d.line([P(240, 270), P(260, 270)], fill=(170, 175, 185), width=20 * s)
    elif kind in ("truck", "lorry"):  # box delivery truck facing right
        d.rectangle([P(20, 120), P(330, 370)], fill=(240, 240, 235), outline=INK, width=lw)
        if kind == "truck":
            d.text(P(175, 245), "FOOD", font=font(F_HEAVY, 70 * s), fill=(200, 60, 50), anchor="mm")
        d.polygon([P(330, 190), P(420, 190), P(480, 280), P(480, 370), P(330, 370)], fill=(200, 60, 50), outline=INK)
        d.polygon([P(345, 205), P(412, 205), P(458, 280), P(345, 280)], fill=(180, 220, 240), outline=INK)
        for cx in (110, 400):
            d.ellipse([P(cx - 55, 320), P(cx + 55, 430)], fill=(40, 40, 46), outline=INK, width=lw)
            d.ellipse([P(cx - 20, 355), P(cx + 20, 395)], fill=(170, 175, 185))
    elif kind == "hblock":  # simple H-shaped cell block plan
        d.rectangle([P(60, 60), P(170, 440)], fill=(200, 205, 215), outline=INK, width=lw)
        d.rectangle([P(330, 60), P(440, 440)], fill=(200, 205, 215), outline=INK, width=lw)
        d.rectangle([P(170, 200), P(330, 300)], fill=(170, 176, 186), outline=INK, width=lw)
        for x0 in (60, 330):
            for y in range(100, 440, 50):
                d.line([P(x0, y), P(x0 + 110, y)], fill=(120, 124, 134), width=4 * s)
    elif kind == "rat":
        d.ellipse([P(140, 260), P(380, 400)], fill=(110, 105, 110), outline=INK, width=lw)
        d.polygon([P(370, 290), P(480, 340), P(370, 380)], fill=(110, 105, 110), outline=INK)
        d.ellipse([P(330, 255), P(380, 305)], fill=(170, 140, 150), outline=INK, width=4 * s)
        d.ellipse([P(420, 320), P(436, 336)], fill=INK)
        d.ellipse([P(470, 335), P(490, 352)], fill=(230, 150, 160))
        d.arc([P(20, 250), P(160, 400)], 90, 270, fill=(200, 150, 160), width=8 * s)
        for lx in (190, 320):
            d.line([P(lx, 390), P(lx - 10, 430)], fill=INK, width=8 * s)
    elif kind == "spittoon":  # brass pot full of dirt
        d.polygon([P(140, 220), P(360, 220), P(400, 300), P(360, 440), P(140, 440), P(100, 300)], fill=(200, 160, 70), outline=INK)
        d.ellipse([P(110, 170), P(390, 250)], fill=(220, 180, 80), outline=INK, width=lw)
        d.ellipse([P(150, 120), P(350, 230)], fill=(120, 85, 50), outline=INK, width=5 * s)
    elif kind == "chisel":
        d.rounded_rectangle([P(60, 220), P(250, 280)], 20 * s, fill=(150, 100, 60), outline=INK, width=lw)
        d.polygon([P(250, 230), P(430, 230), P(470, 250), P(430, 270), P(250, 270)], fill=(190, 195, 205), outline=INK)
    elif kind == "map":  # old map: dotted escape route to a flag
        d.polygon([P(30, 70), P(470, 50), P(480, 450), P(20, 440)], fill=(236, 222, 180), outline=INK)
        d.line([P(60, 380), P(180, 300), P(260, 320), P(330, 200), P(410, 140)], fill=(200, 40, 40), width=10 * s, joint="curve")
        d.ellipse([P(40, 360), P(80, 400)], fill=(30, 30, 36))
        d.line([P(410, 150), P(410, 60)], fill=INK, width=8 * s)
        d.rectangle([P(410, 60), P(470, 100)], fill=(40, 80, 190), outline=INK, width=4 * s)
        d.arc([P(250, 360), P(470, 470)], 180, 300, fill=(90, 140, 200), width=10 * s)
    elif kind == "meat":  # frozen hamburger meat in a tray
        d.rounded_rectangle([P(40, 160), P(460, 400)], 30 * s, fill=(240, 240, 240), outline=INK, width=lw)
        d.rounded_rectangle([P(80, 190), P(420, 370)], 50 * s, fill=(210, 90, 100), outline=INK, width=5 * s)
        rng_ = random.Random(2)
        for _ in range(40):
            x, y = rng_.randrange(100, 400), rng_.randrange(210, 350)
            d.ellipse([P(x - 8, y - 8), P(x + 8, y + 8)], fill=(235, 140, 150))
        d.rectangle([P(300, 300), P(440, 380)], fill=(250, 250, 240), outline=INK, width=4 * s)
        d.text(P(370, 340), "BEEF", font=font(F_HEAVY, 40 * s), fill=(200, 40, 40), anchor="mm")
        d.line([P(60, 175), P(200, 170)], fill=(255, 255, 255), width=8 * s)
    elif kind == "hacksaw":  # plain silhouette of a saw blade with a handle
        d.rectangle([P(60, 230), P(470, 262)], fill=(150, 155, 165), outline=INK, width=4 * s)
        for x in range(70, 470, 22):
            d.polygon([P(x, 262), P(x + 11, 282), P(x + 22, 262)], fill=(150, 155, 165))
        d.rounded_rectangle([P(20, 200), P(90, 300)], 20 * s, fill=(60, 60, 70), outline=INK, width=5 * s)
    elif kind == "chart":  # medical chart on a clipboard (text via text_keys lands mid-page)
        d.rounded_rectangle([P(80, 30), P(420, 480)], 20 * s, fill=(150, 110, 70), outline=INK, width=lw)
        d.rectangle([P(110, 80), P(390, 455)], fill=(250, 250, 245), outline=INK, width=4 * s)
        d.rounded_rectangle([P(190, 15), P(310, 70)], 12 * s, fill=(170, 175, 185), outline=INK, width=5 * s)
        d.line([P(130, 140), P(190, 140), P(215, 100), P(245, 180), P(270, 140), P(370, 140)], fill=(220, 50, 50), width=7 * s)
        for y in (380, 410, 435):
            d.line([P(140, y), P(360, y)], fill=(120, 120, 140), width=4 * s)
    elif kind == "phone":  # old desk telephone
        d.rounded_rectangle([P(90, 250), P(410, 420)], 40 * s, fill=(30, 30, 36), outline=INK, width=lw)
        d.ellipse([P(180, 280), P(320, 400)], fill=(230, 230, 230), outline=INK, width=5 * s)
        d.rounded_rectangle([P(60, 170), P(440, 240)], 35 * s, fill=(30, 30, 36), outline=INK, width=lw)
    elif kind == "van":  # white medical transport van facing right
        d.rounded_rectangle([P(20, 140), P(480, 380)], 30 * s, fill=(245, 245, 245), outline=INK, width=lw)
        d.polygon([P(360, 160), P(440, 160), P(470, 250), P(360, 250)], fill=(180, 220, 240), outline=INK)
        d.rectangle([P(130, 210), P(250, 240)], fill=(220, 40, 40))
        d.rectangle([P(175, 165), P(205, 285)], fill=(220, 40, 40))
        for cx in (110, 390):
            d.ellipse([P(cx - 55, 330), P(cx + 55, 440)], fill=(40, 40, 46), outline=INK, width=lw)
            d.ellipse([P(cx - 20, 365), P(cx + 20, 405)], fill=(170, 175, 185))
    elif kind == "door_slot":  # steel cell door with a see-through meal slot
        d.rectangle([P(40, 0), P(460, 500)], fill=(120, 130, 140), outline=INK, width=lw)
        d.rectangle([P(80, 40), P(420, 250)], fill=(135, 145, 155), outline=INK, width=5 * s)
        for x in (110, 390):
            for y in (20, 480):
                d.ellipse([P(x - 10, y - 10), P(x + 10, y + 10)], fill=(90, 96, 104))
        d.rectangle([P(140, 300), P(360, 345)], fill=INK)
        d.rectangle([P(146, 306), P(354, 339)], fill=(0, 0, 0, 0))
    elif kind == "stretch":  # bendy silhouette sliding sideways, head first (to the right)
        d.rounded_rectangle([P(0, 300), P(420, 345)], 22 * s, fill=(240, 120, 40), outline=INK, width=4 * s)
        d.ellipse([P(400, 290), P(470, 355)], fill=(240, 200, 170), outline=INK, width=4 * s)
        d.chord([P(400, 290), P(470, 355)], 270, 90, fill=(25, 22, 20))
    elif kind == "tray":
        d.rounded_rectangle([P(30, 290), P(470, 340)], 12 * s, fill=(170, 175, 185), outline=INK, width=5 * s)
        d.ellipse([P(90, 250), P(220, 310)], fill=(250, 250, 245), outline=INK, width=4 * s)
        d.ellipse([P(260, 255), P(400, 310)], fill=(220, 120, 60), outline=INK, width=4 * s)
    elif kind == "ruler":  # vertical ruler (label via text_keys)
        d.rectangle([P(190, 20), P(310, 480)], fill=(250, 220, 90), outline=INK, width=lw)
        for i, y in enumerate(range(40, 470, 28)):
            d.line([P(190, y), P(190 + (50 if i % 5 == 0 else 25), y)], fill=INK, width=4 * s)
    elif kind == "ointment":  # tube of skin cream
        d.polygon([P(80, 200), P(380, 220), P(380, 300), P(80, 320)], fill=(240, 240, 250), outline=INK)
        d.rectangle([P(380, 225), P(440, 295)], fill=(60, 140, 220), outline=INK, width=5 * s)
        d.rectangle([P(150, 235), P(320, 285)], fill=(60, 140, 220))
    elif kind == "zzz":
        for i, (x, y, f_) in enumerate(((120, 380, 90), (230, 260, 120), (360, 120, 150))):
            d.text(P(x, y), "Z", font=font(F_HEAVY, f_ * s), fill=(250, 250, 255), anchor="mm", stroke_width=6 * s, stroke_fill=INK)
    elif kind == "chain":  # heavy chain from a floor ring to an open shackle
        d.ellipse([P(40, 380), P(120, 440)], outline=(90, 90, 96), width=16 * s)
        for i in range(6):
            x = 120 + i * 50
            d.ellipse([P(x, 385 - i * 8), P(x + 60, 425 - i * 8)], outline=(110, 110, 118), width=12 * s)
        d.arc([P(390, 240), P(480, 360)], 0, 300, fill=(110, 110, 118), width=22 * s)
    elif kind == "nail":
        d.line([P(120, 380), P(380, 120)], fill=(160, 160, 170), width=22 * s)
        d.line([P(330, 90), P(410, 170)], fill=(130, 130, 140), width=30 * s)
    elif kind == "blanket":  # knotted blanket hanging down
        d.polygon([P(220, 0), P(280, 0), P(300, 500), P(200, 500)], fill=(170, 140, 100), outline=INK)
        for y in (120, 260, 400):
            d.ellipse([P(200, y - 20), P(300, y + 20)], fill=(150, 120, 80), outline=INK, width=4 * s)
    elif kind == "mug":
        d.rounded_rectangle([P(130, 140), P(330, 440)], 20 * s, fill=(220, 160, 60), outline=INK, width=lw)
        d.ellipse([P(120, 100), P(340, 190)], fill=(250, 250, 240), outline=INK, width=lw)
        d.arc([P(290, 200), P(420, 360)], 270, 90, fill=INK, width=24 * s)
    elif kind == "lock_open":
        d.rounded_rectangle([P(130, 230), P(370, 440)], 30 * s, fill=(220, 180, 50), outline=INK, width=lw)
        d.arc([P(170, 60), P(330, 300)], 180, 330, fill=(150, 150, 160), width=30 * s)
        d.ellipse([P(230, 300), P(270, 340)], fill=INK)
    elif kind == "photo":  # pinned mugshot-style photo, face hidden in shadow
        d.rectangle([P(60, 40), P(440, 470)], fill=(250, 250, 245), outline=INK, width=lw)
        d.rectangle([P(95, 75), P(405, 380)], fill=(150, 160, 170))
        d.ellipse([P(190, 120), P(310, 250)], fill=(40, 40, 48))
        d.rounded_rectangle([P(140, 250), P(360, 400)], 60 * s, fill=(40, 40, 48))
        d.rectangle([P(95, 380), P(405, 385)], fill=(150, 160, 170))
        d.ellipse([P(235, 20), P(265, 50)], fill=(220, 40, 40))
    elif kind == "moneybag":
        d.ellipse([P(90, 170), P(410, 470)], fill=(190, 160, 110), outline=INK, width=lw)
        d.polygon([P(190, 180), P(310, 180), P(340, 90), P(160, 90)], fill=(190, 160, 110), outline=INK)
        d.line([P(180, 175), P(320, 175)], fill=INK, width=10 * s)
        d.text(P(250, 330), "$", font=font(F_HEAVY, 170 * s), fill=(60, 110, 50), anchor="mm")
    elif kind == "crate" or kind == "crate_cut":  # wooden shipping crate; crate_cut shows a person curled up inside
        d.rectangle([P(40, 90), P(460, 460)], fill=(196, 150, 96), outline=INK, width=lw)
        for y in (180, 270, 360):
            d.line([P(40, y), P(460, y)], fill=(160, 116, 70), width=5 * s)
        d.line([P(40, 90), P(460, 460)], fill=(150, 106, 62), width=14 * s)
        d.line([P(460, 90), P(40, 460)], fill=(150, 106, 62), width=14 * s)
        d.rectangle([P(40, 90), P(460, 460)], outline=INK, width=lw)
        if kind == "crate_cut":
            d.rectangle([P(80, 130), P(420, 420)], fill=(60, 44, 32), outline=INK, width=5 * s)
            d.ellipse([P(250, 170), P(350, 270)], fill=(150, 104, 72), outline=INK, width=5 * s)      # head
            d.ellipse([P(120, 230), P(330, 400)], fill=(90, 110, 150), outline=INK, width=5 * s)      # curled body
            d.ellipse([P(285, 205), P(297, 217)], fill=INK)
            d.ellipse([P(312, 205), P(324, 217)], fill=INK)
        else:
            d.polygon([P(250, 120), P(300, 175), P(270, 175), P(270, 230), P(230, 230), P(230, 175), P(200, 175)], fill=(40, 30, 24))
            d.rectangle([P(120, 300), P(380, 350)], fill=(245, 236, 210), outline=INK, width=4 * s)
            d.text(P(250, 325), "THIS SIDE UP", fill=INK, anchor="mm", font=_font_for_prop(26 * s))
    elif kind == "mailbags":  # pile of grey canvas mail sacks on a pallet
        d.rectangle([P(30, 420), P(470, 460)], fill=(170, 130, 80), outline=INK, width=lw)
        for (x, y, w, h) in ((40, 300, 200, 130), (230, 300, 230, 130), (110, 190, 220, 130), (60, 110, 170, 110), (250, 120, 180, 100)):
            d.rounded_rectangle([P(x, y), P(x + w, y + h)], 40 * s, fill=(176, 172, 160), outline=INK, width=lw)
            d.line([P(x + w / 2 - 30, y + 20), P(x + w / 2 + 30, y + 20)], fill=INK, width=4 * s)
    elif kind == "mask":  # thin silicone face mask with a long dark wig
        d.ellipse([P(110, 60), P(390, 470)], fill=(40, 30, 26), outline=INK, width=lw)
        d.ellipse([P(160, 110), P(340, 360)], fill=(236, 196, 170), outline=INK, width=lw)
        for x in (215, 285):
            d.ellipse([P(x - 22, 195), P(x + 22, 225)], fill=(60, 44, 40))
        d.arc([P(210, 270), P(290, 320)], 20, 160, fill=(190, 80, 90), width=8 * s)
    elif kind == "suitcase":
        d.rounded_rectangle([P(50, 160), P(450, 440)], 30 * s, fill=(110, 70, 45), outline=INK, width=lw)
        d.rounded_rectangle([P(190, 100), P(310, 170)], 20 * s, outline=INK, width=14 * s)
        for x in (140, 360):
            d.rectangle([P(x - 12, 160), P(x + 12, 440)], fill=(80, 50, 30))
    elif kind == "radio":  # 1970s home radio with a dial
        d.rounded_rectangle([P(40, 170), P(460, 430)], 30 * s, fill=(150, 100, 60), outline=INK, width=lw)
        d.ellipse([P(80, 220), P(240, 380)], fill=(60, 50, 40), outline=INK, width=5 * s)
        for r in (30, 55):
            d.ellipse([P(160 - r, 300 - r), P(160 + r, 300 + r)], outline=(90, 80, 70), width=4 * s)
        d.rectangle([P(270, 220), P(430, 290)], fill=(250, 230, 160), outline=INK, width=5 * s)
        d.line([P(330, 225), P(330, 285)], fill=(220, 40, 40), width=5 * s)
        d.ellipse([P(320, 320), P(380, 380)], fill=(60, 50, 40), outline=INK, width=4 * s)
        d.line([P(400, 170), P(460, 40)], fill=INK, width=8 * s)
        for r in (50, 90, 130):
            d.arc([P(60 - r, 120 - r), P(60 + r, 120 + r)], 200, 270, fill=(255, 200, 40), width=10 * s)
    elif kind == "walkie":
        d.rounded_rectangle([P(170, 140), P(330, 460)], 24 * s, fill=(40, 40, 46), outline=INK, width=lw)
        d.line([P(290, 140), P(290, 30)], fill=INK, width=14 * s)
        d.rectangle([P(195, 180), P(305, 290)], fill=(100, 110, 100), outline=INK, width=4 * s)
        for y in range(320, 440, 25):
            d.line([P(200, y), P(300, y)], fill=(90, 90, 96), width=6 * s)
        for r in (50, 90, 130):
            d.arc([P(290 - r, 30 - r), P(290 + r, 30 + r)], 290, 360, fill=(255, 200, 40), width=10 * s)
    elif kind == "citymap":  # street grid with bank pins
        d.rectangle([P(20, 40), P(480, 460)], fill=(230, 225, 205), outline=INK, width=lw)
        for x in range(60, 480, 70):
            d.line([P(x, 40), P(x - 30, 460)], fill=(255, 255, 255), width=12 * s)
        for y in range(80, 460, 70):
            d.line([P(20, y), P(480, y + 20)], fill=(255, 255, 255), width=12 * s)
        d.arc([P(-100, 300), P(300, 600)], 270, 360, fill=(120, 170, 220), width=24 * s)
        rng_ = random.Random(7)
        for _ in range(14):
            x, y = rng_.randrange(70, 430), rng_.randrange(80, 420)
            d.ellipse([P(x - 14, y - 14), P(x + 14, y + 14)], fill=(220, 40, 40), outline=INK, width=3 * s)
    elif kind == "mirror":  # rear-view mirror with police lights behind
        d.rounded_rectangle([P(20, 160), P(480, 340)], 60 * s, fill=(40, 40, 50), outline=INK, width=lw)
        d.rounded_rectangle([P(45, 180), P(455, 320)], 50 * s, fill=(20, 24, 40))
        d.ellipse([P(150, 220), P(230, 290)], fill=(40, 110, 250))
        d.ellipse([P(270, 220), P(350, 290)], fill=(40, 110, 250))
        d.line([P(250, 160), P(250, 80)], fill=INK, width=16 * s)
    elif kind in ("plane", "plane_stairs"):  # jet airliner side view, nose to the left
        if kind == "plane_stairs":
            d.polygon([P(350, 300), P(400, 300), P(470, 430), P(430, 440)], fill=(170, 175, 185), outline=INK)
        d.polygon([P(220, 260), P(330, 260), P(240, 380), P(190, 380)], fill=(190, 195, 205), outline=INK)
        d.rounded_rectangle([P(20, 210), P(470, 310)], 50 * s, fill=(240, 240, 245), outline=INK, width=lw)
        d.polygon([P(380, 215), P(430, 90), P(480, 90), P(470, 230)], fill=(200, 60, 50), outline=INK)
        d.ellipse([P(30, 225), P(90, 265)], fill=(60, 90, 130))
        for x in range(120, 380, 34):
            d.ellipse([P(x, 238), P(x + 18, 256)], fill=(120, 170, 220))
        d.rectangle([P(20, 275), P(470, 288)], fill=(200, 60, 50))
    elif kind == "parachute":
        d.chord([P(60, 40), P(440, 300)], 180, 360, fill=(240, 240, 235), outline=INK, width=lw)
        for x in (60, 155, 250, 345, 440):
            d.line([P(x, 170), P(250, 380)], fill=INK, width=4 * s)
        d.ellipse([P(225, 360), P(275, 410)], fill=(14, 12, 20))
        d.rounded_rectangle([P(222, 400), P(278, 480)], 20 * s, fill=(14, 12, 20))
    elif kind == "goldbar":  # stack of gold bars
        for row, n in ((0, 3), (1, 2), (2, 1)):
            for i in range(n):
                x0 = 60 + row * 65 + i * 130
                y0 = 380 - row * 90
                d.polygon([P(x0, y0), P(x0 + 120, y0), P(x0 + 100, y0 - 80), P(x0 + 20, y0 - 80)], fill=(240, 195, 60), outline=INK)
                d.line([P(x0 + 30, y0 - 60), P(x0 + 70, y0 - 60)], fill=(255, 235, 150), width=6 * s)
    elif kind == "ring":
        d.ellipse([P(110, 180), P(390, 460)], outline=(230, 185, 60), width=40 * s)
        d.ellipse([P(110, 180), P(390, 460)], outline=INK, width=5 * s)
        d.polygon([P(250, 210), P(200, 140), P(230, 100), P(270, 100), P(300, 140)], fill=(240, 195, 60), outline=INK)
    elif kind == "ladder_rope":  # rope ladder hanging straight down
        for x in (190, 310):
            d.line([P(x, 0), P(x, 500)], fill=(170, 130, 80), width=10 * s)
        for y in range(30, 500, 55):
            d.line([P(190, y), P(310, y)], fill=(140, 100, 60), width=12 * s)
        d.ellipse([P(170, -10), P(330, 30)], fill=(120, 90, 60))
    elif kind in ("train", "train_plain"):  # old train: engine plus one carriage, facing left ("train" says MAIL)
        d.rectangle([P(250, 180), P(490, 380)], fill=(160, 40, 40), outline=INK, width=lw)
        if kind == "train": d.text(P(370, 270), "MAIL", font=font(F_HEAVY, 60 * s), fill=(250, 230, 160), anchor="mm")
        d.rounded_rectangle([P(10, 220), P(240, 380)], 20 * s, fill=(40, 90, 60), outline=INK, width=lw)
        d.rectangle([P(150, 140), P(240, 240)], fill=(40, 90, 60), outline=INK, width=lw)
        d.rectangle([P(40, 160), P(80, 220)], fill=(30, 30, 36), outline=INK, width=5 * s)
        for cx in (60, 170, 300, 440):
            d.ellipse([P(cx - 35, 350), P(cx + 35, 420)], fill=(40, 40, 46), outline=INK, width=5 * s)
    elif kind == "turf":  # rolls of fake grass
        for i, (x, y) in enumerate(((150, 330), (330, 330), (240, 200))):
            d.ellipse([P(x - 90, y - 80), P(x + 90, y + 80)], fill=(70, 160, 70), outline=INK, width=lw)
            d.ellipse([P(x - 45, y - 40), P(x + 45, y + 40)], fill=(50, 120, 50), outline=INK, width=4 * s)
    elif kind == "ball":  # soccer ball
        d.ellipse([P(100, 100), P(400, 400)], fill=(250, 250, 250), outline=INK, width=lw)
        d.regular_polygon((250 * s, 250 * s, 55 * s), 5, fill=INK)
        for a in range(0, 360, 72):
            x = 250 + 120 * math.cos(math.radians(a - 90))
            y = 250 + 120 * math.sin(math.radians(a - 90))
            d.regular_polygon((x * s, y * s, 30 * s), 5, fill=INK)
    elif kind == "rowboat":
        d.polygon([P(30, 280), P(470, 280), P(410, 380), P(90, 380)], fill=(140, 90, 50), outline=INK)
        d.line([P(40, 300), P(460, 300)], fill=(110, 70, 40), width=8 * s)
        d.ellipse([P(215, 160), P(285, 230)], fill=(14, 12, 20))
        d.rounded_rectangle([P(210, 220), P(290, 290)], 20 * s, fill=(14, 12, 20))
        d.line([P(120, 200), P(380, 400)], fill=(160, 120, 70), width=12 * s)
        d.line([P(380, 200), P(120, 400)], fill=(160, 120, 70), width=12 * s)
    elif kind == "crown":
        d.polygon([P(70, 380), P(60, 170), P(150, 260), P(250, 120), P(350, 260), P(440, 170), P(430, 380)], fill=(235, 190, 60), outline=INK)
        d.rectangle([P(70, 360), P(430, 410)], fill=(220, 175, 50), outline=INK, width=lw)
        for x, c in ((140, (60, 150, 230)), (250, (220, 50, 70)), (360, (60, 150, 230))):
            d.ellipse([P(x - 22, 300), P(x + 22, 344)], fill=c, outline=INK, width=4 * s)
        for x, y in ((60, 170), (250, 120), (440, 170)):
            d.ellipse([P(x - 18, y - 18), P(x + 18, y + 18)], fill=(250, 250, 255), outline=INK, width=4 * s)
    elif kind == "jewels":  # diamond necklace
        d.arc([P(80, 40), P(420, 380)], 20, 160, fill=(230, 190, 60), width=10 * s)
        for i in range(9):
            a = math.radians(25 + i * 16.25)
            x, y = 250 + 170 * math.cos(a), 210 + 170 * math.sin(a)
            d.polygon([P(x, y - 24), P(x + 18, y), P(x, y + 24), P(x - 18, y)], fill=(200, 240, 255), outline=INK)
        d.polygon([P(250, 380), P(290, 430), P(250, 490), P(210, 430)], fill=(200, 240, 255), outline=INK)
    elif kind == "display":  # glass display case on a stand
        d.rectangle([P(80, 300), P(420, 480)], fill=(90, 60, 50), outline=INK, width=lw)
        d.rectangle([P(60, 60), P(440, 300)], fill=(200, 230, 245), outline=INK, width=lw)
        d.line([P(90, 90), P(160, 160)], fill=(255, 255, 255), width=10 * s)
        d.rectangle([P(120, 230), P(380, 290)], fill=(120, 40, 60))
    elif kind == "axe":
        d.line([P(120, 440), P(330, 120)], fill=(140, 100, 60), width=26 * s)
        d.polygon([P(290, 70), P(430, 120), P(400, 230), P(320, 170)], fill=(170, 175, 185), outline=INK)
    elif kind == "fire":
        for i, (x, h_) in enumerate(((180, 260), (260, 340), (330, 240))):
            d.polygon([P(x - 70, 460), P(x, 460 - h_), P(x + 70, 460)], fill=(250, 120, 40), outline=INK)
            d.polygon([P(x - 35, 460), P(x, 460 - h_ * 0.55), P(x + 35, 460)], fill=(255, 220, 80))
    elif kind == "lift_truck":  # truck with a furniture lift (ladder ramp) raised to the right
        d.rectangle([P(20, 360), P(300, 440)], fill=(230, 230, 225), outline=INK, width=lw)
        d.polygon([P(20, 380), P(20, 300), P(90, 300), P(110, 360)], fill=(230, 230, 225), outline=INK)
        for cx in (70, 250):
            d.ellipse([P(cx - 35, 410), P(cx + 35, 480)], fill=(40, 40, 46), outline=INK, width=5 * s)
        d.polygon([P(150, 360), P(470, 20), P(495, 40), P(185, 370)], fill=(200, 205, 215), outline=INK)
        for t in range(1, 8):
            x0, y0 = 150 + 320 * t / 8, 360 - 340 * t / 8
            d.line([P(x0, y0), P(x0 + 30, y0 + 12)], fill=INK, width=4 * s)
        d.rectangle([P(430, 0), P(495, 40)], fill=(240, 200, 60), outline=INK, width=4 * s)
    elif kind == "mona":  # small framed portrait, dark landscape behind a calm sitter
        d.rectangle([P(80, 40), P(420, 470)], fill=(200, 160, 70), outline=INK, width=lw)
        d.rectangle([P(110, 70), P(390, 440)], fill=(110, 120, 80))
        d.rectangle([P(110, 70), P(390, 200)], fill=(140, 150, 110))
        d.chord([P(170, 110), P(330, 330)], 180, 360, fill=(50, 35, 25))
        d.ellipse([P(195, 130), P(305, 260)], fill=(225, 190, 140), outline=INK, width=4 * s)
        d.arc([P(230, 205), P(270, 225)], 20, 160, fill=INK, width=4 * s)
        d.rounded_rectangle([P(150, 260), P(350, 460)], 70 * s, fill=(60, 45, 35))
    elif kind == "glider":  # handmade two-seat glider, side-ish view
        d.polygon([P(20, 230), P(480, 230), P(470, 260), P(30, 260)], fill=(210, 190, 150), outline=INK)
        d.polygon([P(150, 240), P(380, 230), P(420, 280), P(130, 300)], fill=(190, 170, 130), outline=INK)
        d.polygon([P(400, 260), P(470, 190), P(490, 200), P(450, 280)], fill=(210, 190, 150), outline=INK)
        for x in range(60, 460, 40):
            d.line([P(x, 232), P(x, 258)], fill=(150, 130, 95), width=3 * s)
    elif kind == "bathtub":
        d.rounded_rectangle([P(40, 220), P(460, 380)], 60 * s, fill=(240, 240, 245), outline=INK, width=lw)
        d.rectangle([P(70, 230), P(430, 280)], fill=(150, 150, 145))
        for x in (100, 400):
            d.rectangle([P(x - 15, 370), P(x + 15, 430)], fill=(200, 170, 60), outline=INK, width=4 * s)
    elif kind == "soup":  # bowl of miso soup
        d.chord([P(80, 180), P(420, 460)], 0, 180, fill=(170, 50, 40), outline=INK, width=lw)
        d.ellipse([P(80, 230), P(420, 330)], fill=(200, 150, 80), outline=INK, width=lw)
        for x, y in ((180, 270), (260, 290), (320, 265)):
            d.rectangle([P(x - 15, y - 10), P(x + 15, y + 10)], fill=(250, 245, 230))
        for x in (190, 250, 310):
            d.arc([P(x - 20, 100), P(x + 20, 200)], 100, 260, fill=(220, 220, 230), width=6 * s)
    elif kind == "cigarette":
        d.rectangle([P(80, 235), P(380, 265)], fill=(250, 250, 245), outline=INK, width=4 * s)
        d.rectangle([P(80, 235), P(150, 265)], fill=(220, 150, 70), outline=INK, width=4 * s)
        d.rectangle([P(370, 235), P(400, 265)], fill=(240, 90, 40))
        for i in range(3):
            d.arc([P(400 + i * 10, 120 - i * 30), P(450 + i * 10, 230 - i * 30)], 200, 340, fill=(200, 200, 210), width=5 * s)
    elif kind == "rusty_bolt":  # door bolt turning brown
        d.rectangle([P(60, 200), P(440, 300)], fill=(150, 110, 70), outline=INK, width=lw)
        d.rectangle([P(180, 140), P(240, 200)], fill=(150, 110, 70), outline=INK, width=lw)
        rng_ = random.Random(3)
        for _ in range(30):
            x, y = rng_.randrange(70, 430), rng_.randrange(210, 290)
            d.ellipse([P(x - 12, y - 12), P(x + 12, y + 12)], fill=(120, 60, 30))
    elif kind == "drainpipe":
        d.rectangle([P(190, 0), P(310, 500)], fill=(130, 135, 140), outline=INK, width=lw)
        for y in (120, 300):
            d.rectangle([P(175, y), P(325, y + 30)], fill=(110, 115, 120), outline=INK, width=4 * s)
    elif kind == "exclaim":
        d.text(P(250, 250), "!", font=font(F_HEAVY, 420 * s), fill=(255, 70, 60), anchor="mm", stroke_width=10 * s, stroke_fill=INK)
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
    if kind in ("office", "fbi_office"):
        im = Image.new("RGB", (w, h), (176, 160, 130))
        d = ImageDraw.Draw(im)
        for x in range(0, w, 90 * SS):
            d.line([x, 0, x, h * 0.80], fill=(160, 144, 116), width=6 * SS)
        if kind == "fbi_office":
            d.rectangle([w * 0.10, h * 0.12, w * 0.48, h * 0.34], fill=(240, 236, 220), outline=INK, width=6 * SS)
            d.text((w * 0.29, h * 0.23), "FBI", font=font(F_HEAVY, 120 * SS), fill=(30, 50, 110), anchor="mm")
        else:  # wall clock
            cx_, cy_, r_ = w * 0.29, h * 0.22, 110 * SS
            d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=(245, 242, 230), outline=INK, width=8 * SS)
            d.line([cx_, cy_, cx_, cy_ - r_ * 0.7], fill=INK, width=8 * SS)
            d.line([cx_, cy_, cx_ + r_ * 0.5, cy_ + r_ * 0.2], fill=INK, width=8 * SS)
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
    if kind == "house_night":  # quiet suburban house at night, front door centered
        im = vgrad(w, h, (16, 20, 44), (50, 52, 84))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 50, 5)
        d.rectangle([0, h * 0.80, w, h], fill=(40, 60, 40))
        hx0, hx1, hy0 = w * 0.18, w * 0.82, h * 0.40
        d.rectangle([hx0, hy0, hx1, h * 0.80], fill=(120, 96, 80), outline=INK, width=6 * SS)
        d.polygon([(hx0 - 40 * SS, hy0), (hx1 + 40 * SS, hy0), (w * 0.5, h * 0.24)], fill=(70, 40, 40), outline=INK)
        for wx in (0.27, 0.73):
            d.rectangle([w * wx - 70 * SS, h * 0.48, w * wx + 70 * SS, h * 0.58], fill=(40, 44, 70), outline=INK, width=5 * SS)
        d.rectangle([w * 0.5 - 95 * SS, h * 0.80 - 0.30 * h, w * 0.5 + 95 * SS, h * 0.80], fill=(70, 46, 36), outline=INK, width=6 * SS)
        d.ellipse([w * 0.5 + 55 * SS, h * 0.66, w * 0.5 + 75 * SS, h * 0.66 + 20 * SS], fill=(230, 200, 90))
        # phone line to the house
        d.line([(0, h * 0.30), (hx0, h * 0.44)], fill=INK, width=4 * SS)
        d.rectangle([0, h * 0.26, 14 * SS, h * 0.80], fill=(80, 60, 40))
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
    if kind == "theater_night":  # 1930s movie theater front with a lit marquee
        im = vgrad(w, h, (20, 24, 50), (60, 60, 90))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 50, 6)
        d.rectangle([w * 0.08, h * 0.22, w * 0.92, h * 0.80], fill=(120, 60, 50), outline=INK, width=8 * SS)
        d.rectangle([w * 0.02, h * 0.36, w * 0.98, h * 0.48], fill=(240, 220, 170), outline=INK, width=8 * SS)
        for x in np.linspace(w * 0.04, w * 0.96, 22):
            for y in (h * 0.375, h * 0.465):
                d.ellipse([x - 9 * SS, y - 9 * SS, x + 9 * SS, y + 9 * SS], fill=(255, 210, 80))
        d.text((w * 0.5, h * 0.42), "THEATER", font=font(F_HEAVY, 80 * SS), fill=(180, 30, 30), anchor="mm")
        d.rectangle([w * 0.35, h * 0.56, w * 0.65, h * 0.80], fill=(40, 30, 30), outline=INK, width=8 * SS)
        for x in (0.14, 0.72):
            d.rectangle([w * x, h * 0.54, w * (x + 0.14), h * 0.72], fill=(240, 230, 200), outline=INK, width=6 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(50, 50, 56))
        return down(im)
    if kind == "museum_empty":  # gallery wall with three empty gold frames
        im = vgrad(w, h, (120, 40, 45), (90, 30, 34))
        d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.70, w, h * 0.72], fill=(200, 170, 120), outline=INK, width=5 * SS)
        for cx, cy in ((0.22, 0.27), (0.5, 0.22), (0.78, 0.27)):
            fw = w * 0.25
            x0, y0 = w * cx - fw / 2, h * cy - fw / 2
            d.rectangle([x0, y0, x0 + fw, y0 + fw], fill=(205, 160, 60), outline=INK, width=8 * SS)
            i_ = fw * 0.12
            d.rectangle([x0 + i_, y0 + i_, x0 + fw - i_, y0 + fw - i_], fill=(60, 44, 40), outline=INK, width=6 * SS)
            d.rectangle([w * cx - 40 * SS, y0 + fw + 30 * SS, w * cx + 40 * SS, y0 + fw + 60 * SS], fill=(235, 230, 215))
        d.rectangle([0, h * 0.80, w, h], fill=(120, 80, 50))
        for x in range(0, w, 160 * SS):
            d.line([x, h * 0.80, x - 200 * SS, h], fill=(100, 66, 40), width=5 * SS)
        return down(im)
    if kind == "museum_door":  # museum side entrance at night, door centered, intercom right
        im = vgrad(w, h, (16, 20, 44), (50, 50, 80))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 60, 12)
        _brick_wall(d, w, h, (150, 110, 90), (110, 80, 66), int(h * 0.18), int(h * 0.80))
        d.rectangle([w * 0.38, h * 0.42, w * 0.62, h * 0.80], fill=(70, 50, 40), outline=INK, width=8 * SS)
        d.ellipse([w * 0.57, h * 0.60, w * 0.59, h * 0.615], fill=(220, 180, 60))
        d.rectangle([w * 0.66, h * 0.52, w * 0.72, h * 0.60], fill=(170, 175, 185), outline=INK, width=6 * SS)
        d.ellipse([w * 0.675, h * 0.54, w * 0.705, h * 0.56], fill=(40, 40, 46))
        glow = Image.new("L", (w, h), 0)
        ImageDraw.Draw(glow).ellipse([w * 0.3, h * 0.25, w * 0.7, h * 0.55], fill=110)
        glow = glow.filter(ImageFilter.GaussianBlur(90 * SS))
        im = Image.composite(Image.new("RGB", (w, h), (255, 225, 150)), im, glow)
        d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.80, w, h], fill=(50, 50, 56))
        return down(im)
    if kind == "prison_gate":  # daytime: high wall across, steel main gate centered, tower right
        im = vgrad(w, h, (150, 175, 200), (205, 215, 222))
        d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.42, w, h * 0.80], fill=(175, 172, 165), outline=INK, width=8 * SS)
        for x in range(0, w, 70 * SS):
            d.line([x, h * 0.36, x, h * 0.42], fill=(80, 80, 80), width=4 * SS)
        d.line([0, h * 0.36, w, h * 0.36], fill=(80, 80, 80), width=4 * SS)
        d.rectangle([w * 0.32, h * 0.50, w * 0.68, h * 0.80], fill=(90, 100, 110), outline=INK, width=8 * SS)
        for x in np.linspace(w * 0.35, w * 0.65, 9):
            d.line([x, h * 0.50, x, h * 0.80], fill=(60, 66, 74), width=6 * SS)
        d.rectangle([w * 0.80, h * 0.14, w * 0.94, h * 0.42], fill=(150, 140, 120), outline=INK, width=6 * SS)
        d.rectangle([w * 0.77, h * 0.10, w * 0.97, h * 0.16], fill=(100, 90, 80), outline=INK, width=6 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(110, 110, 112))
        d.line([0, h * 0.90, w, h * 0.90], fill=(240, 220, 90), width=8 * SS)
        return down(im)
    if kind == "dock":  # plain wooden freight room (shipping office, loading dock)
        im = vgrad(w, h, (196, 160, 116), (170, 132, 92))
        d = ImageDraw.Draw(im)
        for i in range(0, 40):
            x = w * i / 18
            d.line([x, 0, x, h * 0.78], fill=(150, 112, 76), width=5 * SS)
        d.rectangle([0, h * 0.78, w, h], fill=(110, 84, 60))
        d.line([0, h * 0.78, w, h * 0.78], fill=INK, width=6 * SS)
        for (x0, y0, x1, y1) in ((0.04, 0.55, 0.2, 0.78), (0.82, 0.6, 0.97, 0.78), (0.86, 0.45, 0.96, 0.6)):
            d.rectangle([w * x0, h * y0, w * x1, h * y1], fill=(186, 140, 90), outline=INK, width=5 * SS)
            d.line([w * x0, h * y0, w * x1, h * y1], fill=(150, 106, 62), width=6 * SS)
        return down(im)
    if kind == "warehouse":  # big brick warehouse prison by day
        im = vgrad(w, h, (150, 175, 200), (205, 215, 222))
        d = ImageDraw.Draw(im)
        _brick_wall(d, w, h, (160, 90, 70), (120, 70, 56), int(h * 0.20), int(h * 0.80))
        for r in range(4):
            for c_ in range(6):
                x0, y0 = w * (0.08 + c_ * 0.15), h * (0.26 + r * 0.13)
                d.rectangle([x0, y0, x0 + w * 0.08, y0 + h * 0.07], fill=(40, 44, 60), outline=INK, width=5 * SS)
                for bx in range(3):
                    xx = x0 + w * 0.02 * (bx + 1)
                    d.line([xx, y0, xx, y0 + h * 0.07], fill=(150, 150, 150), width=3 * SS)
        d.rectangle([w * 0.2, h * 0.15, w * 0.8, h * 0.21], fill=(240, 236, 220), outline=INK, width=6 * SS)
        d.text((w * 0.5, h * 0.18), "LIBBY PRISON", font=font(F_HEAVY, 80 * SS), fill=INK, anchor="mm")
        d.rectangle([0, h * 0.80, w, h], fill=(150, 130, 90))
        return down(im)
    if kind == "cellar":  # dark stone basement, stairs coming down on the left
        im = vgrad(w, h, (40, 36, 34), (22, 20, 20))
        d = ImageDraw.Draw(im)
        rng = random.Random(14)
        for _ in range(70):
            x, y = rng.randrange(w), rng.randrange(int(h * 0.78))
            d.rounded_rectangle([x, y, x + rng.randrange(80, 160) * SS, y + rng.randrange(40, 80) * SS], 12 * SS, fill=(56, 50, 46))
        for i in range(7):
            y0 = h * 0.30 + i * h * 0.07
            d.rectangle([0, y0, w * (0.16 + i * 0.05), y0 + h * 0.07], fill=(90, 80, 70), outline=INK, width=5 * SS)
        glow = Image.new("L", (w, h), 0)
        ImageDraw.Draw(glow).ellipse([-w * 0.2, -h * 0.1, w * 0.4, h * 0.5], fill=90)
        glow = glow.filter(ImageFilter.GaussianBlur(100 * SS))
        im = Image.composite(Image.new("RGB", (w, h), (255, 220, 150)), im, glow)
        d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.80, w, h], fill=(36, 32, 30))
        return down(im)
    if kind == "woods_night":  # dark pine woods with a lonely road
        im = vgrad(w, h, (10, 14, 34), (34, 44, 70))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 90, 21)
        d.ellipse([w * 0.70, h * 0.08, w * 0.82, h * 0.08 + w * 0.12], fill=(240, 236, 200))
        rng = random.Random(6)
        for layer, (col, base, hmin) in enumerate((((24, 44, 40), 0.62, 0.22), ((16, 30, 28), 0.80, 0.30))):
            x = -100 * SS
            while x < w:
                th = rng.uniform(hmin, hmin + 0.12) * h
                tw = rng.uniform(0.10, 0.16) * w
                d.polygon([(x, h * base), (x + tw / 2, h * base - th), (x + tw, h * base)], fill=col, outline=INK)
                x += tw * 0.7
        d.rectangle([0, h * 0.80, w, h], fill=(36, 34, 32))
        d.polygon([(w * 0.42, h * 0.80), (w * 0.58, h * 0.80), (w * 0.80, h), (w * 0.20, h)], fill=(70, 64, 56))
        return down(im)
    if kind == "hospital":  # pale room, bed on the left, heart monitor, window
        im = vgrad(w, h, (225, 235, 235), (200, 215, 215))
        d = ImageDraw.Draw(im)
        d.rectangle([w * 0.62, h * 0.18, w * 0.90, h * 0.40], fill=(150, 190, 230), outline=INK, width=8 * SS)
        d.line([w * 0.76, h * 0.18, w * 0.76, h * 0.40], fill=INK, width=6 * SS)
        d.rectangle([w * 0.08, h * 0.40, w * 0.24, h * 0.52], fill=(40, 44, 50), outline=INK, width=6 * SS)
        d.line([w * 0.09, h * 0.47, w * 0.13, h * 0.47, w * 0.15, h * 0.43, w * 0.17, h * 0.50, w * 0.19, h * 0.47, w * 0.23, h * 0.47],
               fill=(80, 230, 120), width=5 * SS)
        d.rounded_rectangle([w * 0.04, h * 0.64, w * 0.50, h * 0.74], 20 * SS, fill=(250, 250, 250), outline=INK, width=6 * SS)
        d.rectangle([w * 0.04, h * 0.60, w * 0.08, h * 0.80], fill=(170, 175, 185), outline=INK, width=5 * SS)
        d.rectangle([w * 0.46, h * 0.66, w * 0.50, h * 0.80], fill=(170, 175, 185), outline=INK, width=5 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(170, 185, 185))
        return down(im)
    if kind == "newgate_cut":  # cross-section: cell bottom-left, chimney up the middle, rooms, roof
        im = vgrad(w, h, (16, 20, 44), (40, 44, 80))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 50, 3)
        d.rectangle([w * 0.12, h * 0.22, w * 0.88, h * 0.86], fill=(120, 110, 100), outline=INK, width=10 * SS)
        d.polygon([(w * 0.08, h * 0.22), (w * 0.5, h * 0.10), (w * 0.92, h * 0.22)], fill=(80, 60, 50), outline=INK)
        for y in (0.38, 0.54, 0.70):
            d.rectangle([w * 0.12, h * y, w * 0.88, h * y + 14 * SS], fill=(90, 80, 70))
        d.rectangle([w * 0.44, h * 0.14, w * 0.56, h * 0.86], fill=(40, 34, 30), outline=INK, width=6 * SS)
        d.rectangle([w * 0.44, h * 0.08, w * 0.56, h * 0.14], fill=(140, 70, 50), outline=INK, width=6 * SS)
        d.rectangle([0, h * 0.86, w, h], fill=(50, 50, 56))
        return down(im)
    if kind == "airport_night":  # cargo building with a plane tail and runway lights
        im = vgrad(w, h, (14, 18, 40), (44, 50, 84))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 70, 17)
        d.polygon([(w * 0.62, h * 0.50), (w * 0.74, h * 0.24), (w * 0.82, h * 0.24), (w * 0.80, h * 0.50)], fill=(230, 230, 235), outline=INK)
        d.rectangle([w * 0.74, h * 0.30, w * 0.81, h * 0.34], fill=(40, 70, 160))
        d.rectangle([w * 0.06, h * 0.44, w * 0.70, h * 0.80], fill=(150, 150, 140), outline=INK, width=8 * SS)
        d.rectangle([w * 0.06, h * 0.44, w * 0.70, h * 0.50], fill=(110, 110, 104), outline=INK, width=6 * SS)
        d.text((w * 0.38, h * 0.47), "CARGO", font=font(F_HEAVY, 70 * SS), fill=(250, 250, 240), anchor="mm")
        for x in (0.12, 0.30, 0.48):
            d.rectangle([w * x, h * 0.58, w * (x + 0.14), h * 0.80], fill=(100, 104, 110), outline=INK, width=6 * SS)
            for y in np.linspace(h * 0.60, h * 0.78, 6):
                d.line([w * x, y, w * (x + 0.14), y], fill=(80, 84, 90), width=4 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(50, 50, 56))
        for x in np.linspace(0, w, 14):
            d.ellipse([x - 8 * SS, h * 0.88 - 8 * SS, x + 8 * SS, h * 0.88 + 8 * SS], fill=(255, 210, 80))
        return down(im)
    if kind == "shops_cut":  # three storefronts (shop, restaurant, bank) above, soil below
        im = Image.new("RGB", (w, h), (120, 84, 52))
        d = ImageDraw.Draw(im)
        gy = int(h * 0.42)
        d.rectangle([0, 0, w, gy], fill=(24, 30, 60))
        _stars(d, w, gy * 2, 40, seed=5)
        for i, (lab, col) in enumerate((("SHOP", (90, 130, 170)), ("RESTAURANT", (200, 120, 60)), ("BANK", (150, 150, 140)))):
            x0 = w * (0.06 + i * 0.30)
            d.rectangle([x0, gy - h * 0.20, x0 + w * 0.28, gy], fill=col, outline=INK, width=8 * SS)
            d.rectangle([x0 + w * 0.02, gy - h * 0.19, x0 + w * 0.26, gy - h * 0.15], fill=(250, 245, 230), outline=INK, width=5 * SS)
            d.text((x0 + w * 0.14, gy - h * 0.17), lab, font=font(F_HEAVY, 46 * SS), fill=INK, anchor="mm")
            d.rectangle([x0 + w * 0.10, gy - h * 0.10, x0 + w * 0.18, gy], fill=(60, 44, 36), outline=INK, width=5 * SS)
        d.rectangle([0, gy, w, gy + 20 * SS], fill=(60, 60, 66))
        for c1, y0 in (((132, 94, 58), 0.50), ((110, 76, 46), 0.66), ((96, 66, 40), 0.82)):
            d.rectangle([0, h * y0, w, h], fill=c1)
        d.rectangle([w * 0.70, h * 0.50, w * 0.92, h * 0.66], fill=(150, 156, 162), outline=INK, width=8 * SS)
        d.text((w * 0.81, h * 0.58), "VAULT", font=font(F_HEAVY, 60 * SS), fill=INK, anchor="mm")
        return down(im)
    if kind in ("depot_night", "warehouse_night"):  # big secure depot behind a fence
        im = vgrad(w, h, (16, 20, 44), (50, 54, 84))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 60, 19)
        d.rectangle([w * 0.10, h * 0.40, w * 0.90, h * 0.80], fill=(170, 170, 165), outline=INK, width=8 * SS)
        d.rectangle([w * 0.10, h * 0.40, w * 0.90, h * 0.46], fill=(40, 80, 150), outline=INK, width=6 * SS)
        d.text((w * 0.5, h * 0.43), "CASH DEPOT" if kind == "depot_night" else "WAREHOUSE", font=font(F_HEAVY, 70 * SS), fill=(250, 250, 240), anchor="mm")
        d.rectangle([w * 0.36, h * 0.56, w * 0.64, h * 0.80], fill=(100, 104, 110), outline=INK, width=6 * SS)
        for y in np.linspace(h * 0.58, h * 0.78, 7):
            d.line([w * 0.36, y, w * 0.64, y], fill=(80, 84, 90), width=4 * SS)
        for x in range(0, w, 50 * SS):
            d.line([x, h * 0.70, x, h * 0.80], fill=(90, 90, 96), width=4 * SS)
        d.line([0, h * 0.70, w, h * 0.70], fill=(90, 90, 96), width=5 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(50, 50, 56))
        return down(im)
    if kind == "sky_night":  # night sky, clouds, dark forest far below
        im = vgrad(w, h, (8, 10, 28), (30, 36, 60))
        d = ImageDraw.Draw(im)
        _stars(d, w, h, 120, 33)
        rng = random.Random(12)
        for _ in range(7):
            cx, cy = rng.uniform(0, w), rng.uniform(h * 0.15, h * 0.6)
            for k in range(4):
                r = rng.uniform(60, 130) * SS
                d.ellipse([cx + k * 90 * SS - r, cy - r * 0.5, cx + k * 90 * SS + r, cy + r * 0.5], fill=(60, 66, 96))
        x = -50 * SS
        while x < w:
            tw = rng.uniform(0.05, 0.09) * w
            th = rng.uniform(0.08, 0.14) * h
            d.polygon([(x, h), (x + tw / 2, h * 0.86 - th), (x + tw, h)], fill=(10, 22, 18), outline=INK)
            x += tw * 0.6
        return down(im)
    if kind == "river_day":  # sandy riverbank in daylight
        im = vgrad(w, h, (140, 190, 230), (200, 225, 240))
        d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.42, w, h * 0.60], fill=(70, 120, 170))
        for y in (0.46, 0.51, 0.56):
            d.line([w * 0.1, h * y, w * 0.4, h * y], fill=(150, 190, 220), width=6 * SS)
            d.line([w * 0.55, h * (y + 0.02), w * 0.9, h * (y + 0.02)], fill=(150, 190, 220), width=6 * SS)
        d.rectangle([0, h * 0.30, w, h * 0.42], fill=(40, 90, 60))
        d.rectangle([0, h * 0.60, w, h], fill=(220, 195, 140))
        rng = random.Random(4)
        for _ in range(80):
            x, y, r = rng.randrange(w), rng.randrange(int(h * 0.62), h), rng.randrange(3, 8) * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 175, 120))
        return down(im)
    if kind == "cabin":  # airplane cabin: seats in rows, windows
        im = vgrad(w, h, (225, 220, 205), (195, 190, 175))
        d = ImageDraw.Draw(im)
        for x in np.linspace(w * 0.08, w * 0.92, 6):
            d.rounded_rectangle([x - 40 * SS, h * 0.22, x + 40 * SS, h * 0.30], 30 * SS, fill=(150, 190, 230), outline=INK, width=5 * SS)
        d.rectangle([0, h * 0.10, w, h * 0.14], fill=(240, 240, 235), outline=INK, width=5 * SS)
        for x in np.linspace(w * 0.0, w * 0.85, 4):
            d.rounded_rectangle([x, h * 0.50, x + w * 0.18, h * 0.78], 30 * SS, fill=(60, 80, 140), outline=INK, width=6 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(120, 60, 60))
        return down(im)
    if kind == "fortaleza_cut":  # lawn shop (left), street, bank (right) above; soil and vault below
        im = Image.new("RGB", (w, h), (120, 84, 52))
        d = ImageDraw.Draw(im)
        gy = int(h * 0.42)
        d.rectangle([0, 0, w, gy], fill=(140, 190, 230))
        d.rectangle([w * 0.05, gy - h * 0.18, w * 0.33, gy], fill=(230, 210, 170), outline=INK, width=8 * SS)
        d.polygon([(w * 0.03, gy - h * 0.18), (w * 0.19, gy - h * 0.26), (w * 0.35, gy - h * 0.18)], fill=(170, 80, 60), outline=INK)
        d.rectangle([w * 0.07, gy - h * 0.16, w * 0.31, gy - h * 0.12], fill=(70, 160, 70), outline=INK, width=5 * SS)
        d.text((w * 0.19, gy - h * 0.14), "LAWNS", font=font(F_HEAVY, 50 * SS), fill=(255, 255, 255), anchor="mm")
        d.rectangle([w * 0.15, gy - h * 0.09, w * 0.23, gy], fill=(110, 70, 40), outline=INK, width=5 * SS)
        d.rectangle([w * 0.36, gy - 16 * SS, w * 0.62, gy], fill=(60, 60, 66))
        for x in np.linspace(w * 0.38, w * 0.60, 4):
            d.line([x, gy - 8 * SS, x + 40 * SS, gy - 8 * SS], fill=(240, 220, 90), width=5 * SS)
        d.rectangle([w * 0.65, gy - h * 0.24, w * 0.96, gy], fill=(200, 200, 195), outline=INK, width=8 * SS)
        for x in np.linspace(w * 0.68, w * 0.90, 5):
            d.rectangle([x, gy - h * 0.18, x + 24 * SS, gy], fill=(230, 230, 225), outline=INK, width=4 * SS)
        d.rectangle([w * 0.65, gy - h * 0.27, w * 0.96, gy - h * 0.24], fill=(120, 120, 116), outline=INK, width=6 * SS)
        d.text((w * 0.805, gy - h * 0.255), "BANK", font=font(F_HEAVY, 46 * SS), fill=(250, 250, 240), anchor="mm")
        for c1, y0 in (((132, 94, 58), 0.48), ((110, 76, 46), 0.64), ((96, 66, 40), 0.80)):
            d.rectangle([0, h * y0, w, h], fill=c1)
        d.rectangle([w * 0.70, h * 0.52, w * 0.94, h * 0.70], fill=(150, 156, 162), outline=INK, width=8 * SS)
        d.text((w * 0.82, h * 0.61), "VAULT", font=font(F_HEAVY, 60 * SS), fill=INK, anchor="mm")
        return down(im)
    if kind == "compound":  # hilltop prison compound with a soccer field and guard posts
        im = vgrad(w, h, (130, 180, 225), (200, 220, 235))
        d = ImageDraw.Draw(im)
        d.ellipse([-w * 0.3, h * 0.25, w * 0.7, h * 0.7], fill=(60, 120, 70))
        d.ellipse([w * 0.3, h * 0.28, w * 1.3, h * 0.72], fill=(70, 135, 80))
        d.rectangle([0, h * 0.45, w, h], fill=(80, 150, 80))
        d.rectangle([w * 0.12, h * 0.30, w * 0.62, h * 0.47], fill=(235, 225, 200), outline=INK, width=8 * SS)
        d.polygon([(w * 0.10, h * 0.30), (w * 0.37, h * 0.24), (w * 0.64, h * 0.30)], fill=(170, 80, 60), outline=INK)
        for x in np.linspace(w * 0.16, w * 0.56, 6):
            d.rectangle([x, h * 0.35, x + 40 * SS, h * 0.40], fill=(120, 170, 220), outline=INK, width=4 * SS)
        d.rectangle([w * 0.76, h * 0.24, w * 0.86, h * 0.47], fill=(150, 140, 120), outline=INK, width=6 * SS)
        d.rectangle([w * 0.73, h * 0.20, w * 0.89, h * 0.25], fill=(100, 90, 80), outline=INK, width=6 * SS)
        d.rectangle([w * 0.08, h * 0.56, w * 0.92, h * 0.78], fill=(90, 170, 90), outline=(250, 250, 250), width=8 * SS)
        d.line([w * 0.5, h * 0.56, w * 0.5, h * 0.78], fill=(250, 250, 250), width=6 * SS)
        d.ellipse([w * 0.44, h * 0.63, w * 0.56, h * 0.71], outline=(250, 250, 250), width=6 * SS)
        for x in (0.08, 0.92):
            d.rectangle([w * x - 10 * SS, h * 0.62, w * x + 10 * SS, h * 0.72], outline=(250, 250, 250), width=6 * SS)
        d.line([0, h * 0.50, w, h * 0.50], fill=(90, 90, 96), width=6 * SS)
        for x in range(0, w, 50 * SS):
            d.line([x, h * 0.47, x, h * 0.53], fill=(90, 90, 96), width=4 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(120, 100, 70))
        return down(im)
    if kind == "sea_storm":  # stormy night sea, island prison far left, mainland far right
        im = vgrad(w, h, (20, 24, 36), (50, 56, 70))
        d = ImageDraw.Draw(im)
        for cx in np.linspace(0, w, 7):
            d.ellipse([cx - 220 * SS, h * 0.02, cx + 220 * SS, h * 0.2], fill=(40, 44, 56))
        d.line([w * 0.62, h * 0.05, w * 0.58, h * 0.16, w * 0.64, h * 0.17, w * 0.58, h * 0.30], fill=(255, 250, 200), width=8 * SS)
        d.rectangle([0, h * 0.40, w, h], fill=(26, 50, 74))
        _waves(d, w, int(h * 0.42), h, (90, 130, 160), 7)
        d.ellipse([-w * 0.1, h * 0.34, w * 0.25, h * 0.46], fill=(70, 80, 60), outline=INK, width=6 * SS)
        d.rectangle([w * 0.02, h * 0.31, w * 0.14, h * 0.38], fill=(140, 140, 130), outline=INK, width=5 * SS)
        d.ellipse([w * 0.80, h * 0.36, w * 1.2, h * 0.46], fill=(60, 90, 60), outline=INK, width=6 * SS)
        rng = random.Random(9)
        for _ in range(160):
            x, y = rng.randrange(w), rng.randrange(h)
            d.line([x, y, x - 14 * SS, y + 50 * SS], fill=(150, 170, 190), width=3 * SS)
        return down(im)
    if kind in ("museum_ext_night", "museum_ext_day"):  # grand palace-style museum front, big upper window
        night = kind.endswith("night")
        im = vgrad(w, h, (16, 20, 44) if night else (140, 185, 230), (50, 54, 84) if night else (205, 220, 235))
        d = ImageDraw.Draw(im)
        if night:
            _stars(d, w, h, 60, 23)
        wall = (170, 160, 140) if night else (225, 210, 175)
        d.rectangle([w * 0.04, h * 0.24, w * 0.96, h * 0.80], fill=wall, outline=INK, width=8 * SS)
        d.rectangle([w * 0.04, h * 0.20, w * 0.96, h * 0.25], fill=mix(wall, (0, 0, 0), 0.2), outline=INK, width=6 * SS)
        for x in np.linspace(w * 0.10, w * 0.82, 5):
            d.rectangle([x, h * 0.30, x + w * 0.08, h * 0.44], fill=(40, 50, 70) if night else (120, 160, 200), outline=INK, width=5 * SS)
            d.rectangle([x, h * 0.54, x + w * 0.08, h * 0.70], fill=(40, 50, 70) if night else (120, 160, 200), outline=INK, width=5 * SS)
        d.rectangle([w * 0.40, h * 0.62, w * 0.60, h * 0.80], fill=(90, 70, 50), outline=INK, width=6 * SS)
        if night:
            for x in (0.02, 0.98):
                d.line([w * x, h * 0.50, w * x, h * 0.80], fill=(60, 60, 66), width=10 * SS)
                d.ellipse([w * x - 26 * SS, h * 0.48, w * x + 26 * SS, h * 0.52], fill=(255, 220, 120))
        d.rectangle([0, h * 0.80, w, h], fill=(60, 60, 66) if night else (170, 165, 155))
        return down(im)
    if kind == "castle":  # Colditz-style castle on a steep hill
        im = vgrad(w, h, (130, 160, 200), (200, 210, 220))
        d = ImageDraw.Draw(im)
        d.polygon([(0, h), (0, h * 0.62), (w * 0.3, h * 0.50), (w * 0.7, h * 0.50), (w, h * 0.62), (w, h)], fill=(70, 110, 60), outline=INK)
        d.rectangle([w * 0.12, h * 0.26, w * 0.88, h * 0.52], fill=(225, 215, 190), outline=INK, width=8 * SS)
        d.polygon([(w * 0.10, h * 0.26), (w * 0.5, h * 0.15), (w * 0.90, h * 0.26)], fill=(160, 70, 50), outline=INK)
        d.rectangle([w * 0.70, h * 0.10, w * 0.80, h * 0.30], fill=(225, 215, 190), outline=INK, width=6 * SS)
        d.polygon([(w * 0.68, h * 0.10), (w * 0.75, h * 0.03), (w * 0.82, h * 0.10)], fill=(70, 90, 80), outline=INK)
        for r in range(3):
            for x in np.linspace(w * 0.16, w * 0.80, 9):
                d.rectangle([x, h * (0.30 + r * 0.07), x + 26 * SS, h * (0.34 + r * 0.07)], fill=(60, 60, 70))
        d.rectangle([0, h * 0.86, w, h], fill=(60, 90, 50))
        return down(im)
    if kind == "snow_prison":  # snowy prison at night
        im = vgrad(w, h, (30, 36, 60), (80, 90, 120))
        d = ImageDraw.Draw(im)
        d.rectangle([w * 0.08, h * 0.36, w * 0.92, h * 0.78], fill=(150, 150, 150), outline=INK, width=8 * SS)
        d.polygon([(w * 0.06, h * 0.36), (w * 0.5, h * 0.26), (w * 0.94, h * 0.36)], fill=(240, 245, 250), outline=INK)
        for x in np.linspace(w * 0.14, w * 0.80, 6):
            d.rectangle([x, h * 0.46, x + 40 * SS, h * 0.54], fill=(40, 44, 60), outline=INK, width=4 * SS)
        d.rectangle([0, h * 0.78, w, h], fill=(235, 240, 248))
        rng = random.Random(5)
        for _ in range(220):
            x, y, r = rng.randrange(w), rng.randrange(h), rng.randrange(3, 9) * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 250, 255))
        return down(im)
    if kind == "jewelry_store":  # bright luxury jewelry shop interior
        im = vgrad(w, h, (245, 238, 225), (220, 210, 195))
        d = ImageDraw.Draw(im)
        d.rectangle([w * 0.1, h * 0.08, w * 0.9, h * 0.14], fill=(30, 30, 36))
        d.text((w * 0.5, h * 0.11), "JEWELRY", font=font(F_HEAVY, 70 * SS), fill=(230, 200, 120), anchor="mm")
        for x in (0.06, 0.38, 0.70):
            d.rectangle([w * x, h * 0.50, w * (x + 0.26), h * 0.66], fill=(200, 230, 245), outline=INK, width=6 * SS)
            d.rectangle([w * x, h * 0.66, w * (x + 0.26), h * 0.80], fill=(60, 40, 40), outline=INK, width=6 * SS)
            for k in range(3):
                cx = w * (x + 0.05 + k * 0.08)
                d.polygon([(cx, h * 0.57), (cx + 14 * SS, h * 0.59), (cx, h * 0.61), (cx - 14 * SS, h * 0.59)], fill=(255, 255, 255), outline=INK)
        for x in (0.15, 0.5, 0.85):
            d.ellipse([w * x - 40 * SS, h * 0.20, w * x + 40 * SS, h * 0.24], fill=(255, 240, 180))
        d.rectangle([0, h * 0.80, w, h], fill=(200, 190, 170))
        return down(im)
    if kind == "shower":
        im = Image.new("RGB", (w, h), (200, 214, 214))
        d = ImageDraw.Draw(im)
        t_ = 120 * SS
        for y in range(0, int(h * 0.80), t_):
            for x in range(0, w, t_):
                d.rectangle([x + 3 * SS, y + 3 * SS, x + t_ - 3 * SS, y + t_ - 3 * SS], fill=(214, 228, 228), outline=(170, 186, 186), width=3 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(150, 165, 168))
        d.line([0, h * 0.80, w, h * 0.80], fill=INK, width=8 * SS)
        # shower pipe + head
        d.line([w * 0.62, h * 0.10, w * 0.62, h * 0.28], fill=(150, 150, 160), width=18 * SS)
        d.line([w * 0.62, h * 0.28, w * 0.70, h * 0.30], fill=(150, 150, 160), width=18 * SS)
        d.ellipse([w * 0.66, h * 0.28, w * 0.78, h * 0.33], fill=(180, 180, 190), outline=INK, width=6 * SS)
        # low half wall (the blind spot)
        d.rectangle([w * 0.02, h * 0.62, w * 0.36, h * 0.80], fill=(170, 186, 188), outline=INK, width=8 * SS)
        # drain
        d.ellipse([w * 0.62, h * 0.86, w * 0.74, h * 0.90], fill=(90, 96, 100), outline=INK, width=5 * SS)
        return down(im)
    if kind == "earth":  # cross-section: surface with prison (left) and house (right), soil below
        im = Image.new("RGB", (w, h), (120, 84, 52))
        d = ImageDraw.Draw(im)
        gy = int(h * 0.30)
        d.rectangle([0, 0, w, gy], fill=(28, 34, 66))
        _stars(d, w, gy * 2, 60, seed=4)
        d.rectangle([0, gy, w, gy + 26 * SS], fill=(70, 120, 60))
        for i, (c1, y0) in enumerate([((132, 94, 58), 0.36), ((110, 76, 46), 0.52), ((96, 66, 40), 0.70), ((82, 56, 34), 0.86)]):
            d.rectangle([0, h * y0, w, h], fill=c1)
        rng = random.Random(9)
        for _ in range(140):
            x, y, r = rng.randrange(w), rng.randrange(gy + 40 * SS, h), rng.randrange(4, 14) * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 110, 70))
        # prison on the left
        d.rectangle([w * 0.03, gy - 260 * SS, w * 0.36, gy], fill=(150, 150, 140), outline=INK, width=8 * SS)
        for xx in np.linspace(w * 0.06, w * 0.30, 5):
            d.rectangle([xx, gy - 200 * SS, xx + 40 * SS, gy - 140 * SS], fill=(60, 60, 70), outline=INK, width=4 * SS)
            for bx in range(3):
                d.line([xx + (10 + bx * 10) * SS, gy - 200 * SS, xx + (10 + bx * 10) * SS, gy - 140 * SS], fill=(160, 160, 160), width=3 * SS)
        d.rectangle([w * 0.33, gy - 360 * SS, w * 0.38, gy], fill=(120, 120, 112), outline=INK, width=6 * SS)
        # house on the right
        d.rectangle([w * 0.74, gy - 170 * SS, w * 0.96, gy], fill=(200, 170, 120), outline=INK, width=8 * SS)
        d.polygon([(w * 0.72, gy - 170 * SS), (w * 0.85, gy - 280 * SS), (w * 0.98, gy - 170 * SS)], fill=(150, 60, 50), outline=INK)
        d.rectangle([w * 0.83, gy - 100 * SS, w * 0.87, gy], fill=(90, 60, 40), outline=INK, width=4 * SS)
        return down(im)
    if kind in ("camp_night", "earth_camp"):  # WW2 camp: huts left, wire fence + tower, trees right
        under = kind == "earth_camp"
        im = Image.new("RGB", (w, h), (120, 84, 52))
        d = ImageDraw.Draw(im)
        gy = int(h * (0.30 if under else 0.80))
        sky = vgrad(w, gy, (14, 18, 44), (40, 48, 86))
        im.paste(sky, (0, 0))
        _stars(d, w, gy, 80, seed=12)
        d.rectangle([0, gy, w, h], fill=(214, 186, 112))  # sandy ground
        if under:
            for c1, y0 in (((198, 168, 96), 0.40), ((182, 150, 84), 0.58), ((166, 136, 74), 0.78)):
                d.rectangle([0, h * y0, w, h], fill=c1)
            rng = random.Random(5)
            for _ in range(160):
                x, y, r = rng.randrange(w), rng.randrange(gy + 30 * SS, h), rng.randrange(3, 10) * SS
                d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 205, 140))
        # huts (left)
        for hx in (0.02, 0.22):
            d.rectangle([w * hx, gy - 170 * SS, w * (hx + 0.17), gy], fill=(92, 76, 60), outline=INK, width=6 * SS)
            d.polygon([(w * (hx - 0.01), gy - 170 * SS), (w * (hx + 0.085), gy - 240 * SS), (w * (hx + 0.18), gy - 170 * SS)],
                      fill=(60, 50, 42), outline=INK)
            d.rectangle([w * (hx + 0.05), gy - 120 * SS, w * (hx + 0.11), gy - 80 * SS], fill=(240, 210, 120), outline=INK, width=4 * SS)
        # barbed wire fence
        fx0, fx1 = w * 0.50, w * 0.58
        for fx in (fx0, fx1):
            d.line([fx, gy - 230 * SS, fx, gy], fill=(70, 70, 74), width=7 * SS)
        for k in range(6):
            yy = gy - 30 * SS - k * 38 * SS
            d.line([fx0 - 40 * SS, yy, fx1 + 40 * SS, yy], fill=(150, 150, 156), width=3 * SS)
        for xx in range(int(fx0 - 40 * SS), int(fx1 + 40 * SS), 26 * SS):
            d.line([xx, gy - 230 * SS, xx + 14 * SS, gy - 200 * SS], fill=(150, 150, 156), width=3 * SS)
        # tower just outside the fence
        tx = w * 0.66
        d.rectangle([tx - 30 * SS, gy - 330 * SS, tx + 30 * SS, gy], fill=(110, 80, 55), outline=INK, width=5 * SS)
        d.rectangle([tx - 70 * SS, gy - 420 * SS, tx + 70 * SS, gy - 330 * SS], fill=(130, 96, 66), outline=INK, width=6 * SS)
        d.polygon([(tx - 85 * SS, gy - 420 * SS), (tx, gy - 470 * SS), (tx + 85 * SS, gy - 420 * SS)], fill=(80, 60, 44), outline=INK)
        # tree line (right): safety
        for i, xx in enumerate(np.linspace(w * 0.80, w * 1.02, 4)):
            th = (300 + 40 * (i % 2)) * SS
            d.rectangle([xx - 12 * SS, gy - 90 * SS, xx + 12 * SS, gy], fill=(70, 50, 34))
            d.polygon([(xx - 90 * SS, gy - 70 * SS), (xx, gy - th), (xx + 90 * SS, gy - 70 * SS)], fill=(34, 80, 50), outline=INK)
        return down(im)
    if kind == "security_room":
        im = Image.new("RGB", (w, h), (46, 52, 64))
        d = ImageDraw.Draw(im)
        for r in range(3):
            for cidx in range(3):
                x0, y0 = w * (0.08 + cidx * 0.29), h * (0.08 + r * 0.17)
                d.rectangle([x0, y0, x0 + w * 0.26, y0 + h * 0.15], fill=(30, 34, 40), outline=INK, width=8 * SS)
                d.rectangle([x0 + 14 * SS, y0 + 14 * SS, x0 + w * 0.26 - 14 * SS, y0 + h * 0.15 - 14 * SS], fill=(70, 120, 110))
                for k in range(6):
                    yy = y0 + 30 * SS + k * 40 * SS
                    d.line([x0 + 30 * SS, yy, x0 + w * 0.22, yy], fill=(90, 150, 135), width=6 * SS)
        d.rectangle([0, h * 0.66, w, h * 0.72], fill=(120, 100, 80), outline=INK, width=8 * SS)  # desk
        d.rectangle([0, h * 0.72, w, h], fill=(36, 40, 50))
        return down(im)
    if kind == "shaft":  # lift shaft: dark concrete walls, cables, ladder rungs
        im = vgrad(w, h, (40, 42, 46), (16, 16, 20))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, w * 0.12, h], fill=(70, 72, 76), outline=INK, width=8 * SS)
        d.rectangle([w * 0.88, 0, w, h], fill=(70, 72, 76), outline=INK, width=8 * SS)
        for x in (0.3, 0.36, 0.64, 0.7):
            d.line([w * x, 0, w * x, h], fill=(110, 110, 116), width=10 * SS)
        for y in np.linspace(h * 0.05, h * 0.95, 14):
            d.line([w * 0.12, y, w * 0.2, y], fill=(140, 120, 80), width=10 * SS)
        d.rectangle([0, h * 0.86, w, h], fill=(50, 50, 54))
        return down(im)
    if kind == "concrete":  # thick concrete wall up close, basement floor
        im = vgrad(w, h, (150, 150, 146), (120, 120, 116))
        d = ImageDraw.Draw(im)
        rng = random.Random(8)
        for _ in range(260):
            x, y, r = rng.randrange(w), rng.randrange(int(h * 0.8)), rng.randrange(3, 10) * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=(130, 130, 126))
        for y in (0.25, 0.55):
            d.line([0, h * y, w, h * y], fill=(110, 110, 106), width=6 * SS)
        d.rectangle([0, h * 0.80, w, h], fill=(70, 66, 60))
        return down(im)
    if kind == "shop":  # hardware store, shelves of tools, daytime
        im = vgrad(w, h, (236, 228, 210), (210, 200, 180))
        d = ImageDraw.Draw(im)
        rng = random.Random(4)
        for y in (0.18, 0.36, 0.54):
            d.rectangle([w * 0.04, h * y, w * 0.96, h * y + 20 * SS], fill=(150, 110, 70), outline=INK, width=5 * SS)
            x = w * 0.06
            while x < w * 0.92:
                bw = rng.randrange(60, 140) * SS
                bh = rng.randrange(80, 200) * SS
                col = rng.choice([(210, 60, 50), (230, 180, 50), (70, 110, 170), (110, 130, 110), (200, 205, 215)])
                d.rectangle([x, h * y - bh, x + bw, h * y], fill=col, outline=INK, width=4 * SS)
                x += bw + 20 * SS
        d.rectangle([w * 0.55, h * 0.62, w * 0.98, h * 0.80], fill=(170, 120, 70), outline=INK, width=8 * SS)  # counter
        d.rectangle([w * 0.78, h * 0.55, w * 0.92, h * 0.62], fill=(60, 60, 70), outline=INK, width=6 * SS)  # till
        d.rectangle([0, h * 0.80, w, h], fill=(190, 180, 160))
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
def searchlight_layer(t, origin=(0.80, 0.18), ang_deg=None):
    lw, lh = WORLD[0] // 3, WORLD[1] // 3
    im = Image.new("L", (lw, lh), 0)
    d = ImageDraw.Draw(im)
    ox, oy = lw * origin[0], lh * origin[1]
    ang = math.radians(ang_deg if ang_deg is not None else 180 + 40 * math.sin(t * 0.8) - 25)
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


def make_sfx(duration, screams, path, sr=44100):
    """Horror stingers: low boom + dissonant swell + a distant, muffled scream (implied violence only)."""
    n = int(duration * sr) + sr
    out = np.zeros(n)
    rng = np.random.default_rng(7)
    for s0 in screams:
        i0 = int(s0 * sr)
        # low boom
        L = min(int(1.6 * sr), n - i0)
        x = np.arange(L) / sr
        out[i0:i0 + L] += 0.7 * np.sin(2 * np.pi * (55 - 15 * x) * x) * np.exp(-x * 2.5)
        # dissonant string swell (minor second cluster)
        for f in (311.1, 329.6, 349.2):
            out[i0:i0 + L] += 0.06 * np.sin(2 * np.pi * f * x + rng.uniform(0, 6)) * np.exp(-x * 1.5)
        # distant scream: vowel-like voice with rising then falling pitch, vibrato, formant filtering
        j0 = i0 + int(0.08 * sr)
        Ls = min(int(1.1 * sr), n - j0)
        if Ls <= 0:
            continue
        y = np.arange(Ls) / sr
        f0 = 620 + 380 * np.sin(np.pi * np.clip(y / 1.1, 0, 1)) ** 0.6 + 18 * np.sin(2 * np.pi * 7 * y)
        ph = 2 * np.pi * np.cumsum(f0) / sr
        v = sum((1 / k) * np.sin(k * ph) for k in range(1, 12))
        v += 0.25 * rng.normal(0, 1, Ls)  # breath
        # formants around "ah" (800, 1200, 2500 Hz) via simple resonators
        def reso(sig, fc, bw):
            r = math.exp(-math.pi * bw / sr)
            a1, a2 = -2 * r * math.cos(2 * math.pi * fc / sr), r * r
            o = np.zeros_like(sig)
            for i in range(2, len(sig)):
                o[i] = sig[i] - a1 * o[i - 1] - a2 * o[i - 2]
            return o
        sc_ = reso(v, 850, 160) + 0.6 * reso(v, 1250, 200) + 0.3 * reso(v, 2600, 300)
        sc_ /= (np.max(np.abs(sc_)) + 1e-9)
        env = np.clip(y / 0.06, 0, 1) * np.exp(-np.clip(y - 0.55, 0, None) * 6)
        # "behind the wall": low-pass so it sounds muffled and far away
        sc_ = np.convolve(sc_, np.ones(6) / 6, mode="same")
        out[j0:j0 + Ls] += 0.45 * sc_ * env
    pcm = (np.clip(out[:int(duration * sr)], -1, 1) * 32767).astype(np.int16)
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


def keyval(keys, f, default=None):
    """Interpolate keyframes [[frac, v1, v2, ...], ...] at scene fraction f (numbers lerp, others step)."""
    if not keys:
        return default
    keys = sorted(keys, key=lambda k: k[0])
    if f <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f < b[0]:
            u = ease((f - a[0]) / max(1e-6, b[0] - a[0]))
            return [x + (y - x) * u if isinstance(x, (int, float)) and isinstance(y, (int, float)) else x
                    for x, y in zip(a[1:], b[1:])]
    return keys[-1][1:]


def step(keys, f, default=None):
    """Last keyframe at or before f, no interpolation (for moods, poses)."""
    cur = default
    for k in sorted(keys or [], key=lambda k: k[0]):
        if f >= k[0]:
            cur = k[1:]
    return cur


def draw_bore(frame, sc, lt, dur, ox, oy):
    """Tunnel being dug: a dark tube that grows across the screen, optional daylight at the end."""
    b = sc["bore"]
    f = min(1, lt / dur)
    x0, y, x1 = b["x0"], b["y"], b["x1"]
    k = ease(min(1, f / max(0.001, b.get("until", 0.85))))
    xe = x0 + (x1 - x0) * k
    d = ImageDraw.Draw(frame)
    hh = b.get("h", 0.09) * H
    X0, X1, Y = ox + min(x0, xe) * W, ox + max(x0, xe) * W, oy + y * H
    d.rounded_rectangle([X0, Y - hh, X1, Y + hh], int(hh), fill=(40, 28, 20), outline=INK, width=8)
    for i in range(int((X1 - X0) / 90)):
        bx = X0 + 45 + i * 90
        d.line([bx, Y - hh + 6, bx, Y + hh - 6], fill=(110, 80, 45), width=6)
    if b.get("daylight") and f > b.get("until", 0.85):
        g = min(1, (f - b.get("until", 0.85)) / 0.1)
        r = hh * (1.2 + 0.4 * g)
        glow = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([ox + xe * W - r, Y - r, ox + xe * W + r, Y + r], fill=(255, 245, 190, int(230 * g)))
        frame.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    return ox + xe * W, Y


def draw_dirt(frame, x, y, t, rate=1.0):
    """Clods of dirt flying up and back from a digging point."""
    d = ImageDraw.Draw(frame)
    for i in range(int(10 * rate)):
        ph = (t * 1.8 + i * 0.137) % 1.0
        ang = math.radians(200 + (i * 47) % 70)
        sp_ = 420 + (i * 83) % 260
        px = x + math.cos(ang) * sp_ * ph
        py = y - 480 * ph + 900 * ph * ph
        r = 10 + (i * 7) % 14
        d.ellipse([px - r, py - r, px + r, py + r], fill=(120, 85, 50), outline=INK, width=3)


def _draw_props(frame, props, lt, dur, fdur, t, ox, oy):
    for p in props:
        if lt < p.get("at", 0):
            continue
        if p.get("path") or p.get("rot_keys"):
            sp = prop_sprite(p["kind"], p.get("scale", 1.0))
            if p.get("text_keys"):
                sp = sp.copy()
                ImageDraw.Draw(sp).text((sp.width / 2, sp.height * 0.6), str(step(p["text_keys"], fdur)[0]),
                                        font=font(F_HEAVY, int(sp.width * 0.12)), fill=INK, anchor="mm")
            if p.get("flip"):
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            px, py = keyval(p.get("path"), fdur, [p["x"], p["y"]])[:2]
            rot = keyval(p.get("rot_keys"), fdur, [0])[0]
            if p.get("rattle"):
                px += math.sin(t * 60) * 0.004
            if rot:
                sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
            frame.alpha_composite(sp, (int(ox + px * W - sp.width / 2), int(oy + py * H - sp.height / 2)))
            if p.get("beam"):  # camera view cone
                cone = Image.new("RGBA", frame.size, (0, 0, 0, 0))
                a = math.radians(-rot) + (math.pi if p.get("flip") else 0)
                cx_, cy_ = ox + px * W, oy + py * H
                L = p["beam"] * W
                pts = [(cx_, cy_)] + [(cx_ + L * math.cos(a + da), cy_ + L * math.sin(a + da)) for da in (-0.28, 0.28)]
                ImageDraw.Draw(cone).polygon(pts, fill=(255, 250, 170, 70))
                frame.alpha_composite(cone)
            continue
        k = back_out((lt - p.get("at", 0)) / 0.35)
        sp = prop_sprite(p["kind"], p.get("scale", 1.0))
        if p.get("text_keys"):  # e.g. calendar pages [[frac, "APR 1943"], ...]
            txt = step(p["text_keys"], fdur)[0]
            sp = sp.copy()
            dd = ImageDraw.Draw(sp)
            fs = int(sp.width * 0.16)
            while fs > 8 and dd.textlength(str(txt), font=font(F_HEAVY, fs)) > sp.width * 0.62:
                fs -= 2
            dd.text((sp.width / 2, sp.height * 0.6), str(txt), font=font(F_HEAVY, fs), fill=INK, anchor="mm")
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


def draw_scene(sc, t, fi):
    """Return world-size RGBA frame for scene `sc` at absolute time t."""
    lt = t - sc["start"]
    dur = sc["end"] - sc["start"]
    if sc.get("diagram"):
        import machines
        frame = machines.draw(sc, lt, dur)
    else:
        frame = background(sc.get("bg", "black")).convert("RGBA")
    if sc.get("searchlight"):
        slo = sc["searchlight"]
        if isinstance(slo, dict):
            fd_ = (t - sc["start"]) / max(0.01, sc["end"] - sc["start"])
            ang_ = keyval(slo["ang"], fd_)[0] if slo.get("ang") else None
            sl = searchlight_layer(t, tuple(slo["origin"]), ang_)
        else:
            sl = searchlight_layer(t)
        frame.alpha_composite(Image.new("RGBA", WORLD, (255, 250, 210, 0)) if False else Image.merge("RGBA", (
            Image.new("L", WORLD, 255), Image.new("L", WORLD, 250), Image.new("L", WORLD, 210), sl)))
    ox = (WORLD[0] - W) // 2
    oy = (WORLD[1] - H) // 2
    fdur = lt / max(0.01, dur)
    dig_pt = None
    if sc.get("bore"):
        dig_pt = draw_bore(frame, sc, lt, dur, ox, oy)
    props_all = sc.get("props", [])
    _draw_props(frame, [q for q in props_all if q.get("layer") != "front"], lt, dur, fdur, t, ox, oy)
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
        if fdur < c.get("show_at", 0):
            continue
        mood, eyes, pose, facing = c.get("mood", "neutral"), c.get("eyes", "open"), c.get("pose", "down"), c.get("facing", "right")
        r_ = step(c.get("react"), fdur)  # [[frac, mood, eyes, pose], ...]
        if r_:
            mood, eyes, pose = (list(r_) + [mood, eyes, pose][len(r_):])[:3]
        fc = step(c.get("face_keys"), fdur)
        if fc:
            facing = fc[0]
        frozen = any(a <= fdur < b for a, b in c.get("freeze", []))
        if c.get("dig") and not frozen:
            pose = "dig" if (fi // 6) % 2 == 0 else "hold"
        blink = "closed" if (not frozen and ((fi + ci * 37) % 110) < 4) else eyes
        is_talker = talking and bub.get("who") == ci
        mouth = "open" if (is_talker and (fi // 4) % 2 == 0) else c.get("mouth", "closed")
        sp = character_sprite(c.get("outfit", "prisoner"), c.get("skin", 0), c.get("hair", "short"),
                              tuple(c.get("hair_color", (60, 40, 30))), mood,
                              mouth, blink, pose, c.get("tag", ""), c.get("scale", 1.25), facing)
        x = c["x"] * W
        moving = False
        if c.get("path"):  # [[frac, x], ...] or [[frac, x, y]]
            kv = keyval(c["path"], fdur)
            prev = keyval(c["path"], max(0, fdur - 0.02))
            moving = abs(kv[0] - prev[0]) > 1e-4
            x = kv[0] * W
            if len(kv) > 1:
                c = dict(c, y=kv[1])
        if c.get("follow_bore") and dig_pt is not None:
            x = dig_pt[0] - ox + (-70 if facing == "right" else 70)
        if c.get("walk"):
            x += c["walk"] * W * ease(lt / dur)
        if c.get("silhouette"):
            a_ = sp.split()[-1]
            sp = Image.new("RGBA", sp.size, (14, 12, 20, 255))
            sp.putalpha(a_)
        if "show_at" in c:
            ein_s = (fdur - c["show_at"]) * dur
            if ein_s < 0.35:
                k = back_out(ein_s / 0.35)
                sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BICUBIC)
        ein = lt - c.get("enter_at", 0)
        if c.get("enter") == "pop" and ein < 0.4:
            k = back_out(ein / 0.4)
            sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BICUBIC)
        if c.get("enter") == "slide" and ein < 0.5:
            x += (1 - ease(ein / 0.5)) * (-0.6 if c["x"] < 0.5 else 0.6) * W
        # breathing squash + bob (hop when walking)
        breath = 1 if frozen else 1 + 0.012 * math.sin(t * 3 + ci)
        hop = abs(math.sin(t * 9 + ci)) * 18 if (c.get("walk") or moving) else 0
        if frozen:
            x += math.sin(t * 70) * 4  # trembling
        if breath != 1:
            sp = sp.resize((sp.width, max(1, int(sp.height * breath))), Image.BILINEAR)
        fx = ox + x - sp.width / 2
        fy = oy + c.get("y", 0.82) * H - sp.height + 40 - hop
        # ground shadow
        sh = Image.new("RGBA", (int(sp.width * 0.6), 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width, 40], fill=(0, 0, 0, 70))
        frame.alpha_composite(sh, (int(ox + x - sh.width / 2), int(oy + c.get("y", 0.82) * H + 10)))
        frame.alpha_composite(sp, (int(fx), int(fy)))
        if any(a <= fdur < b for a, b in c.get("alert", [])):
            ex = prop_sprite("exclaim", 0.5)
            frame.alpha_composite(ex, (int(ox + x - ex.width / 2 + 60), int(fy - ex.height + 40)))
        if c.get("sand"):  # sand trickling out of trouser bags
            sd = ImageDraw.Draw(frame)
            rng_ = random.Random(fi * 7 + ci)
            for _ in range(26):
                gx = ox + x + rng_.uniform(-50, 50)
                gy_ = fy + sp.height * rng_.uniform(0.72, 0.98)
                r = rng_.uniform(3, 6)
                sd.ellipse([gx - r, gy_ - r, gx + r, gy_ + r], fill=(236, 200, 110))
        if c.get("dig") and not frozen and dig_pt is None:
            draw_dirt(frame, ox + x + (90 if facing == "right" else -90), fy + sp.height * 0.7, t)
        if c.get("name"):
            nt = nametag_sprite(c["name"])
            frame.alpha_composite(nt, (int(ox + x - nt.width / 2), int(fy - 40)))
    for fr in sc.get("front", []):  # foreground rectangles drawn over characters: [x0, y0, x1, y1, [r,g,b]]
        ImageDraw.Draw(frame).rectangle([ox + fr[0] * W, oy + fr[1] * H, ox + fr[2] * W, oy + fr[3] * H],
                                        fill=tuple(fr[4]) if len(fr) > 4 else (170, 186, 188),
                                        outline=None if len(fr) > 5 else INK, width=8)
    _draw_props(frame, [q for q in props_all if q.get("layer") == "front"], lt, dur, fdur, t, ox, oy)
    if sc.get("diagram"):
        import machines
        ov = machines.overlay(sc, lt, dur)
        if ov is not None:
            frame.alpha_composite(ov)
    if dig_pt is not None and sc.get("dirt", True):
        draw_dirt(frame, dig_pt[0], dig_pt[1], t, 1.2)
    dm = sc.get("dim")  # fraction after which the scene goes dark (power cut)
    if dm is not None and fdur >= dm:
        k_ = min(1.0, (fdur - dm) / 0.05)
        frame.alpha_composite(Image.new("RGBA", WORLD, (6, 6, 12, int(150 * k_))))
    al = sc.get("alarm")
    if al and al[0] <= fdur <= al[1]:
        a_ = int(70 + 60 * math.sin(t * 14))
        frame.alpha_composite(Image.new("RGBA", WORLD, (220, 20, 20, max(0, a_))))
    # lights out: the room goes dark, a lit doorway shows a shadow (implied, never shown)
    lo = sc.get("lights_out")
    if lo and fdur >= lo.get("at", 0.3):
        k = min(1.0, (fdur - lo.get("at", 0.3)) / 0.06)
        if fdur > lo.get("until", 1.0):
            k = max(0.0, 1 - (fdur - lo.get("until", 1.0)) / 0.06)
        flick = 1.0 if (fdur - lo.get("at", 0.3)) > 0.08 else (0.4 if int(t * 30) % 2 else 1.0)
        ov = Image.new("RGBA", WORLD, (8, 6, 14, int(225 * k * flick)))
        frame.alpha_composite(ov)
        dx, dy = lo.get("door", [0.5, 0.86])
        cxw, fy = ox + dx * W, oy + dy * H
        dw, dh = 0.36 * W, 0.60 * H
        door = Image.new("RGBA", WORLD, (0, 0, 0, 0))
        dd = ImageDraw.Draw(door)
        dd.rectangle([cxw - dw / 2, fy - dh, cxw + dw / 2, fy], fill=(255, 214, 140, int(255 * k)))
        frame.alpha_composite(door)
        for (oxs, pose, scl, ph) in ((-0.085, lo.get("pose", "up"), 0.85, 0.0), (0.095, "cover", 0.7, 1.7)):
            sh = character_sprite("suit", 0, "short", (0, 0, 0), "neutral", "closed", "open", pose, "", scl)
            a = sh.split()[-1]
            blk = Image.new("RGBA", sh.size, (12, 10, 16, 255))
            blk.putalpha(a.point(lambda v: int(v * k)))
            sway = math.sin(t * 9 + ph) * 8
            frame.alpha_composite(blk, (int(cxw + oxs * W - sh.width / 2 + sway), int(fy - sh.height)))
    # bubble
    if talking:
        who = sc["chars"][bub.get("who", 0)]
        k = back_out((lt - bub.get("at", 0.3)) / 0.25)
        bs = bubble_sprite(bub["text"], 0.3 if who["x"] < 0.5 else 0.7)
        if k < 1:
            bs = bs.resize((max(1, int(bs.width * k)), max(1, int(bs.height * k))), Image.BICUBIC)
        sc_ = who.get("scale", 1.25)
        head_top = oy + who.get("y", 0.82) * H - 900 * sc_ + 40
        wx = keyval(who["path"], fdur)[0] if who.get("path") else who["x"]
        bx = ox + min(max(wx * W + (who.get("walk", 0) * W * ease(lt / dur)), bs.width / 2 + 30), W - bs.width / 2 - 30)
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
    for fa in sc.get("flash", []):  # white flash at a fraction
        if fa <= fdur < fa + 0.12 * (1 / max(0.1, dur)) * 3:
            a = 1 - (fdur - fa) / (0.36 / max(0.1, dur))
            frame.alpha_composite(Image.new("RGBA", frame.size, (255, 255, 255, int(200 * max(0, a)))))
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


@lru_cache(maxsize=8)
def hook_sprite(text):
    """Big yellow two-line question at the top for the first seconds (2026-12-02 formula)."""
    f = font(F_XB, 92 * SS)
    dd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    words, lines, cur = text.upper().split(), [], ""
    for w_ in words:
        t_ = (cur + " " + w_).strip()
        if text_size(dd, t_, f)[0] > (W - 120) * SS and cur:
            lines.append(cur); cur = w_
        else:
            cur = t_
    lines.append(cur)
    lh = int(110 * SS)
    im = Image.new("RGBA", ((W - 40) * SS, lh * len(lines) + 60 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((im.width / 2, 30 * SS + lh * i + lh / 2), ln, font=f, fill=(255, 222, 40), anchor="mm",
               stroke_width=14 * SS, stroke_fill=(20, 20, 28))
    return down(im)


def draw_hook(img, st, t):
    txt, until = st.get("hook_text"), st.get("hook_until", 3.0)
    if not txt or t >= until:
        return
    sp = hook_sprite(txt)
    k = min(1.0, 0.8 + t / 0.12 * 0.2)
    a = 1.0 if t < until - 0.25 else max(0.0, (until - t) / 0.25)
    if k < 1:
        sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BILINEAR)
    if a < 1:
        sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
    img.paste(sp, (int(W / 2 - sp.width / 2), int(H * 0.16 - sp.height / 2)), sp)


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
        d_ = sc["end"] - sc["start"]
        for c in sc.get("chars", []):
            for a in c.get("alert", []):
                pops.append(sc["start"] + a[0] * d_)
    # Jonas (2026-11-30): keep pops and ticks, but no whoosh on scene changes
    make_bed(duration, [], pops, work / "bed.wav")
    screams = [sc["start"] + f * (sc["end"] - sc["start"]) for sc in scenes for f in sc.get("scream", [])]
    make_sfx(duration, screams, work / "sfx.wav")
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(base / st["voice"]), "-i", str(work / "bed.wav"), "-i", str(work / "sfx.wav"),
           "-filter_complex",
           "[1:a]aresample=44100,apad[a1];[2:a]volume=0.2[a2];[3:a]volume=0.55[a3];"
           "[a1][a2][a3]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]",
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
        cx = WORLD[0] / 2 + sc.get("pan", 0) * W * (ease(p) - 0.5)
        cy = WORLD[1] / 2 + sc.get("tilt", 0) * H * (ease(p) - 0.5)
        if sc.get("cam"):  # [[frac, zoom, fx, fy], ...] punch-ins on a screen point
            kz, kx, ky = keyval(sc["cam"], p)
            z *= kz
            cx += (kx - 0.5) * W * (1 - 1 / kz)
            cy += (ky - 0.5) * H * (1 - 1 / kz)
        cw, ch = W / z, H / z
        if sc.get("shake") and lt < sc.get("shake_len", 0.4):
            cx += random.uniform(-14, 14)
            cy += random.uniform(-14, 14)
        img = world.transform((W, H), Image.AFFINE, (cw / W, 0, cx - cw / 2, 0, ch / H, cy - ch / 2), resample=Image.BILINEAR)
        draw_hook(img, st, t)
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
