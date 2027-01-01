#!/usr/bin/env python3
"""Bee Swarm Simulator-style Shorts ("v7-bss"), code-drawn cartoon look, reusing noir's camera,
karaoke captions, hook, stamps, progress bar and audio. Original drawings only (no game assets).

Scene keys (times are fractions of the scene, 0-1). Plus every noir key (stamp, hit, big shot...).
  shot   field | hive | bear | boss | shop | egg | big
  field shot:
    field   sunflower | dandelion | clover | blue | mushroom | strawberry | spider | bamboo |
            pineapple | stump | cactus | pumpkin | pine | rose | mountain | coconut | pepper
    label   field name sign (default from field)
    bees    number of bees around the player (default 6)
    player  {"path": [[f, x], ...]} walk across the field (x 0-1)
    pollen  [from, to] backpack fill, cap: number (shows bar "POLLEN a/b")
    honey   [from, to] honey counter (top-left)
    mobs    [{"kind": ladybug|rhino|spider|mantis|werewolf|scorpion, "x", "y", "die": f}]
    pops    true -> "+10" pollen numbers pop off the flowers
  hive shot:   slots (n hive slots), bees (filled), pollen [a,b] (drains), honey [a,b], hatch: slot idx
  bear shot:   bear black|brown|mother|panda|science|polar, quest "Title", task "text",
               reward "text", done f (green tick at f)
  boss shot:   boss king_beetle|stump_snail|tunnel_bear|mondo_chick|coconut_crab, hp [1, 0], bees n
  shop shot:   item "Jar", line1 "750 POLLEN", price "650 HONEY", icon jar|backpack|canister|scooper|rake|egg
  egg shot:    egg basic|silver|gold|diamond|star|mythic, bee "Gummy Bee", rarity "LEGENDARY", color [r,g,b]
"""
import math, random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

import noir
from noir import W, H, WW, WH, INK, WHITE, paste_c, text_sprite, fit, keyed, back_out, ease, shade

YEL = (255, 200, 30)
GRASS = (98, 186, 70)
SKY_T, SKY_B = (96, 170, 245), (190, 228, 255)

FIELDS = {  # name: (label, flower mix white/red/blue, ground tint)
    "sunflower": ("SUNFLOWER FIELD", (0.68, 0.17, 0.15), GRASS),
    "dandelion": ("DANDELION FIELD", (0.85, 0.05, 0.10), GRASS),
    "clover": ("CLOVER FIELD", (0.4, 0.3, 0.3), (88, 176, 72)),
    "blue": ("BLUE FLOWER FIELD", (0.1, 0.0, 0.9), (80, 170, 90)),
    "mushroom": ("MUSHROOM FIELD", (0.1, 0.9, 0.0), (110, 160, 70)),
    "strawberry": ("STRAWBERRY FIELD", (0.05, 0.95, 0.0), (96, 172, 70)),
    "spider": ("SPIDER FIELD", (1.0, 0.0, 0.0), (90, 130, 80)),
    "bamboo": ("BAMBOO FIELD", (0.1, 0.0, 0.9), (90, 175, 80)),
    "pineapple": ("PINEAPPLE PATCH", (0.8, 0.1, 0.1), (140, 170, 70)),
    "stump": ("STUMP FIELD", (0.2, 0.0, 0.8), (100, 140, 80)),
    "cactus": ("CACTUS FIELD", (0.2, 0.4, 0.4), (200, 180, 110)),
    "pumpkin": ("PUMPKIN PATCH", (0.9, 0.1, 0.0), (150, 150, 70)),
    "pine": ("PINE TREE FOREST", (0.1, 0.0, 0.9), (60, 130, 70)),
    "rose": ("ROSE FIELD", (0.05, 0.95, 0.0), (90, 150, 70)),
    "mountain": ("MOUNTAIN TOP FIELD", (0.5, 0.25, 0.25), (150, 190, 160)),
    "coconut": ("COCONUT FIELD", (0.7, 0.15, 0.15), (220, 200, 140)),
    "pepper": ("PEPPER PATCH", (0.1, 0.9, 0.0), (150, 120, 80)),
}
FLOWER_COL = {"w": (252, 250, 240), "r": (235, 60, 70), "b": (70, 120, 240)}


def P(d):
    return d


# ---------------------------------------------------------------- sprites

@lru_cache(maxsize=64)
def bee_sprite(wing, color=None, size=90):
    s = size
    im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s
    wy = -0.55 if wing else -0.35
    for dx in (-0.35, 0.1):  # wings
        d.ellipse([c + dx * s - s * 0.3, c + wy * s - s * 0.35, c + dx * s + s * 0.3, c + wy * s + s * 0.2],
                  fill=(235, 248, 255, 220), outline=INK + (255,), width=4)
    body = tuple(color) if color else YEL
    d.ellipse([c - s * 0.7, c - s * 0.42, c + s * 0.7, c + s * 0.48], fill=body + (255,), outline=INK + (255,), width=5)
    for k in (-0.2, 0.15):
        d.rectangle([c + k * s, c - s * 0.36, c + k * s + s * 0.16, c + s * 0.42], fill=INK + (255,))
    d.ellipse([c + s * 0.38, c - s * 0.16, c + s * 0.56, c + s * 0.02], fill=WHITE + (255,))
    d.ellipse([c + s * 0.45, c - s * 0.1, c + s * 0.54, c - s * 0.01], fill=INK + (255,))
    d.polygon([(c - s * 0.7, c), (c - s * 0.95, c + s * 0.06), (c - s * 0.7, c + s * 0.12)], fill=INK + (255,))
    return im


