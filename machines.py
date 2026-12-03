"""Animated cutaway diagrams for the everyday-machine explainers (2026-12-03).

A scene with "diagram": {"kind": "lock", ...} is drawn here instead of a cartoon background.
Everything is drawn in screen space (1080x1920) at 2x and placed on the world canvas.
Keyframes use scene fractions (0-1), like the rest of cartoon.py.
"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
WORLD = (int(W * 1.12), int(H * 1.12))
S = 2  # supersampling
FONT = None


def _font(size):
    from cartoon import F_XB
    return ImageFont.truetype(F_XB, int(size * S))


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def kv(keys, f, default=0.0):
    """Interpolate [[frac, value], ...]."""
    if not keys:
        return default
    keys = sorted(keys, key=lambda k: k[0])
    if f <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f < b[0]:
            return a[1] + (b[1] - a[1]) * ease((f - a[0]) / max(1e-6, b[0] - a[0]))
    return keys[-1][1]


def P(v):
    return int(round(v * S))


# ---------------------------------------------------------------- background
@lru_cache(maxsize=4)
def bg_image(kind="studio"):
    im = Image.new("RGBA", (W * S, H * S))
    d = ImageDraw.Draw(im)
    top, bot = (232, 240, 248), (196, 212, 230)
    for y in range(H * S):
        k = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)) + (255,))
    for x in range(0, W, 60):  # soft grid
        d.line([(P(x), 0), (P(x), H * S)], fill=(255, 255, 255, 70), width=P(2))
    for y in range(0, H, 60):
        d.line([(0, P(y)), (W * S, P(y))], fill=(255, 255, 255, 70), width=P(2))
    return im


# ---------------------------------------------------------------- pin-tumbler lock
STEEL = (158, 168, 182)
BRASS = (222, 176, 64)
BRASS_D = (170, 128, 36)
PLUG = (238, 204, 120)
HOUSING = (120, 132, 150)
OUT = (34, 38, 52)
RED = (232, 64, 64)
GREEN = (52, 190, 96)

LK = dict(x0=110, x1=960, top=560, shear=1000, kw_top=1060, kw_bot=1175, bottom=1240,
          pins=[300, 420, 540, 660, 780], pw=64, rest=1160, driver=120, chamber_top=610)
KEY_LEN = [120, 150, 95, 140, 110]          # bottom-pin lengths
WRONG = [120, 150, 125, 140, 85]            # a wrong key's cut depths (pins 3 and 5 off)


def key_profile_y(xrel, cuts):
    """Top edge (y) of the key blade at a position measured from the pin row (key fully in = xrel = pin x)."""
    xs = LK["pins"]
    tops = [LK["shear"] + c for c in cuts]
    tip = xs[-1] + 95
    if xrel > tip:
        return None
    if xrel > xs[-1] + 40:  # tapered tip
        k = (xrel - (xs[-1] + 40)) / 55
        return tops[-1] + (LK["kw_bot"] - 12 - tops[-1]) * k
    if xrel <= xs[0]:
        return tops[0] - 0 if xrel > xs[0] - 50 else LK["kw_top"] + 6  # shoulder
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        if a <= xrel <= b:
            m = (a + b) / 2
            peak = LK["kw_top"] + 8  # ridge between cuts
            if xrel < m:
                return tops[i] + (peak - tops[i]) * ease((xrel - a) / (m - a)) if xrel > a + 14 else tops[i]
            return peak + (tops[i + 1] - peak) * ease((xrel - m) / (b - 14 - m)) if xrel < b - 14 else tops[i + 1]
    return tops[-1]


def draw_lock(d, im, g, f):
    x0, x1, top, sh, kt, kb, bt = LK["x0"], LK["x1"], LK["top"], LK["shear"], LK["kw_top"], LK["kw_bot"], LK["bottom"]
    pw = LK["pw"]
    cuts = WRONG if g.get("wrong") else KEY_LEN
    ins = kv(g.get("key"), f, 0.0)            # 0 = out, 1 = fully in
    off = (1 - ins) * 900                     # how far the key still sticks out (px)
    show_key = bool(g.get("key"))
    # housing and plug
    d.rounded_rectangle([P(x0), P(top), P(x1), P(bt)], radius=P(28), fill=HOUSING + (255,), outline=OUT, width=P(6))
    d.rectangle([P(x0), P(sh), P(x1 - 40), P(bt - 40)], fill=PLUG + (255,), outline=OUT, width=P(5))
    d.rectangle([P(x0), P(kt), P(x1 - 60), P(kb)], fill=(70, 60, 50, 255))  # keyway
    # pins
    picks = g.get("pick")
    set_pins = set()
    lift_pin, lift_amt = None, 0.0
    if picks:  # [[frac_set, pin_index], ...] set one by one
        prev = 0.0
        for fs, pi in picks:
            if f >= fs:
                set_pins.add(pi)
                prev = fs
            elif lift_pin is None:
                lift_pin = pi
                lift_amt = ease((f - prev) / max(1e-6, fs - prev) * 1.25)
    states = []
    for i, px in enumerate(LK["pins"]):
        L = KEY_LEN[i]
        bottom = LK["rest"]
        if show_key:
            ky = key_profile_y(px + off, cuts) if px + off <= LK["pins"][-1] + 95 else None
            if ky is not None and off < px + 400:
                bottom = min(bottom, ky)
        if i == lift_pin:
            bottom = LK["rest"] - lift_amt * (LK["rest"] - (sh + L))
        kp_top = bottom - L
        drv_bot = kp_top
        if i in set_pins:
            drv_bot = min(drv_bot, sh)
            if i != lift_pin:
                bottom, kp_top = LK["rest"], LK["rest"] - L
        drv_top = drv_bot - LK["driver"]
        ok = abs(drv_bot - sh) < 6
        states.append(ok)
        # chamber
        d.rectangle([P(px - pw / 2 - 6), P(LK["chamber_top"]), P(px + pw / 2 + 6), P(kt)], fill=(60, 66, 80, 255))
        # spring
        n, sx = 9, pw * 0.42
        pts = []
        for k in range(n * 2 + 1):
            y = LK["chamber_top"] + (drv_top - LK["chamber_top"]) * k / (n * 2)
            x = px + (sx if k % 2 else -sx) * (0 if k in (0, n * 2) else 1)
            pts.append((P(x), P(y)))
        d.line(pts, fill=(210, 214, 222, 255), width=P(6), joint="curve")
        # driver (top) pin and key (bottom) pin
        d.rounded_rectangle([P(px - pw / 2), P(drv_top), P(px + pw / 2), P(drv_bot)], radius=P(10),
                            fill=STEEL + (255,), outline=OUT, width=P(5))
        d.rounded_rectangle([P(px - pw / 2), P(kp_top), P(px + pw / 2), P(bottom)], radius=P(10),
                            fill=BRASS + (255,), outline=OUT, width=P(5))
        d.polygon([(P(px - pw / 2 + 3), P(bottom - 14)), (P(px + pw / 2 - 3), P(bottom - 14)), (P(px), P(bottom + 4))],
                  fill=BRASS_D + (255,))
    # key
    if show_key:
        pts = [(P(x0 - 400 - off), P(kb - 4))]
        x = x0 - 400 - off
        while x <= LK["pins"][-1] + 95 - off:
            y = key_profile_y(x + off, cuts)
            if y is None:
                break
            pts.append((P(x), P(min(y, kb - 8) if x > x0 - off else kt + 6)))
            x += 6
        pts.append((P(LK["pins"][-1] + 95 - off), P(kb - 8)))
        pts.append((P(LK["pins"][-1] + 95 - off), P(kb - 4)))
        d.polygon(pts, fill=(205, 210, 220, 255), outline=OUT, width=P(4))
        # key bow (handle)
        bx = x0 - 400 - off
        d.ellipse([P(bx - 230), P(kt - 150), P(bx + 20), P(kb + 150)], fill=(205, 210, 220, 255), outline=OUT, width=P(6))
        d.ellipse([P(bx - 160), P(kt - 10), P(bx - 90), P(kb - 40)], fill=(0, 0, 0, 0), outline=OUT, width=P(6))
    if picks:  # tension wrench + pick
        d.rectangle([P(x0 - 160), P(kb - 26), P(x0 + 60), P(kb - 8)], fill=(60, 64, 76, 255))
        tx_ = LK["pins"][lift_pin] if lift_pin is not None else LK["pins"][-1] + 60
        ty_ = LK["rest"] - lift_amt * (LK["rest"] - (sh + KEY_LEN[lift_pin])) if lift_pin is not None else kb - 30
        d.line([(P(x0 - 260), P(kb - 40)), (P(tx_ - 30), P(kb - 40)), (P(tx_), P(ty_ + 4))],
               fill=OUT + (255,), width=P(16), joint="curve")
        d.line([(P(x0 - 260), P(kb - 40)), (P(tx_ - 30), P(kb - 40)), (P(tx_), P(ty_ + 4))],
               fill=(225, 228, 236, 255), width=P(9), joint="curve")
    # shear line
    sl = g.get("shear")
    if sl is not None and f >= sl:
        all_ok = all(states)
        col = GREEN if all_ok else RED
        a = min(1.0, (f - sl) / 0.08)
        for xx in range(x0 - 30, x1 + 30, 44):
            d.line([(P(xx), P(sh)), (P(xx + 26), P(sh))], fill=col + (int(255 * a),), width=P(9))
        for i, px in enumerate(LK["pins"]):
            if not states[i]:
                r = 26 + 4 * math.sin(f * 40)
                d.ellipse([P(px - r), P(sh - r), P(px + r), P(sh + r)], outline=RED + (int(255 * a),), width=P(7))
    # front of the lock (the face you put the key into)
    d.rounded_rectangle([P(x0 - 26), P(top - 10), P(x0 + 14), P(bt + 10)], radius=P(12), fill=(150, 160, 176, 255),
                        outline=OUT, width=P(6))
    d.rectangle([P(x0 - 26), P(kt), P(x0 + 14), P(kb)], fill=(40, 36, 32, 255))
    return states


def draw_endview(d, g, f, states, cx=540, cy=330, r=180):
    """Small 'looking into the lock' view: the plug turns, or jams."""
    rot = kv(g.get("turn"), f, 0.0)
    if g.get("jam") and f >= g["jam"]:
        rot = 9 * abs(math.sin((f - g["jam"]) * 30))
    d.ellipse([P(cx - r - 26), P(cy - r - 26), P(cx + r + 26), P(cy + r + 26)], fill=(255, 255, 255, 200))
    d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=HOUSING + (255,), outline=OUT, width=P(6))
    rp = r * 0.68
    d.ellipse([P(cx - rp), P(cy - rp), P(cx + rp), P(cy + rp)], fill=PLUG + (255,), outline=OUT, width=P(6))
    a = math.radians(rot)
    # keyway slot rotates with the plug
    pts = []
    for (dx, dy) in [(-14, -rp * 0.75), (14, -rp * 0.75), (14, rp * 0.75), (-14, rp * 0.75)]:
        pts.append((P(cx + dx * math.cos(a) - dy * math.sin(a)), P(cy + dx * math.sin(a) + dy * math.cos(a))))
    d.polygon(pts, fill=(60, 50, 40, 255))
    # arrow showing the turn
    if g.get("turn") and rot > 5:
        d.arc([P(cx - r - 50), P(cy - r - 50), P(cx + r + 50), P(cy + r + 50)], -90, -90 + rot, fill=GREEN + (255,), width=P(14))


def label(im, text, x, y, tx=None, ty=None, k=1.0, col=(30, 34, 48), size=54, fill=(255, 255, 255)):
    """A tag at (x, y), optionally with a line pointing to (tx, ty)."""
    if k <= 0:
        return
    d = ImageDraw.Draw(im)
    f = _font(size)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = P(22)
    if tx is not None:
        d.line([(P(x), P(y)), (P(tx), P(ty))], fill=col + (255,), width=P(6))
        d.ellipse([P(tx - 12), P(ty - 12), P(tx + 12), P(ty + 12)], fill=col + (255,))
    sc_ = 0.7 + 0.3 * ease(k * 3)
    w_, h_ = (tw + pad * 2) * sc_, (th + pad * 2) * sc_
    box = [P(x) - w_ / 2, P(y) - h_ / 2, P(x) + w_ / 2, P(y) + h_ / 2]
    d.rounded_rectangle(box, radius=P(18), fill=fill + (255,), outline=col + (255,), width=P(6))
    if sc_ > 0.95:
        d.text((P(x), P(y)), text, font=f, fill=(col if fill == (255, 255, 255) else (255, 255, 255)) + (255,), anchor="mm")


def draw(sc, lt, dur):
    g = sc["diagram"]
    f = lt / max(0.01, dur)
    im = bg_image().copy()
    d = ImageDraw.Draw(im)
    states = []
    if g["kind"] == "lock":
        states = draw_lock(d, im, g, f)
        if g.get("endview"):
            draw_endview(d, g, f, states)
    for lb in g.get("labels", []):  # [at, text, x, y, tx, ty]
        if f >= lb[0]:
            label(im, lb[1], *lb[2:6], k=(f - lb[0]) / 0.15 if f < lb[0] + 0.15 else 1.0)
    tg = g.get("tag")  # [at, text, "red"|"green"] big pill above the diagram
    if tg and f >= tg[0]:
        col = {"red": RED, "green": GREEN}.get(tg[2], (30, 34, 48))
        label(im, tg[1], 540, 470, k=(f - tg[0]) / 0.15 if f < tg[0] + 0.15 else 1.0, col=col, size=78, fill=col)
    small = im.reduce(S)
    world = world_bg().copy()
    world.paste(small, ((WORLD[0] - W) // 2, (WORLD[1] - H) // 2))
    return world


@lru_cache(maxsize=1)
def world_bg():
    return bg_image().reduce(S).resize(WORLD, Image.BILINEAR)