@lru_cache(maxsize=32)
def player_sprite(phase_i, color=(60, 130, 230)):
    """Blocky avatar, front-ish view, with backpack. phase_i 0-7 walk cycle (or -1 = stand, -2 = cheer)."""
    im = Image.new("RGBA", (320, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = 0 if phase_i < 0 else math.sin(phase_i / 8 * 2 * math.pi)
    cx = 160
    # legs
    for side, k in ((-1, sw), (1, -sw)):
        x = cx + side * 34
        d.rounded_rectangle([x - 28, 330 + k * 10, x + 28, 470 + k * 14], 8, fill=(40, 60, 120), outline=INK, width=5)
    # backpack peeking
    d.rounded_rectangle([cx - 100, 190, cx - 60, 330], 10, fill=(200, 140, 60), outline=INK, width=5)
    # torso
    d.rounded_rectangle([cx - 70, 180, cx + 70, 340], 14, fill=color, outline=INK, width=6)
    d.line([cx - 50, 185, cx - 30, 335], fill=(120, 80, 40), width=12)  # strap
    # arms
    if phase_i == -2:
        for side in (-1, 1):
            d.rounded_rectangle([cx + side * 72 - 22, 60, cx + side * 72 + 22, 200], 10, fill=(250, 210, 160), outline=INK, width=5)
    else:
        for side, k in ((-1, -sw), (1, sw)):
            x = cx + side * 92
            d.rounded_rectangle([x - 22, 190 + k * 8, x + 22, 320 + k * 8], 10, fill=(250, 210, 160), outline=INK, width=5)
    # head (square, rounded)
    d.rounded_rectangle([cx - 66, 50, cx + 66, 180], 22, fill=(255, 214, 90), outline=INK, width=6)
    d.ellipse([cx - 34, 95, cx - 14, 120], fill=INK)
    d.ellipse([cx + 14, 95, cx + 34, 120], fill=INK)
    d.arc([cx - 30, 110, cx + 30, 160], 20, 160, fill=INK, width=6)
    # cap
    d.pieslice([cx - 70, 20, cx + 70, 120], 180, 360, fill=(230, 70, 60), outline=INK, width=5)
    d.rectangle([cx - 10, 62, cx + 95, 74], fill=(230, 70, 60), outline=INK, width=4)
    return im


@lru_cache(maxsize=8)
def flower_sprite(col, size):
    s = size
    im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = FLOWER_COL[col]
    for i in range(6):
        a = i * math.pi / 3
        x, y = s + math.cos(a) * s * 0.5, s + math.sin(a) * s * 0.32
        d.ellipse([x - s * 0.36, y - s * 0.24, x + s * 0.36, y + s * 0.24], fill=c + (255,), outline=shade(c, 0.7) + (255,), width=2)
    d.ellipse([s - s * 0.26, s - s * 0.18, s + s * 0.26, s + s * 0.18], fill=(250, 200, 40, 255))
    return im


def _grad(w, h, top, bot):
    return noir._grad(w, h, top, bot)


@lru_cache(maxsize=24)
def field_bg(field):
    label, mix, ground = FIELDS.get(field, FIELDS["sunflower"])
    img = _grad(WW, WH, SKY_T, SKY_B).convert("RGBA")
    d = ImageDraw.Draw(img)
    rnd = random.Random(field)
    # clouds
    for _ in range(5):
        x, y, r = rnd.uniform(0, WW), rnd.uniform(WH * 0.04, WH * 0.22), rnd.uniform(60, 120)
        for k in (-1, 0, 1):
            d.ellipse([x + k * r * 0.9 - r, y - r * 0.6 + abs(k) * 15, x + k * r * 0.9 + r, y + r * 0.6], fill=(255, 255, 255, 235))
    horizon = int(WH * 0.33)
    # hills and trees
    d.ellipse([-WW * 0.3, horizon - 160, WW * 0.6, horizon + 200], fill=shade(ground, 0.8) + (255,))
    d.ellipse([WW * 0.4, horizon - 120, WW * 1.3, horizon + 220], fill=shade(ground, 0.75) + (255,))
    for _ in range(9):
        x = rnd.uniform(0, WW)
        y = horizon + rnd.uniform(-30, 20)
        d.rectangle([x - 10, y - 40, x + 10, y + 30], fill=(120, 80, 50, 255))
        d.ellipse([x - 55, y - 140, x + 55, y - 20], fill=(50, 140, 60, 255), outline=INK + (255,), width=4)
    # field floor
    d.rectangle([0, horizon, WW, WH], fill=ground + (255,))
    # flower rows in perspective
    cols = "wrb"
    for row in range(26):
        v = row / 25.0
        y = horizon + 40 + (WH - horizon) * (v ** 1.6) * 0.98
        sz = int(10 + 46 * v)
        n = int(14 - 6 * v)
        for i in range(n + 1):
            x = (i + (0.5 if row % 2 else 0)) / n * WW + rnd.uniform(-10, 10)
            c = rnd.choices(cols, weights=mix)[0]
            fl = flower_sprite(c, max(6, sz))
            img.alpha_composite(fl, (int(x - fl.width / 2), int(y - fl.height / 2)))
    # fence posts along the back
    for x in range(0, WW, 90):
        d.rectangle([x, horizon - 30, x + 16, horizon + 20], fill=(150, 110, 70, 255), outline=INK + (255,), width=3)
    d.rectangle([0, horizon - 20, WW, horizon - 8], fill=(150, 110, 70, 255))
    # sign
    sp = text_sprite(label, 46, WHITE, 4)
    bw = sp.width + 60
    d.rounded_rectangle([WW / 2 - bw / 2, horizon - 150, WW / 2 + bw / 2, horizon - 60], 16, fill=(130, 90, 55, 255), outline=INK + (255,), width=6)
    d.rectangle([WW / 2 - 10, horizon - 60, WW / 2 + 10, horizon - 10], fill=(110, 75, 45, 255))
    img.alpha_composite(sp, (int(WW / 2 - sp.width / 2), int(horizon - 105 - sp.height / 2)))
    return img


# ---------------------------------------------------------------- HUD

def draw_bar(img, x, y, w, h, frac, col, label):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=(30, 30, 40, 220), outline=INK + (255,), width=6)
    fw = max(0, min(1, frac)) * (w - 16)
    if fw > 4:
        d.rounded_rectangle([x + 8, y + 8, x + 8 + fw, y + h - 8], (h - 16) // 2, fill=col + (255,))
    sp = text_sprite(label, 40, WHITE, 4)
    img.alpha_composite(sp, (int(x + w / 2 - sp.width / 2), int(y + h / 2 - sp.height / 2)))


def fmt(n):
    n = int(round(n))
    if n >= 1_000_000_000:
        return f"{n / 1e9:.1f}B".replace(".0B", "B")
    if n >= 1_000_000:
        return f"{n / 1e6:.1f}M".replace(".0M", "M")
    return f"{n:,}"


def hud(img, sc, f):
    if sc.get("pollen") is not None:
        a, b = sc["pollen"]
        v = a + (b - a) * ease(min(1, f / 0.9))
        cap = sc.get("cap", 200)
        full = v >= cap * 0.999
        col = (230, 70, 60) if full else (250, 210, 60)
        draw_bar(img, WW * 0.16, WH * 0.855, WW * 0.68, 86, v / cap, col,
                 ("BAG FULL! " if full else "POLLEN ") + f"{fmt(v)}/{fmt(cap)}")
    if sc.get("honey") is not None:
        a, b = sc["honey"]
        v = a + (b - a) * ease(min(1, f / 0.9))
        d = ImageDraw.Draw(img)
        sp = text_sprite(f"{fmt(v)}", 54, (255, 214, 60), 5)
        x0, y0 = WW * 0.08, WH * 0.10
        d.rounded_rectangle([x0, y0, x0 + sp.width + 110, y0 + 90], 20, fill=(30, 30, 40, 200), outline=INK + (255,), width=5)
        hx, hy = x0 + 48, y0 + 45  # honey drop icon
        d.polygon([(hx, hy - 30), (hx - 22, hy + 6), (hx + 22, hy + 6)], fill=(255, 190, 30, 255))
        d.ellipse([hx - 23, hy - 12, hx + 23, hy + 30], fill=(255, 190, 30, 255), outline=INK + (255,), width=4)
        img.alpha_composite(sp, (int(x0 + 90), int(y0 + 45 - sp.height / 2)))


def swarm(img, cx, cy, n, t, radius=170, target=None, color_list=None):
    for i in range(n):
        a = t * (1.6 + 0.13 * (i % 5)) + i * 2 * math.pi / max(1, n)
        r = radius * (0.7 + 0.3 * math.sin(t * 1.3 + i))
        x = cx + math.cos(a) * r
        y = cy - 120 + math.sin(a) * r * 0.45 + 18 * math.sin(t * 6 + i)
        if target is not None:  # dive at a target
            k = 0.5 + 0.5 * math.sin(t * 3 + i)
            x, y = x + (target[0] - x) * k * 0.7, y + (target[1] - y) * k * 0.7
        col = color_list[i % len(color_list)] if color_list else None
        sp = bee_sprite(int(t * 20 + i) % 2, tuple(col) if col else None)
        if math.cos(a) < 0:
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        img.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))


def place_player(img, x, y, t, moving, scale=1.0, pose=None):
    if pose == "cheer":
        sp = player_sprite(-2)
    else:
        sp = player_sprite(int(t * 14) % 8 if moving else -1)
    if scale != 1.0:
        sp = sp.resize((int(sp.width * scale), int(sp.height * scale)), Image.BILINEAR)
    bob = abs(math.sin(t * 7)) * 10 if moving else 3 * math.sin(t * 2)
    img.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height - bob)))


# ---------------------------------------------------------------- mobs and bears

@lru_cache(maxsize=32)
def mob_sprite(kind, size=260):
    s = size
    im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s
    if kind == "ladybug":
        d.pieslice([c - s * 0.6, c - s * 0.5, c + s * 0.6, c + s * 0.7], 180, 360, fill=(220, 40, 40), outline=INK, width=6)
        d.rectangle([c - s * 0.6, c + s * 0.1, c + s * 0.6, c + s * 0.16], fill=INK)
        d.line([c, c - s * 0.5, c, c + s * 0.1], fill=INK, width=6)
        for dx, dy in ((-0.3, -0.25), (0.3, -0.25), (-0.15, -0.05), (0.18, -0.05)):
            d.ellipse([c + dx * s - 22, c + dy * s - 22, c + dx * s + 22, c + dy * s + 22], fill=INK)
        d.ellipse([c + s * 0.45, c - s * 0.2, c + s * 0.8, c + s * 0.14], fill=INK)
        d.ellipse([c + s * 0.6, c - s * 0.12, c + s * 0.7, c - s * 0.02], fill=WHITE)
    elif kind in ("rhino", "king_beetle"):
        body = (60, 90, 200) if kind == "rhino" else (150, 60, 170)
        d.ellipse([c - s * 0.7, c - s * 0.45, c + s * 0.6, c + s * 0.45], fill=body, outline=INK, width=6)
        d.line([c - s * 0.05, c - s * 0.45, c - s * 0.05, c + s * 0.45], fill=INK, width=5)
        d.ellipse([c + s * 0.4, c - s * 0.25, c + s * 0.85, c + s * 0.2], fill=shade(body, 0.7), outline=INK, width=5)
        d.polygon([(c + s * 0.75, c - s * 0.1), (c + s * 1.0, c - s * 0.55), (c + s * 0.85, c + s * 0.0)], fill=(230, 230, 230), outline=INK)
        d.ellipse([c + s * 0.55, c - s * 0.12, c + s * 0.67, c], fill=(255, 230, 60))
        if kind == "king_beetle":
            d.polygon([(c - s * 0.3, c - s * 0.45), (c - s * 0.25, c - s * 0.75), (c - s * 0.1, c - s * 0.55),
                       (c, c - s * 0.8), (c + s * 0.1, c - s * 0.55), (c + s * 0.25, c - s * 0.75), (c + s * 0.3, c - s * 0.45)],
                      fill=(255, 210, 40), outline=INK)
    elif kind == "spider":
        for i in range(4):
            for side in (-1, 1):
                y = c - s * 0.1 + i * s * 0.12
                d.line([c, y, c + side * s * 0.8, y - s * 0.3 + i * s * 0.25], fill=INK, width=10)
        d.ellipse([c - s * 0.4, c - s * 0.35, c + s * 0.4, c + s * 0.35], fill=(60, 50, 60), outline=INK, width=6)
        for dx in (-0.12, 0.12):
            d.ellipse([c + dx * s - 14, c - s * 0.12 - 14, c + dx * s + 14, c - s * 0.12 + 14], fill=(230, 40, 40))
    elif kind == "mantis":
        g = (100, 200, 80)
        d.ellipse([c - s * 0.6, c - s * 0.1, c + s * 0.3, c + s * 0.25], fill=g, outline=INK, width=6)
        d.line([c + s * 0.2, c, c + s * 0.45, c - s * 0.5], fill=g, width=36)
        d.ellipse([c + s * 0.3, c - s * 0.75, c + s * 0.65, c - s * 0.45], fill=g, outline=INK, width=6)
        d.line([c + s * 0.4, c - s * 0.35, c + s * 0.8, c - s * 0.2, c + s * 0.7, c + s * 0.05], fill=g, width=22)
    elif kind == "stump_snail":
        d.ellipse([c - s * 0.9, c + s * 0.1, c + s * 0.9, c + s * 0.5], fill=(160, 200, 120), outline=INK, width=6)
        d.rectangle([c - s * 0.55, c - s * 0.6, c + s * 0.35, c + s * 0.25], fill=(140, 95, 55), outline=INK, width=6)
        d.ellipse([c - s * 0.55, c - s * 0.75, c + s * 0.35, c - s * 0.45], fill=(210, 170, 110), outline=INK, width=6)
        d.ellipse([c - s * 0.35, c - s * 0.68, c + s * 0.15, c - s * 0.52], outline=(150, 110, 60), width=5)
        for dx in (0.6, 0.78):
            d.line([c + dx * s, c + s * 0.15, c + dx * s + 20, c - s * 0.2], fill=INK, width=8)
            d.ellipse([c + dx * s + 5, c - s * 0.3, c + dx * s + 40, c - s * 0.15], fill=WHITE, outline=INK, width=4)
    elif kind == "mondo_chick":
        y = (255, 225, 70)
        d.ellipse([c - s * 0.75, c - s * 0.6, c + s * 0.75, c + s * 0.75], fill=y, outline=INK, width=7)
        d.polygon([(c - s * 0.1, c - s * 0.05), (c + s * 0.1, c - s * 0.05), (c, c + s * 0.15)], fill=(245, 140, 40), outline=INK)
        for dx in (-0.3, 0.3):
            d.ellipse([c + dx * s - 30, c - s * 0.3 - 30, c + dx * s + 30, c - s * 0.3 + 30], fill=INK)
        d.polygon([(c - 20, c - s * 0.6), (c, c - s * 0.85), (c + 20, c - s * 0.6)], fill=y, outline=INK)
    elif kind == "coconut_crab":
        r = (220, 90, 50)
        d.ellipse([c - s * 0.7, c - s * 0.3, c + s * 0.7, c + s * 0.4], fill=r, outline=INK, width=6)
        for side in (-1, 1):
            d.ellipse([c + side * s * 0.9 - s * 0.25, c - s * 0.7, c + side * s * 0.9 + s * 0.25, c - s * 0.25], fill=r, outline=INK, width=6)
        d.ellipse([c - s * 0.3, c - s * 0.6, c + s * 0.3, c - s * 0.15], fill=(140, 95, 60), outline=INK, width=5)
    elif kind in ("tunnel_bear", "werewolf"):
        b = (110, 70, 40) if kind == "tunnel_bear" else (90, 90, 100)
        d.ellipse([c - s * 0.7, c - s * 0.4, c + s * 0.7, c + s * 0.8], fill=b, outline=INK, width=7)
        d.ellipse([c - s * 0.5, c - s * 0.9, c + s * 0.5, c - s * 0.05], fill=b, outline=INK, width=7)
        for dx in (-0.4, 0.4):
            d.ellipse([c + dx * s - 40, c - s * 0.95 - 40, c + dx * s + 40, c - s * 0.95 + 40], fill=b, outline=INK, width=6)
        for dx in (-0.2, 0.2):
            d.line([c + dx * s - 25, c - s * 0.55 - (12 if dx < 0 else -12), c + dx * s + 25, c - s * 0.55 + (12 if dx < 0 else -12)], fill=INK, width=9)
            d.ellipse([c + dx * s - 12, c - s * 0.5 - 12, c + dx * s + 12, c - s * 0.5 + 12], fill=(255, 60, 40))
        d.rectangle([c - s * 0.2, c - s * 0.3, c + s * 0.2, c - s * 0.2], fill=WHITE, outline=INK, width=4)
    else:  # scorpion / fallback
        d.ellipse([c - s * 0.5, c - s * 0.25, c + s * 0.5, c + s * 0.25], fill=(160, 60, 160), outline=INK, width=6)
    return im


BEARS = {"black": (50, 48, 55), "brown": (140, 90, 50), "mother": (190, 120, 90), "panda": (245, 245, 245),
         "science": (170, 120, 70), "polar": (240, 245, 255), "spirit": (150, 210, 255)}


@lru_cache(maxsize=16)
def bear_sprite(kind):
    col = BEARS.get(kind, BEARS["brown"])
    im = Image.new("RGBA", (520, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = 260
    dark = (40, 40, 45) if kind == "panda" else shade(col, 0.75)
    d.rounded_rectangle([c - 150, 330, c + 150, 650], 90, fill=col, outline=INK, width=8)  # body
    d.ellipse([c - 90, 400, c + 90, 600], fill=shade(col, 1.1) if kind != "black" else (90, 85, 95))
    for side in (-1, 1):  # arms + legs
        d.rounded_rectangle([c + side * 150 - 40, 360, c + side * 150 + 40, 540], 40, fill=dark if kind == "panda" else col, outline=INK, width=7)
        d.rounded_rectangle([c + side * 80 - 50, 600, c + side * 80 + 50, 690], 40, fill=dark if kind == "panda" else col, outline=INK, width=7)
    for side in (-1, 1):  # ears
        d.ellipse([c + side * 115 - 55, 40, c + side * 115 + 55, 150], fill=dark if kind == "panda" else col, outline=INK, width=7)
    d.ellipse([c - 160, 70, c + 160, 360], fill=col, outline=INK, width=8)  # head
    if kind == "panda":
        for side in (-1, 1):
            d.ellipse([c + side * 65 - 45, 165, c + side * 65 + 45, 245], fill=dark)
    for side in (-1, 1):
        d.ellipse([c + side * 65 - 16, 190, c + side * 65 + 16, 222], fill=WHITE if kind in ("black",) else INK)
    d.ellipse([c - 70, 240, c + 70, 330], fill=shade(col, 1.15) if kind not in ("black",) else (110, 100, 110), outline=INK, width=5)
    d.ellipse([c - 26, 250, c + 26, 285], fill=INK)
    d.arc([c - 40, 270, c + 40, 320], 20, 160, fill=INK, width=7)
    if kind == "mother":
        d.polygon([(c + 80, 70), (c + 150, 40), (c + 150, 110)], fill=(240, 90, 140), outline=INK)
        d.polygon([(c + 80, 70), (c + 10, 40), (c + 10, 110)], fill=(240, 90, 140), outline=INK)
    if kind == "science":
        for side in (-1, 1):
            d.ellipse([c + side * 65 - 40, 165, c + side * 65 + 40, 245], outline=(60, 60, 70), width=12)
        d.rectangle([c - 150, 360, c + 150, 420], fill=WHITE, outline=INK, width=5)
    return im


def quest_card(title, task, reward, done):
    w = int(WW * 0.86)
    im = Image.new("RGBA", (w, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 519], 34, fill=(255, 248, 225, 245), outline=INK + (255,), width=8)
    d.rounded_rectangle([0, 0, w - 1, 110], 34, fill=(255, 196, 40, 255), outline=INK + (255,), width=8)
    sp = fit(text_sprite(title.upper(), 58, INK), w - 60)
    im.alpha_composite(sp, (int(w / 2 - sp.width / 2), int(55 - sp.height / 2)))
    y = 150
    for line in wrap(task, 26):
        sp = text_sprite(line, 46, (40, 40, 50), path=noir.F_XB)
        im.alpha_composite(sp, (60, y))
        y += sp.height + 4
    sp = text_sprite("REWARD: " + reward, 44, (30, 140, 60), path=noir.F_XB)
    im.alpha_composite(fit(sp, w - 100), (60, 430))
    if done:
        d.ellipse([w - 170, 140, w - 50, 260], fill=(60, 190, 80, 255), outline=INK + (255,), width=6)
        d.line([w - 145, 200, w - 118, 230, w - 72, 165], fill=WHITE + (255,), width=16)
    return im


def wrap(text, n):
    out, line = [], ""
    for wd in text.split():
        if len(line) + len(wd) + 1 > n and line:
            out.append(line)
            line = wd
        else:
            line = (line + " " + wd).strip()
    if line:
        out.append(line)
    return out


# ---------------------------------------------------------------- shots

def shot_field(sc, f, t, accent):
    img = field_bg(sc.get("field", "sunflower")).copy()
    px = 0.5
    pl = sc.get("player", {})
    moving = bool(pl.get("path"))
    if moving:
        px = keyed(pl["path"], f)[0]
    elif "x" in pl:
        px = pl["x"]
    x, y = WW * px, WH * pl.get("y", 0.80)
    # pollen pops
    if sc.get("pops", True):
        rnd = random.Random(int(t * 6))
        for k in range(3):
            ph = (t * 2 + k / 3) % 1
            sx = x + (k - 1) * 220 + 40 * math.sin(k * 7 + int(t * 2 + k / 3))
            sy = y - 60 - ph * 160
            sp = text_sprite("+" + str(sc.get("pop_value", 10)), 46, WHITE, 4)
            paste_c(img, sp, sx, sy, 1.0, max(0.0, 1 - ph))
    for m in sc.get("mobs", []):
        if m.get("die") is not None and f > m["die"] + 0.15:
            continue
        sp = mob_sprite(m["kind"])
        k = m.get("s", 0.6)
        alpha = 1.0
        if m.get("die") is not None and f > m["die"]:
            alpha = max(0.0, 1 - (f - m["die"]) / 0.15)
        mx, my = WW * m.get("x", 0.75), WH * m.get("y", 0.62) + 8 * math.sin(t * 4)
        paste_c(img, sp, mx, my, k, alpha)
    place_player(img, x, y, t, moving, pl.get("s", 1.0), pl.get("pose"))
    tgt = None
    if sc.get("mobs") and sc.get("attack", True):
        m = sc["mobs"][0]
        tgt = (WW * m.get("x", 0.75), WH * m.get("y", 0.62))
    swarm(img, x, y - 330, sc.get("bees", 6), t, target=tgt, color_list=sc.get("bee_colors"))
    hud(img, sc, f)
    return img


@lru_cache(maxsize=4)
def hive_bg():
    img = field_bg("dandelion").copy()
    return img


def hex_pts(cx, cy, r):
    return [(cx + r * math.cos(math.pi / 3 * i + math.pi / 6), cy + r * math.sin(math.pi / 3 * i + math.pi / 6)) for i in range(6)]


def shot_hive(sc, f, t, accent):
    img = hive_bg().copy()
    d = ImageDraw.Draw(img)
    slots = sc.get("slots", 25)
    filled = sc.get("bees", 6)
    cols = 5
    rows = math.ceil(slots / cols)
    r = 86
    gx0, gy0 = WW / 2 - (cols - 1) * r * 0.9, WH * 0.30
    d.rounded_rectangle([gx0 - r * 1.4, gy0 - r * 1.4, WW - gx0 + r * 1.4, gy0 + (rows - 1) * r * 1.6 + r * 1.4], 40,
                        fill=(170, 115, 60, 255), outline=INK + (255,), width=10)
    hatch = sc.get("hatch")
    bcols = sc.get("bee_colors")
    for i in range(slots):
        rr, cc = divmod(i, cols)
        cx = gx0 + cc * r * 1.8
        cy = gy0 + rr * r * 1.6
        d.polygon(hex_pts(cx, cy, r * 0.95), fill=(250, 200, 70, 255) if i < filled else (120, 80, 45, 255), outline=INK + (255,))
        if i < filled and not (hatch == i and f < sc.get("hatch_at", 0.4)):
            col = bcols[i % len(bcols)] if bcols else None
            sp = bee_sprite(int(t * 10 + i) % 2, tuple(col) if col else None, 60)
            paste_c(img, sp, cx, cy + 4 * math.sin(t * 3 + i))
        if hatch == i:
            ha = sc.get("hatch_at", 0.4)
            if f < ha:
                eg = egg_sprite(sc.get("egg", "basic"))
                paste_c(img, eg, cx + 6 * math.sin(t * 40) * (f / ha), cy, 0.35)
            elif f < ha + 0.12:
                fl = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
                ImageDraw.Draw(fl).ellipse([0, 0, 299, 299], fill=(255, 255, 255, int(255 * (1 - (f - ha) / 0.12))))
                paste_c(img, fl, cx, cy)
    place_player(img, WW * 0.5, WH * 0.86, t, False, 1.0, sc.get("pose"))
    # conversion stream: honey drops from player to hive
    if sc.get("pollen") is not None and sc["pollen"][1] < sc["pollen"][0]:
        for k in range(6):
            ph = (t * 1.5 + k / 6) % 1
            x = WW * 0.5 + 30 * math.sin(k * 3)
            y = WH * 0.72 - ph * (WH * 0.72 - gy0 - rows * r)
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(255, 190, 30, 230), outline=INK + (255,), width=3)
    hud(img, sc, f)
    return img


@lru_cache(maxsize=8)
def egg_sprite(kind):
    col = {"basic": (245, 240, 225), "silver": (200, 205, 215), "gold": (250, 200, 50), "diamond": (140, 220, 250),
           "star": (255, 240, 120), "mythic": (190, 110, 240)}.get(kind, (245, 240, 225))
    im = Image.new("RGBA", (420, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([30, 20, 390, 500], fill=col, outline=INK, width=10)
    d.ellipse([90, 80, 170, 200], fill=shade(col, 1.15))
    if kind in ("star", "mythic", "diamond"):
        for i in range(6):
            a = i * math.pi / 3
            d.ellipse([210 + 120 * math.cos(a) - 14, 280 + 150 * math.sin(a) - 14, 210 + 120 * math.cos(a) + 14,
                       280 + 150 * math.sin(a) + 14], fill=WHITE)
    return im


def shot_egg(sc, f, t, accent):
    img = noir._grad(WW, WH, (40, 30, 70), (120, 60, 140)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for i in range(16):  # sun rays
        a = i * math.pi / 8 + t * 0.3
        d.polygon([(WW / 2, WH * 0.45), (WW / 2 + math.cos(a) * 1600, WH * 0.45 + math.sin(a) * 1600),
                   (WW / 2 + math.cos(a + 0.12) * 1600, WH * 0.45 + math.sin(a + 0.12) * 1600)], fill=(255, 255, 255, 30))
    ha = sc.get("hatch_at", 0.45)
    if f < ha:
        shake = 14 * math.sin(t * 50) * (f / ha)
        paste_c(img, egg_sprite(sc.get("egg", "basic")), WW / 2 + shake, WH * 0.47, 1.0 + 0.1 * f / ha, 1.0, shake * 0.4)
        if ha >= 0.99:  # egg reward card: no hatch, show labels right away
            u = min(1, f / 0.15)
            if sc.get("rarity"):
                rc = tuple(sc.get("rarity_color", (255, 214, 40)))
                paste_c(img, fit(text_sprite(sc["rarity"], 110, rc, 8), WW - 120), WW / 2, WH * 0.70, back_out(u))
            if sc.get("bee"):
                paste_c(img, fit(text_sprite(sc["bee"].upper(), 90, WHITE, 7), WW - 120), WW / 2, WH * 0.78, back_out(u))
    else:
        u = min(1, (f - ha) / 0.15)
        col = sc.get("color")
        sp = bee_sprite(int(t * 14) % 2, tuple(col) if col else None, 300)
        paste_c(img, sp, WW / 2, WH * 0.47 + 15 * math.sin(t * 3), back_out(u))
        if sc.get("rarity"):
            rc = tuple(sc.get("rarity_color", (255, 214, 40)))
            paste_c(img, fit(text_sprite(sc["rarity"], 110, rc, 8), WW - 120), WW / 2, WH * 0.70, back_out(u))
        if sc.get("bee"):
            paste_c(img, fit(text_sprite(sc["bee"].upper(), 90, WHITE, 7), WW - 120), WW / 2, WH * 0.78, back_out(u))
        if u < 1:
            fl = Image.new("RGBA", (WW, WH), (255, 255, 255, int(200 * (1 - u))))
            img.alpha_composite(fl)
    return img


def shot_bear(sc, f, t, accent):
    img = field_bg(sc.get("field", "sunflower")).copy()
    bk = sc.get("bear", "black")
    sp = bear_sprite(bk)
    paste_c(img, sp, WW * 0.70, WH * 0.70 + 10 * math.sin(t * 2), 1.15)
    # exclamation over the bear
    d = ImageDraw.Draw(img)
    if not sc.get("done"):
        ex = text_sprite("!", 160, (255, 214, 40), 10)
        paste_c(img, ex, WW * 0.70, WH * 0.36 + 14 * math.sin(t * 5))
    place_player(img, WW * 0.25, WH * 0.88, t, False, 1.0, sc.get("pose"))
    swarm(img, WW * 0.25, WH * 0.62, sc.get("bees", 4), t, radius=120, color_list=sc.get("bee_colors"))
    if sc.get("quest"):
        k = back_out(min(1, f / 0.12))
        done = sc.get("done") is not None and f >= sc["done"]
        card = quest_card(sc["quest"], sc.get("task", ""), sc.get("reward", ""), done)
        paste_c(img, card, WW / 2, WH * 0.25, k)
    hud(img, sc, f)
    return img


def shot_boss(sc, f, t, accent):
    img = field_bg(sc.get("field", "clover")).copy()
    img = Image.blend(img, Image.new("RGBA", img.size, (40, 0, 30, 255)), 0.35)
    boss = sc.get("boss", "king_beetle")
    a, b = sc.get("hp", [1.0, 0.0])
    hp = a + (b - a) * ease(min(1, f / 0.85))
    dead = hp <= 0.001 and f > 0.86
    bx, by = WW * 0.62, WH * 0.58
    if not dead:
        k = 1.0 + 0.02 * math.sin(t * 3)
        paste_c(img, mob_sprite(boss, 300), bx + 10 * math.sin(t * 9) * (1 - hp), by, k)
    else:
        u = min(1, (f - 0.86) / 0.14)
        paste_c(img, mob_sprite(boss, 300), bx, by + u * 200, 1.0, 1 - u)
    place_player(img, WW * 0.22, WH * 0.90, t, False, 0.9, sc.get("pose"))
    swarm(img, WW * 0.3, WH * 0.75, sc.get("bees", 10), t, radius=220, target=None if dead else (bx, by),
          color_list=sc.get("bee_colors"))
    # damage numbers
    if not dead and sc.get("dmg", True):
        for k in range(4):
            ph = (t * 1.8 + k / 4) % 1
            sp = text_sprite(str(sc.get("dmg_value", 40 + 17 * k)), 54, (255, 80, 60), 5)
            paste_c(img, sp, bx + (k - 1.5) * 120, by - 220 - ph * 140, 1.0, max(0.0, 1 - ph))
    label = sc.get("label", boss.replace("_", " ").upper())
    draw_bar(img, WW * 0.1, WH * 0.135, WW * 0.8, 90, hp, (230, 50, 50), label)
    hud(img, sc, f)
    return img


@lru_cache(maxsize=8)
def item_sprite(kind):
    im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == "jar":
        d.rounded_rectangle([150, 160, 450, 540], 50, fill=(200, 230, 245, 230), outline=INK, width=10)
        d.rounded_rectangle([170, 330, 430, 520], 40, fill=(255, 196, 40))
        d.rectangle([170, 110, 430, 170], fill=(200, 140, 70), outline=INK, width=8)
    elif kind in ("backpack", "pouch"):
        d.rounded_rectangle([140, 140, 460, 540], 70, fill=(200, 140, 60), outline=INK, width=10)
        d.rounded_rectangle([190, 330, 410, 480], 30, fill=(170, 110, 45), outline=INK, width=8)
        d.arc([220, 60, 380, 220], 180, 360, fill=INK, width=14)
    elif kind == "canister":
        d.rounded_rectangle([170, 120, 430, 550], 30, fill=(150, 160, 175), outline=INK, width=10)
        for y in (220, 330, 440):
            d.rectangle([170, y, 430, y + 20], fill=(110, 118, 130))
        d.rectangle([250, 70, 350, 130], fill=(90, 95, 110), outline=INK, width=8)
    elif kind in ("scooper", "rake", "clippers"):
        d.line([150, 520, 380, 200], fill=(150, 100, 55), width=40)
        if kind == "rake":
            d.rectangle([280, 120, 520, 170], fill=(170, 175, 185), outline=INK, width=8)
            for x in range(300, 520, 45):
                d.line([x, 170, x, 240], fill=INK, width=12)
        else:
            d.pieslice([300, 80, 520, 300], 180, 360, fill=(200, 205, 215), outline=INK, width=10)
    elif kind == "egg":
        im.alpha_composite(egg_sprite("basic").resize((360, 450)), (120, 80))
    elif kind == "jelly":
        d.ellipse([140, 200, 460, 520], fill=(255, 240, 120), outline=INK, width=10)
        d.ellipse([200, 250, 280, 330], fill=(255, 255, 220))
    return im


def shot_shop(sc, f, t, accent):
    img = noir._grad(WW, WH, (255, 215, 120), (240, 150, 60)).convert("RGBA")
    noir._halftone(img, (255, 255, 255), 50, step=34, r=8)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([WW * 0.1, WH * 0.2, WW * 0.9, WH * 0.78], 50, fill=(255, 250, 235, 255), outline=INK + (255,), width=12)
    k = back_out(min(1, f / 0.15))
    paste_c(img, item_sprite(sc.get("icon", "jar")), WW / 2, WH * 0.40 + 12 * math.sin(t * 2.5), k)
    paste_c(img, fit(text_sprite(sc.get("item", "").upper(), 110, INK), WW * 0.72), WW / 2, WH * 0.58, k)
    if sc.get("line1"):
        paste_c(img, fit(text_sprite(sc["line1"], 64, (60, 60, 70), path=noir.F_XB), WW * 0.72), WW / 2, WH * 0.645, k)
    if sc.get("price"):
        sp = text_sprite(sc["price"], 70, WHITE, 5)
        bw = sp.width + 80
        d.rounded_rectangle([WW / 2 - bw / 2, WH * 0.69, WW / 2 + bw / 2, WH * 0.75], 30, fill=(60, 180, 80, 255), outline=INK + (255,), width=8)
        paste_c(img, sp, WW / 2, WH * 0.72)
    if sc.get("bought") is not None and f >= sc["bought"]:
        st = text_sprite("BOUGHT!", 120, (60, 190, 80), 10)
        paste_c(img, st, WW / 2, WH * 0.30, back_out(min(1, (f - sc["bought"]) / 0.1)), 1.0, -8)
    return img


noir.SHOTS.update({"field": shot_field, "hive": shot_hive, "bear": shot_bear, "boss": shot_boss,
                   "shop": shot_shop, "egg": shot_egg})


def render(story_path, out_path):
    noir.render(story_path, out_path)
