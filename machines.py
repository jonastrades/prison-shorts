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
    dy = 0
    if g["kind"] == "microwave":
        draw_microwave(d, im, g, f, lt)
    elif g["kind"] == "molecules":
        draw_molecules(d, g, f, lt)
    elif g["kind"] == "engine":
        draw_engine(d, im, g, f, lt)
    elif g["kind"] == "fridge":
        draw_fridge(d, im, g, f, lt)
    elif g["kind"] == "zipper":
        draw_zipper(d, im, g, f, lt)
    elif g["kind"] == "teeth":
        draw_teeth_closeup(d, g, f, lt)
    elif g["kind"] == "elevator":
        draw_elevator(d, im, g, f, lt)
    elif g["kind"] == "lift_inside":
        draw_lift_inside(d, im, g, f, lt)
    elif g["kind"] == "kitchen":
        draw_kitchen(d, im, g, f, lt)
    elif g["kind"] == "car_water":
        draw_car_water(d, im, g, f, lt)
    if g["kind"] == "toilet":
        dy = 110  # sit lower, clear of the hook text
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw_toilet(ImageDraw.Draw(lay), lay, g, f, lt)
        im.alpha_composite(lay, (0, P(dy)))
        d = ImageDraw.Draw(im)
    for lb in g.get("labels", []):  # [at, text, x, y, tx, ty]
        if f >= lb[0]:
            label(im, lb[1], lb[2], lb[3] + dy, lb[4], lb[5] + dy, k=(f - lb[0]) / 0.15 if f < lb[0] + 0.15 else 1.0)
    tg = g.get("tag")  # [at, text, "red"|"green"] big pill above the diagram
    if tg and f >= tg[0]:
        col = {"red": RED, "green": GREEN}.get(tg[2], (30, 34, 48))
        label(im, tg[1], 540, tg[3] if len(tg) > 3 else 470, k=(f - tg[0]) / 0.15 if f < tg[0] + 0.15 else 1.0, col=col, size=78, fill=col)
    small = im.reduce(S)
    world = world_bg().copy()
    world.paste(small, ((WORLD[0] - W) // 2, (WORLD[1] - H) // 2))
    return world


@lru_cache(maxsize=1)
def world_bg():
    return bg_image().reduce(S).resize(WORLD, Image.BILINEAR)


# ---------------------------------------------------------------- flush toilet (siphon)
WATER = (64, 156, 236)
WATER_D = (40, 112, 200)
PORC = (250, 250, 252)
PORC_S = (205, 212, 224)

TANK = (600, 330, 990, 880)          # x0, y0, x1, y1 (inside)
TRAP = [(330, 1440), (300, 1520), (380, 1560), (520, 1500), (585, 1330), (650, 1300),
        (700, 1360), (700, 1500), (700, 1800)]  # trapway centerline: bowl outlet -> crest -> drain


def _poly_mask(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([(P(x), P(y)) for x, y in pts], fill=255)
    return m


def _path_pts(pts, frac):
    """Polyline from start to `frac` of its length."""
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    tot, want, out = sum(segs), sum(segs) * max(0.0, min(1.0, frac)), [pts[0]]
    for (a, b), L in zip(zip(pts, pts[1:]), segs):
        if want >= L:
            out.append(b)
            want -= L
        else:
            k = want / L
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
            break
    return out


def draw_toilet(d, im, g, f, t):
    tl = kv(g.get("tank"), f, 1.0)          # tank water 0..1
    bowl = kv(g.get("bowl"), f, 0.0)        # bowl water 0 (normal) .. 1 (up to the crest) or -1 (emptied)
    pipe = kv(g.get("pipe"), f, 0.0)        # trapway filled past the crest 0..1
    flap = kv(g.get("flap"), f, 0.0)        # flapper open angle 0..70
    handle = kv(g.get("handle"), f, 0.0)
    x0, y0, x1, y1 = TANK
    # drain pipe in the floor/wall
    d.rectangle([P(0), P(1760), P(W), P(H)], fill=(170, 150, 130, 255))
    # trapway (pipe walls then inside)
    tp = [(P(x), P(y)) for x, y in TRAP]
    d.line(tp, fill=OUT + (255,), width=P(96), joint="curve")
    d.line(tp, fill=(236, 238, 244, 255), width=P(80), joint="curve")
    # water sitting in the trap's low part (always, so sewer gas can't come up)
    low = TRAP[:4]
    d.line([(P(x), P(y)) for x, y in low], fill=WATER + (255,), width=P(80), joint="curve")
    if pipe > 0:
        seg = _path_pts(TRAP, 0.35 + 0.65 * pipe)
        d.line([(P(x), P(y)) for x, y in seg], fill=WATER + (255,), width=P(80), joint="curve")
        if g.get("flow"):  # moving streaks inside the pipe
            for k in range(6):
                fr = 0.35 + ((t * 0.9 + k / 6) % 1) * 0.65 * pipe
                a = _path_pts(TRAP, fr)[-1]
                d.ellipse([P(a[0] - 14), P(a[1] - 14), P(a[0] + 14), P(a[1] + 14)], fill=(190, 225, 255, 255))
    # bowl (porcelain shell, then the basin)
    shell = [(110, 980), (620, 980), (600, 1120), (520, 1330), (430, 1470), (250, 1480), (150, 1300), (110, 1100)]
    d.polygon([(P(x), P(y)) for x, y in shell], fill=PORC + (255,), outline=OUT, width=P(7))
    basin = [(150, 1010), (580, 1010), (560, 1110), (470, 1290), (360, 1420), (300, 1430), (200, 1290), (160, 1130)]
    d.polygon([(P(x), P(y)) for x, y in basin], fill=PORC_S + (255,), outline=OUT, width=P(5))
    lvl = 1290 - 130 * max(0.0, bowl) + (140 * min(0.0, bowl) * -1)  # normal level 1290, rises to 1160
    if lvl < 1430:
        m = _poly_mask(im.size, basin)
        r = Image.new("L", im.size, 0)
        ImageDraw.Draw(r).rectangle([0, P(lvl), im.size[0], im.size[1]], fill=255)
        from PIL import ImageChops
        m = ImageChops.multiply(m, r)
        wl = Image.new("RGBA", im.size, WATER + (235,))
        im.alpha_composite(Image.composite(wl, Image.new("RGBA", im.size, (0, 0, 0, 0)), m))
        d = ImageDraw.Draw(im)
    # seat
    d.rounded_rectangle([P(90), P(950), P(640), P(995)], radius=P(20), fill=(245, 245, 250, 255), outline=OUT, width=P(6))
    # tank shell
    d.rounded_rectangle([P(x0 - 24), P(y0 - 40), P(x1 + 24), P(y1 + 24)], radius=P(30), fill=PORC + (255,), outline=OUT, width=P(7))
    d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=(226, 232, 240, 255))
    wy = y1 - (y1 - y0 - 120) * tl
    d.rectangle([P(x0), P(wy), P(x1), P(y1)], fill=WATER + (255,))
    for k in range(5):  # little surface ripples
        xx = x0 + 30 + k * 75 + 10 * math.sin(t * 3 + k)
        d.arc([P(xx), P(wy - 8), P(xx + 40), P(wy + 8)], 200, 340, fill=(200, 230, 255, 255), width=P(4))
    # pipe from tank to bowl rim
    d.rectangle([P(745), P(y1), P(815), P(1000)], fill=(236, 238, 244, 255), outline=OUT, width=P(5))
    if flap > 3 and tl > 0.02:
        for k in range(5):
            yy = y1 + ((t * 2.5 + k / 5) % 1) * 120
            d.ellipse([P(760), P(yy), P(800), P(yy + 30)], fill=WATER + (255,))
        d.polygon([(P(620), P(1000)), (P(800), P(1000)), (P(560), P(1060))], fill=WATER + (200,))
    # flapper: hinged rubber flap over the hole at the tank bottom
    hx, hy = 730, y1 - 8
    a = math.radians(-flap)
    fx, fy = hx + 100 * math.cos(a), hy + 100 * math.sin(a)
    d.line([(P(hx), P(hy)), (P(fx), P(fy))], fill=(200, 60, 60, 255), width=P(22))
    # chain + handle lever
    lx = 650 + 200 * math.cos(math.radians(-handle))
    ly = 400 + 200 * math.sin(math.radians(-handle))
    d.line([(P(610), P(400)), (P(lx), P(ly))], fill=(90, 96, 110, 255), width=P(16))
    d.line([(P(lx), P(ly)), (P(fx - 30), P(fy - 10))], fill=(120, 126, 140, 255), width=P(5))
    d.rounded_rectangle([P(560), P(375), P(620), P(425)], radius=P(10), fill=(170, 176, 190, 255), outline=OUT, width=P(5))
    # fill valve with float on an arm
    d.rectangle([P(905), P(420), P(945), P(y1)], fill=(150, 156, 170, 255), outline=OUT, width=P(4))
    fy_ = max(wy - 30, y0 + 40)
    d.line([(P(925), P(440)), (P(820), P(fy_))], fill=(110, 116, 130, 255), width=P(10))
    d.ellipse([P(760), P(fy_ - 40), P(880), P(fy_ + 40)], fill=(255, 170, 60, 255), outline=OUT, width=P(5))
    if g.get("refill") and f >= g["refill"] and tl < 0.98:  # water spraying in
        for k in range(6):
            yy = 450 + ((t * 3 + k / 6) % 1) * (wy - 450)
            d.ellipse([P(915), P(yy), P(935), P(yy + 26)], fill=WATER + (255,))


# ---------------------------------------------------------------- microwave oven
MW = dict(x0=110, y0=640, x1=970, y1=1240, cav=(160, 700, 700, 1180))


def _molecule(d, x, y, ang, s=1.0, hot=0.0):
    """Water molecule: one red oxygen, two white hydrogens; tilts with the field."""
    a = math.radians(ang)
    col = (int(220 + 35 * hot), int(60 - 20 * hot), int(60 - 20 * hot))
    for side in (-1, 1):
        b = a + side * math.radians(52)
        hx, hy = x + 30 * s * math.cos(b), y + 30 * s * math.sin(b)
        d.ellipse([P(hx - 12 * s), P(hy - 12 * s), P(hx + 12 * s), P(hy + 12 * s)], fill=(250, 250, 255, 255), outline=OUT, width=P(3))
    d.ellipse([P(x - 20 * s), P(y - 20 * s), P(x + 20 * s), P(y + 20 * s)], fill=col + (255,), outline=OUT, width=P(3))


def draw_microwave(d, im, g, f, t):
    x0, y0, x1, y1 = MW["x0"], MW["y0"], MW["x1"], MW["y1"]
    cx0, cy0, cx1, cy1 = MW["cav"]
    on = g.get("on", False)
    # body
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(34), fill=(70, 76, 92, 255), outline=OUT, width=P(7))
    glow = (255, 236, 170) if on else (40, 44, 56)
    d.rectangle([P(cx0), P(cy0), P(cx1), P(cy1)], fill=glow + (255,), outline=OUT, width=P(6))
    # control panel and magnetron box at the side
    d.rectangle([P(cx1 + 30), P(cy0), P(x1 - 40), P(cy1)], fill=(52, 56, 70, 255), outline=OUT, width=P(5))
    mg = g.get("magnetron")
    if mg is not None:
        a = min(1.0, max(0.0, (f - mg) / 0.1)) if f >= mg else 0
        if a:
            d.rounded_rectangle([P(cx1 + 50), P(cy0 + 30), P(x1 - 60), P(cy0 + 200)], radius=P(14),
                                fill=(200, 120, 60, int(255 * a)), outline=OUT, width=P(5))
            d.rectangle([P(cx1 - 2), P(cy0 + 60), P(cx1 + 50), P(cy0 + 150)], fill=(150, 156, 170, int(255 * a)))
    else:
        for k in range(4):
            d.ellipse([P(cx1 + 70), P(cy0 + 60 + k * 110), P(cx1 + 160), P(cy0 + 150 + k * 110)], fill=(90, 96, 112, 255), outline=OUT, width=P(4))
    # turntable + food (a mug of water / a bowl)
    spin = t * 60 if g.get("spin") else 0
    d.ellipse([P(cx0 + 60), P(cy1 - 60), P(cx1 - 60), P(cy1 - 20)], fill=(210, 230, 240, 200), outline=OUT, width=P(4))
    fx = (cx0 + cx1) / 2 + (120 * math.sin(math.radians(spin)) if g.get("spin") else 0)
    heat = kv(g.get("heat"), f, 0.0)
    food = (int(120 + 120 * heat), int(150 - 40 * heat), int(220 - 160 * heat))
    if g.get("fork"):
        sp = g.get("arc") is not None and f >= g["arc"]
        d.ellipse([P(fx - 190), P(cy1 - 90), P(fx + 190), P(cy1 - 30)], fill=(250, 250, 252, 255), outline=OUT, width=P(5))
        g["_tips"] = draw_fork(d, fx - 40, cy1 - 70, 1.0, t, spark=sp, fire=kv(g.get("fire"), f, 0.0))
        if g.get("focus") is not None and f >= g["focus"]:   # charge piling onto the tips
            for k, (tx, ty) in enumerate(g["_tips"]):
                for j in range(3):
                    ph = (t * 1.6 + j / 3 + k * 0.13) % 1
                    rr = 120 * (1 - ph) + 10
                    d.arc([P(tx - rr), P(ty - rr), P(tx + rr), P(ty + rr)], 120, 240, fill=(140, 90, 255, int(220 * ph)), width=P(5))
    else:
        d.rounded_rectangle([P(fx - 110), P(cy1 - 240), P(fx + 110), P(cy1 - 40)], radius=P(30), fill=food + (255,), outline=OUT, width=P(6))
    if heat > 0.5 and not g.get("fork"):  # steam
        for k in range(3):
            yy = cy1 - 270 - ((t * 60 + k * 40) % 120)
            d.arc([P(fx - 60 + k * 50), P(yy - 30), P(fx - 20 + k * 50), P(yy + 30)], 100, 260, fill=(255, 255, 255, 220), width=P(7))
    # microwaves bouncing around the box
    if g.get("waves"):
        n = 3
        for k in range(n):
            ph = t * 6 + k * 2.1
            pts = []
            yy = cy0 + 80 + k * 140
            for xx in range(cx0 + 10, cx1 - 10, 8):
                pts.append((P(xx), P(yy + 26 * math.sin(xx / 34 - ph))))
            d.line(pts, fill=(140, 90, 255, 230), width=P(7))
    # hot / cold spots (standing waves)
    if g.get("spots"):
        for i in range(4):
            for j in range(3):
                hx = cx0 + 80 + i * 150
                hy = cy0 + 90 + j * 150
                hot = (i + j) % 2 == 0
                c = (255, 80, 60, 140) if hot else (80, 160, 255, 140)
                r = 46 + 6 * math.sin(t * 5 + i + j)
                d.ellipse([P(hx - r), P(hy - r), P(hx + r), P(hy + r)], fill=c)
    # door mesh close-up
    if g.get("mesh"):
        d.rectangle([P(cx0), P(cy0), P(cx1), P(cy1)], fill=(30, 32, 40, 255))
        for xx in range(cx0 + 20, cx1 - 10, 44):
            for yy in range(cy0 + 20, cy1 - 10, 44):
                d.ellipse([P(xx), P(yy), P(xx + 26), P(yy + 26)], fill=(255, 236, 170, 255))
    if g.get("walls") is not None and f >= g["walls"]:
        a = int(255 * min(1, (f - g["walls"]) / 0.15))
        d.rectangle([P(cx0), P(cy0), P(cx1), P(cy1)], outline=(80, 210, 120, a), width=P(18))
    # handle
    d.rounded_rectangle([P(cx1 - 30), P(cy0 + 40), P(cx1 - 6), P(cy1 - 40)], radius=P(10), fill=(150, 156, 170, 255), outline=OUT, width=P(4))


def _bolt(d, x0, y0, x1, y1, seed, w=6, col=(200, 220, 255, 255)):
    """A jagged lightning arc from (x0, y0) to (x1, y1)."""
    import random
    r = random.Random(seed)
    pts = [(x0, y0)]
    n = 6
    for i in range(1, n):
        k = i / n
        pts.append((x0 + (x1 - x0) * k + r.uniform(-22, 22), y0 + (y1 - y0) * k + r.uniform(-22, 22)))
    pts.append((x1, y1))
    pp = [(P(a), P(b)) for a, b in pts]
    d.line(pp, fill=(120, 160, 255, 160), width=P(w * 3))
    d.line(pp, fill=col, width=P(w))


def draw_fork(d, cx, cy, sc, t, spark=False, fire=0.0):
    """A fork lying flat, tines pointing right; returns the tine tip points."""
    hx0 = cx - 170 * sc
    d.rounded_rectangle([P(hx0), P(cy - 14 * sc), P(cx + 20 * sc), P(cy + 14 * sc)], radius=P(12 * sc),
                        fill=(200, 206, 218, 255), outline=OUT, width=P(4))
    d.rounded_rectangle([P(cx), P(cy - 46 * sc), P(cx + 50 * sc), P(cy + 46 * sc)], radius=P(14 * sc),
                        fill=(200, 206, 218, 255), outline=OUT, width=P(4))
    tips = []
    for k in range(4):
        yy = cy - 36 * sc + k * 24 * sc
        d.polygon([(P(cx + 40 * sc), P(yy - 7 * sc)), (P(cx + 150 * sc), P(yy - 2 * sc)), (P(cx + 160 * sc), P(yy)),
                   (P(cx + 150 * sc), P(yy + 2 * sc)), (P(cx + 40 * sc), P(yy + 7 * sc))],
                  fill=(200, 206, 218, 255), outline=OUT)
        tips.append((cx + 160 * sc, yy))
    if spark:
        fr = int(t * 14)
        for k, (tx, ty) in enumerate(tips):
            if (fr + k) % 3 == 0:
                continue
            ex = tx + 70 * sc + 40 * sc * math.sin(fr * 1.7 + k)
            ey = ty + (k - 1.5) * 50 * sc + 30 * sc * math.cos(fr * 2.3 + k)
            _bolt(d, tx, ty, ex, ey, fr * 10 + k, w=max(3, int(5 * sc)))
            d.ellipse([P(tx - 12 * sc), P(ty - 12 * sc), P(tx + 12 * sc), P(ty + 12 * sc)], fill=(255, 255, 255, 255))
    if fire > 0:
        for k in range(3):
            fx = cx + 60 * sc + k * 40 * sc
            h = (70 + 30 * math.sin(t * 9 + k * 2)) * sc * fire
            d.polygon([(P(fx - 24 * sc), P(cy - 20 * sc)), (P(fx), P(cy - 20 * sc - h)), (P(fx + 24 * sc), P(cy - 20 * sc))],
                      fill=(255, 140, 40, 235))
            d.polygon([(P(fx - 12 * sc), P(cy - 20 * sc)), (P(fx), P(cy - 20 * sc - h * 0.55)), (P(fx + 12 * sc), P(cy - 20 * sc))],
                      fill=(255, 230, 90, 255))
    return tips


def draw_kitchen(d, im, g, f, t):
    """A kitchen with a microwave on the counter (for the character scenes)."""
    on = g.get("on", False) and not (g.get("off") is not None and f >= g["off"])
    sp = g.get("spark") is not None and f >= g["spark"] and on
    flick = sp and int(t * 14) % 2 == 0
    d.rectangle([P(0), P(0), P(W), P(H)], fill=(238, 222, 196, 255))
    for yy in range(700, 1300, 70):   # tiles
        d.line([(P(0), P(yy)), (P(W), P(yy))], fill=(222, 204, 176, 255), width=P(3))
    for xx in range(0, W, 120):
        d.line([(P(xx), P(700)), (P(xx), P(1300))], fill=(222, 204, 176, 255), width=P(3))
    for x in (40, 380, 720):          # upper cabinets
        d.rounded_rectangle([P(x), P(430), P(x + 320), P(650)], radius=P(14), fill=(150, 104, 70, 255), outline=OUT, width=P(5))
        d.rounded_rectangle([P(x + 140), P(600), P(x + 180), P(616)], radius=P(6), fill=(220, 220, 228, 255))
    d.rectangle([P(0), P(1300), P(W), P(1360)], fill=(90, 96, 110, 255), outline=OUT, width=P(5))   # counter
    d.rectangle([P(0), P(1360), P(W), P(H)], fill=(170, 120, 82, 255))
    for x in (40, 380, 720):
        d.rounded_rectangle([P(x), P(1400), P(x + 320), P(1880)], radius=P(14), outline=(120, 84, 56, 255), width=P(5))
    if g.get("stove"):
        draw_stove(d, g, f, t)
        return
    # microwave
    x0, y0, x1, y1 = 470, 880, 1050, 1300
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(26), fill=(70, 76, 92, 255), outline=OUT, width=P(6))
    win = (255, 236, 170) if on else (40, 44, 56)
    if flick:
        win = (215, 230, 255)
    d.rectangle([P(x0 + 30), P(y0 + 40), P(x1 - 150), P(y1 - 40)], fill=win + (255,), outline=OUT, width=P(5))
    d.rectangle([P(x1 - 130), P(y0 + 40), P(x1 - 30), P(y1 - 40)], fill=(52, 56, 70, 255), outline=OUT, width=P(4))
    d.rectangle([P(x1 - 120), P(y0 + 60), P(x1 - 40), P(y0 + 120)], fill=(20, 24, 20, 255))
    tm = g.get("timer")
    if tm is not None:
        sec = max(0, int(kv(tm, f, 0)))
        d.text((P(x1 - 80), P(y0 + 90)), f"0:{sec:02d}", font=_font(34), fill=(90, 255, 120, 255), anchor="mm")
    for k in range(3):
        for j in range(2):
            d.ellipse([P(x1 - 112 + j * 42), P(y0 + 150 + k * 50), P(x1 - 82 + j * 42), P(y0 + 180 + k * 50)], fill=(150, 156, 170, 255))
    # plate + leftovers + fork inside the window
    pcx, pcy = (x0 + x1 - 120) / 2, y1 - 110
    d.ellipse([P(pcx - 150), P(pcy - 30), P(pcx + 150), P(pcy + 40)], fill=(250, 250, 252, 255), outline=OUT, width=P(4))
    d.ellipse([P(pcx - 90), P(pcy - 40), P(pcx + 40), P(pcy + 15)], fill=(214, 120, 60, 255), outline=OUT, width=P(3))
    if g.get("fork", True):
        draw_fork(d, pcx - 20, pcy - 5, 0.8, t, spark=sp, fire=kv(g.get("fire"), f, 0.0))
    if sp and flick:   # spark glow on the wall
        d.ellipse([P(x0 - 40), P(y0 - 60), P(x1 - 100), P(y1 + 40)], outline=(200, 220, 255, 120), width=P(10))


def _flames(d, cx, base, w, h, t, seed=0):
    """A clump of cartoon flames centred on cx, standing on y=base."""
    if h <= 4:
        return
    n = max(3, int(w / 60))
    for k in range(n):
        fx = cx - w / 2 + (k + 0.5) * w / n
        hh = h * (0.7 + 0.3 * math.sin(t * 11 + k * 1.9 + seed))
        ww = w / n * 0.75
        d.polygon([(P(fx - ww), P(base)), (P(fx + ww * 0.2 * math.sin(t * 7 + k)), P(base - hh)), (P(fx + ww), P(base))], fill=(255, 120, 30, 235))
        d.polygon([(P(fx - ww * 0.55), P(base)), (P(fx), P(base - hh * 0.6)), (P(fx + ww * 0.55), P(base))], fill=(255, 220, 80, 255))


def draw_stove(d, g, f, t):
    """Cooktop with a frying pan; keys: fire [[f, 0..1]], lid (frac), water (frac: fireball), heat_off (frac)."""
    # range under the counter
    d.rounded_rectangle([P(520), P(1360), P(1000), P(1880)], radius=P(10), fill=(200, 204, 214, 255), outline=OUT, width=P(5))
    d.rounded_rectangle([P(570), P(1430), P(950), P(1700)], radius=P(14), fill=(40, 44, 56, 255), outline=OUT, width=P(5))
    for k in range(4):
        on = not (g.get("heat_off") is not None and f >= g["heat_off"])
        d.ellipse([P(580 + k * 100), P(1385), P(620 + k * 100), P(1425)], fill=(250, 250, 252, 255), outline=OUT, width=P(3))
        d.line([(P(600 + k * 100), P(1405)), (P(600 + k * 100 + (14 if (on or k) else 0)), P(1392 + (0 if (on or k) else 13)))], fill=OUT + (255,), width=P(4))
    on = not (g.get("heat_off") is not None and f >= g["heat_off"])
    if on:
        d.ellipse([P(600), P(1286), P(900), P(1310)], fill=(255, 90, 40, 200))
    # pan
    d.rounded_rectangle([P(890), P(1222), P(1075), P(1244)], radius=P(10), fill=(40, 40, 46, 255), outline=OUT, width=P(4))
    d.polygon([(P(590), P(1210)), (P(910), P(1210)), (P(880), P(1290)), (P(620), P(1290))], fill=(60, 62, 70, 255), outline=OUT)
    d.ellipse([P(600), P(1196), P(900), P(1230)], fill=(196, 150, 50, 255), outline=OUT, width=P(4))
    fire = kv(g.get("fire"), f, 0.0)
    lid = g.get("lid")
    lid_k = 0.0 if lid is None or f < lid else min(1.0, (f - lid) / 0.12)
    if lid_k > 0:
        fire *= max(0.0, 1 - (f - lid) / 0.08) if f > lid + 0.12 else 1.0
    _flames(d, 750, 1212, 300, 330 * fire, t)
    if fire > 0.6:   # smoke
        for k in range(3):
            yy = 800 - ((t * 120 + k * 120) % 360)
            d.ellipse([P(640 + k * 80), P(yy), P(760 + k * 80), P(yy + 110)], fill=(90, 90, 96, 120))
    if lid_k > 0:
        ly = 900 + (1185 - 900) * lid_k
        d.ellipse([P(590), P(ly), P(910), P(ly + 50)], fill=(170, 176, 190, 255), outline=OUT, width=P(5))
        d.rounded_rectangle([P(720), P(ly - 26), P(780), P(ly + 6)], radius=P(10), fill=(40, 40, 46, 255), outline=OUT, width=P(4))
    w = g.get("water")
    if w is not None and f >= w:
        k = min(1.0, (f - w) / 0.25)
        if k < 1 or True:
            r = 120 + 520 * k
            a = int(235 * (1 - max(0, (f - w - 0.45) / 0.4))) if f - w > 0.45 else 235
            a = max(0, a)
            d.ellipse([P(750 - r), P(1150 - r * 1.1), P(750 + r), P(1150 + r * 0.6)], fill=(255, 120, 30, a))
            d.ellipse([P(750 - r * 0.6), P(1150 - r * 0.75), P(750 + r * 0.6), P(1150 + r * 0.4)], fill=(255, 220, 80, a))


def draw_car_water(d, im, g, f, t):
    """Side view of a car sinking in a lake (background half: sky, far water, car interior behind the window)."""
    wy = kv(g.get("water"), f, 1300.0)
    d.rectangle([P(0), P(0), P(W), P(H)], fill=(160, 205, 235, 255))
    d.polygon([(P(0), P(820)), (P(300), P(700)), (P(700), P(760)), (P(W), P(680)), (P(W), P(1000)), (P(0), P(1000))], fill=(90, 150, 90, 255))
    d.rectangle([P(0), P(min(wy, 1000)), P(W), P(H)], fill=(60, 120, 190, 255))
    # interior behind the windows
    d.rectangle([P(260), P(730), P(840), P(905)], fill=(60, 56, 70, 255))


def car_overlay(g, f, t):
    wy = kv(g.get("water"), f, 1300.0)
    lay = Image.new("RGBA", (P(W), P(H)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    body = (210, 60, 60, 255)
    # roof and pillars
    d.rounded_rectangle([P(230), P(680), P(870), P(735)], radius=P(30), fill=body, outline=OUT, width=P(6))
    for x in (230, 530, 840):
        d.rectangle([P(x), P(700), P(x + 30), P(905)], fill=body, outline=OUT, width=P(5))
    # lower body
    d.rounded_rectangle([P(110), P(900), P(990), P(1180)], radius=P(50), fill=body, outline=OUT, width=P(7))
    d.line([(P(540), P(905)), (P(540), P(1170))], fill=OUT + (255,), width=P(5))
    d.rounded_rectangle([P(430), P(960), P(500), P(985)], radius=P(8), fill=(240, 240, 244, 255), outline=OUT, width=P(3))
    for x in (270, 830):
        d.ellipse([P(x - 95), P(1110), P(x + 95), P(1300)], fill=(36, 36, 42, 255), outline=OUT, width=P(6))
        d.ellipse([P(x - 40), P(1165), P(x + 40), P(1245)], fill=(170, 176, 190, 255))
    win = g.get("window_open")
    opened = win is not None and f >= win
    k = 0.0 if not opened else min(1.0, (f - win) / 0.2)
    gy0 = 735 + (905 - 735) * k     # front window glass slides down
    if gy0 < 900:
        d.rectangle([P(560), P(gy0), P(840), P(905)], fill=(190, 225, 245, 90), outline=OUT, width=P(4))
    d.rectangle([P(260), P(735), P(530), P(905)], fill=(190, 225, 245, 90), outline=OUT, width=P(4))
    # water in front
    if wy < H:
        d.rectangle([P(0), P(wy), P(W), P(H)], fill=(50, 110, 185, 245))
        pts = [(P(x), P(wy + 10 * math.sin(x / 50 + t * 4))) for x in range(0, W + 20, 20)]
        d.line(pts, fill=(230, 245, 255, 230), width=P(6))
        if g.get("bubbles"):
            for k2 in range(8):
                bx = 200 + (k2 * 97) % 700
                by = 1600 - ((t * 200 + k2 * 130) % max(60, 1600 - wy))
                d.ellipse([P(bx - 12), P(by - 12), P(bx + 12), P(by + 12)], outline=(230, 245, 255, 220), width=P(4))
    return lay


def overlay(sc, lt, dur):
    """Foreground layer drawn over the characters (None if the diagram has none)."""
    g = sc["diagram"]
    if g["kind"] != "car_water":
        return None
    f = lt / max(0.01, dur)
    lay = car_overlay(g, f, lt)
    small = lay.reduce(S)
    world = Image.new("RGBA", WORLD, (0, 0, 0, 0))
    world.paste(small, ((WORLD[0] - W) // 2, (WORLD[1] - H) // 2))
    return world


def draw_molecules(d, g, f, t):
    """Big close-up of water molecules flipping with the field."""
    wig = kv(g.get("flip"), f, 0.0)          # 0 = still, 1 = flipping fast
    heat = kv(g.get("heat"), f, 0.0)
    d.rounded_rectangle([P(110), P(500), P(970), P(1240)], radius=P(40), fill=(255, 255, 255, 235), outline=OUT, width=P(6))
    for i in range(4):
        for j in range(4):
            x = 230 + i * 205 + (j % 2) * 60
            y = 640 + j * 160
            base = (i * 47 + j * 83) % 360
            ang = base * (1 - wig) + wig * (90 + 70 * math.sin(t * 22 + (i + j) * 0.3))
            if heat:
                x += 10 * heat * math.sin(t * 40 + i * 3 + j)
                y += 10 * heat * math.cos(t * 37 + j * 5 + i)
            _molecule(d, x, y, ang, 1.5, hot=heat)
    if g.get("field"):
        sgn = 1 if math.sin(t * 22) > 0 else -1
        d.text((P(540), P(440)), "+   FIELD FLIPS   -" if sgn > 0 else "-   FIELD FLIPS   +", font=_font(60), fill=(120, 80, 230, 255), anchor="mm")


# ---------------------------------------------------------------- four-stroke engine
ENG = dict(cx=540, cyl_top=520, bore=300, crank_y=1330, r=140, rod=380, head=140)


def draw_engine(d, im, g, f, t):
    cx, top, bore, cy, r, L = ENG["cx"], ENG["cyl_top"], ENG["bore"], ENG["crank_y"], ENG["r"], ENG["rod"]
    ang = kv(g.get("crank"), f, 0.0)
    if g.get("fast"):
        ang = t * 1500
    th = math.radians(ang)
    pin_x, pin_y = cx + r * math.sin(th), cy - r * math.cos(th)
    pis_y = pin_y - math.sqrt(max(1, L * L - (pin_x - cx) ** 2))  # piston pin
    cyc = ang % 720
    stroke = int(cyc // 180)                  # 0 intake, 1 compression, 2 power, 3 exhaust
    head_bot = top + ENG["head"]
    p_top = pis_y - 70
    # block
    d.rounded_rectangle([P(cx - bore / 2 - 90), P(top - 40), P(cx + bore / 2 + 90), P(cy - r - 60)], radius=P(30),
                        fill=(150, 160, 176, 255), outline=OUT, width=P(7))
    d.rectangle([P(cx - bore / 2), P(head_bot), P(cx + bore / 2), P(cy - r - 60)], fill=(60, 66, 80, 255))
    # gas in the chamber
    gas = {0: (120, 190, 255), 1: (90, 150, 245), 2: (255, 150, 50), 3: (150, 150, 160)}[stroke]
    if g.get("fast"):
        gas = (120, 170, 230)
    if stroke == 2 and not g.get("fast"):
        k = (cyc - 360) / 180
        gas = (255, int(120 + 100 * k), int(40 + 120 * k))
    d.rectangle([P(cx - bore / 2), P(head_bot), P(cx + bore / 2), P(p_top)], fill=gas + (255,))
    # ports and valves (intake left, exhaust right)
    iv = math.sin(math.radians((cyc % 720) * 1.0)) if stroke == 0 else 0.0
    ev = math.sin(math.radians((cyc - 540) * 1.0)) if stroke == 3 else 0.0
    for side, open_, col in ((-1, max(0, iv), (120, 190, 255)), (1, max(0, ev), (150, 150, 160))):
        px = cx + side * 80
        d.line([(P(px), P(head_bot - 30)), (P(px + side * 60), P(top - 40)), (P(px + side * 190), P(top - 150))],
               fill=OUT + (255,), width=P(86), joint="curve")
        d.line([(P(px), P(head_bot - 30)), (P(px + side * 60), P(top - 40)), (P(px + side * 190), P(top - 150))],
               fill=(60, 66, 80, 255), width=P(72), joint="curve")
        if open_ > 0.05 and not g.get("fast"):
            for k in range(4):  # moving gas dots
                u = (t * 2 + k / 4) % 1
                if side < 0:
                    x_, y_ = px - 190 + 190 * u, top - 150 + (head_bot - 30 - top + 150) * u
                else:
                    x_, y_ = px + 190 * u, head_bot - 30 - (head_bot - 30 - top + 150) * u
                d.ellipse([P(x_ - 14), P(y_ - 14), P(x_ + 14), P(y_ + 14)], fill=col + (255,))
        vy = head_bot - 10 + 50 * open_
        d.line([(P(px), P(top - 120)), (P(px), P(vy))], fill=(200, 205, 215, 255), width=P(14))
        d.polygon([(P(px - 46), P(vy)), (P(px + 46), P(vy)), (P(px + 26), P(vy - 22)), (P(px - 26), P(vy - 22))],
                  fill=(200, 205, 215, 255), outline=OUT, width=P(3))
    # spark plug
    d.rectangle([P(cx - 22), P(top - 160), P(cx + 22), P(head_bot - 4)], fill=(240, 240, 245, 255), outline=OUT, width=P(4))
    sp = g.get("spark")
    if (sp is not None and f >= sp and f < sp + 0.12) or (g.get("fast") and int(t * 25) % 2 == 0):
        for k in range(8):
            a = math.radians(k * 45 + 10)
            d.line([(P(cx), P(head_bot + 8)), (P(cx + 60 * math.cos(a)), P(head_bot + 8 + 60 * math.sin(a)))],
                   fill=(255, 240, 80, 255), width=P(8))
    # piston, rod, crank
    d.rounded_rectangle([P(cx - bore / 2 + 6), P(p_top), P(cx + bore / 2 - 6), P(pis_y + 50)], radius=P(12),
                        fill=(205, 210, 220, 255), outline=OUT, width=P(6))
    for k in range(3):
        d.line([(P(cx - bore / 2 + 6), P(p_top + 18 + k * 16)), (P(cx + bore / 2 - 6), P(p_top + 18 + k * 16))], fill=OUT + (255,), width=P(3))
    d.line([(P(cx), P(pis_y)), (P(pin_x), P(pin_y))], fill=(120, 126, 140, 255), width=P(46))
    d.line([(P(cx), P(pis_y)), (P(pin_x), P(pin_y))], fill=OUT + (255,), width=P(6))
    d.ellipse([P(cx - r - 70), P(cy - r - 70), P(cx + r + 70), P(cy + r + 70)], fill=(110, 116, 132, 255), outline=OUT, width=P(7))
    d.ellipse([P(cx - 40), P(cy - 40), P(cx + 40), P(cy + 40)], fill=(70, 76, 90, 255), outline=OUT, width=P(5))
    d.ellipse([P(pin_x - 34), P(pin_y - 34), P(pin_x + 34), P(pin_y + 34)], fill=(200, 205, 215, 255), outline=OUT, width=P(5))
    d.ellipse([P(cx - 12), P(pis_y - 12), P(cx + 12), P(pis_y + 12)], fill=OUT + (255,))
    if g.get("strokes"):
        name = ["SUCK", "SQUEEZE", "BANG", "BLOW"][stroke]
        col = [(60, 140, 240), (80, 100, 220), RED, (110, 110, 120)][stroke]
        label(im, name, 540, 1640, col=col, size=84, fill=col)


# ---------------------------------------------------------------- refrigerator (heat pump loop)
def _fridge_path():
    pts = [(880, 1585)]                              # compressor outlet
    y = 1500
    side = 0
    while y > 520:                                   # condenser zigzag on the back
        pts.append((830 if side else 930, y))
        side ^= 1
        y -= 70
    pts += [(880, 470), (760, 450)]                  # over the top to the expansion valve
    cond_end = len(pts)
    y = 490
    side = 0
    while y < 790:                                   # evaporator zigzag inside the freezer
        pts.append((720 if side else 590, y))
        side ^= 1
        y += 50
    evap_end = len(pts)
    pts += [(735, 820), (735, 1590), (840, 1600)]    # back down to the compressor
    return pts, cond_end, evap_end


FR_PTS, FR_COND, FR_EVAP = _fridge_path()


def draw_fridge(d, im, g, f, t):
    pts, ce, ee = FR_PTS, FR_COND, FR_EVAP
    hl = g.get("highlight")  # "valve" | "evap" | "comp" | "cond"
    # cabinet
    d.rounded_rectangle([P(160), P(400), P(780), P(1660)], radius=P(36), fill=(245, 247, 250, 255), outline=OUT, width=P(7))
    d.rectangle([P(200), P(440), P(745), P(850)], fill=(205, 228, 248, 255), outline=OUT, width=P(4))   # freezer
    d.rectangle([P(200), P(880), P(745), P(1620)], fill=(222, 238, 250, 255), outline=OUT, width=P(4))  # fridge
    for yy in (1120, 1370):
        d.line([(P(200), P(yy)), (P(745), P(yy))], fill=(170, 186, 204, 255), width=P(6))
    # food
    food_h = kv(g.get("food_heat"), f, 0.0)
    fc = (int(120 + 135 * food_h), int(200 - 60 * food_h), int(120 - 60 * food_h))
    d.rounded_rectangle([P(260), P(980), P(420), P(1120)], radius=P(16), fill=fc + (255,), outline=OUT, width=P(5))
    d.ellipse([P(470), P(1240), P(640), P(1370)], fill=(250, 140, 60, 255), outline=OUT, width=P(5))
    # compressor
    cpulse = 6 * math.sin(t * 30) if g.get("pump") else 0
    d.rounded_rectangle([P(800 - cpulse), P(1520 - cpulse), P(960 + cpulse), P(1660)], radius=P(30),
                        fill=(60, 66, 80, 255), outline=OUT, width=P(6))
    # pipe loop
    flow = g.get("flow", True)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if i < ce - 1:
            col = (230, 80, 60)
        elif i < ee - 1:
            col = (60, 140, 240)
        else:
            col = (140, 190, 240)
        d.line([(P(a[0]), P(a[1])), (P(b[0]), P(b[1]))], fill=OUT + (255,), width=P(22))
        d.line([(P(a[0]), P(a[1])), (P(b[0]), P(b[1]))], fill=col + (255,), width=P(14))
    # expansion valve (a tiny nozzle)
    d.ellipse([P(745), P(435), P(775), P(465)], fill=(250, 210, 60, 255), outline=OUT, width=P(4))
    # moving refrigerant dots
    if flow:
        segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        tot = sum(segs)
        for k in range(26):
            s_ = ((t * 260 + k * tot / 26) % tot)
            for i, L in enumerate(segs):
                if s_ <= L:
                    a, b = pts[i], pts[i + 1]
                    x_, y_ = a[0] + (b[0] - a[0]) * s_ / L, a[1] + (b[1] - a[1]) * s_ / L
                    hot = i < ce - 1
                    d.ellipse([P(x_ - 8), P(y_ - 8), P(x_ + 8), P(y_ + 8)], fill=((255, 230, 180) if hot else (230, 245, 255)) + (255,))
                    break
                s_ -= L
    # heat arrows
    def arrow(x0, y0, x1, y1, col):
        d.line([(P(x0), P(y0)), (P(x1), P(y1))], fill=col + (255,), width=P(14))
        a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(P(x1 + 26 * math.cos(a)), P(y1 + 26 * math.sin(a))),
                   (P(x1 + 22 * math.cos(a + 2.3)), P(y1 + 22 * math.sin(a + 2.3))),
                   (P(x1 + 22 * math.cos(a - 2.3)), P(y1 + 22 * math.sin(a - 2.3)))], fill=col + (255,))
    if g.get("heat_in"):
        w = (t * 2) % 1
        for k in range(3):
            y0 = 1000 + k * 130
            arrow(430 + 40 * w, y0 - 200 * w, 520 + 40 * w, y0 - 260 - 200 * w, (240, 120, 40))
    if g.get("heat_out"):
        w = (t * 2) % 1
        for k in range(4):
            y0 = 640 + k * 230
            arrow(965 + 25 * w, y0, 1015 + 25 * w, y0, (230, 60, 40))
    if hl:
        spot = {"valve": (760, 450), "evap": (655, 640), "comp": (880, 1590), "cond": (880, 1000)}[hl]
        r = 110 + 8 * math.sin(t * 8)
        d.ellipse([P(spot[0] - r), P(spot[1] - r), P(spot[0] + r), P(spot[1] + r)], outline=(255, 200, 0, 255), width=P(10))


# ---------------------------------------------------------------- zipper
TEETH = (250, 200, 70)


def draw_zipper(d, im, g, f, t):
    sy = kv(g.get("slider"), f, 1000.0)       # slider y: teeth below it are locked
    cx = 540
    open_max = g.get("open_max", 230)
    tape_l, tape_r = (70, 110, 200), (200, 70, 90)
    # tapes (fabric), drawn as polygons that spread above the slider
    def off(y):
        return min(open_max, max(0.0, (sy - y) * 0.42))
    ys = list(range(240, 1800, 20))
    left = [(cx - 40 - off(y), y) for y in ys]
    right = [(cx + 40 + off(y), y) for y in ys]
    d.polygon([(P(x - 300), P(y)) for x, y in left] + [(P(x), P(y)) for x, y in reversed(left)], fill=tape_l + (255,))
    d.polygon([(P(x), P(y)) for x, y in right] + [(P(x + 300), P(y)) for x, y in reversed(right)], fill=tape_r + (255,))
    # teeth
    for i, y in enumerate(range(250, 1800, 64)):
        for side in (-1, 1):
            yy = y + (32 if side > 0 else 0)
            o = off(yy)
            x_in = cx + side * (o - 8)        # inner edge reaches past the centre when locked
            x_out = cx + side * (o + 62)
            x0_, x1_ = sorted((x_in, x_out))
            d.rounded_rectangle([P(x0_), P(yy - 15), P(x1_), P(yy + 15)], radius=P(9), fill=TEETH + (255,), outline=OUT, width=P(4))
            bx = x_in + side * 4
            d.ellipse([P(bx - 9), P(yy - 9), P(bx + 9), P(yy + 9)], fill=(255, 235, 150, 255))
    # slider (a Y-shaped body) with pull tab
    d.polygon([(P(cx - 150), P(sy - 170)), (P(cx + 150), P(sy - 170)), (P(cx + 80), P(sy + 10)), (P(cx - 80), P(sy + 10))],
              fill=(170, 176, 192, 255), outline=OUT, width=P(7))
    d.polygon([(P(cx - 30), P(sy - 170)), (P(cx + 30), P(sy - 170)), (P(cx), P(sy - 70))], fill=(90, 96, 112, 255))  # the wedge
    tab = kv(g.get("tab"), f, 0.0)
    d.rounded_rectangle([P(cx - 40), P(sy - 60), P(cx + 40), P(sy + 150 + tab)], radius=P(30), fill=(140, 146, 162, 255), outline=OUT, width=P(6))
    if g.get("wedge"):
        r = 70 + 6 * math.sin(t * 8)
        d.ellipse([P(cx - r), P(sy - 120 - r), P(cx + r), P(sy - 120 + r)], outline=(255, 200, 0, 255), width=P(9))


def draw_teeth_closeup(d, g, f, t):
    """Side view of three teeth: each bump nests into the hollow of the tooth above it."""
    k = kv(g.get("snap"), f, 0.0)
    d.rounded_rectangle([P(120), P(500), P(960), P(1300)], radius=P(40), fill=(255, 255, 255, 235), outline=OUT, width=P(6))
    k1, k2 = min(1, k * 1.6), max(0, k * 1.6 - 0.6)
    teeth = [(540, 720, (70, 110, 200)),
             (800 - 260 * k1, 1010 - 150 * k1, (200, 70, 90)),
             (280 + 260 * k2, 1160 - 150 * k2, (70, 110, 200))]
    for x, y, tape in reversed(teeth):
        tx = x - 260 if tape[0] < 100 else x + 160
        d.rectangle([P(min(tx, tx + 100)), P(y - 40), P(max(tx, tx + 100)), P(y + 40)], fill=tape + (255,))
        d.rounded_rectangle([P(x - 150), P(y - 60), P(x + 150), P(y + 60)], radius=P(30), fill=TEETH + (255,), outline=OUT, width=P(7))
        d.ellipse([P(x - 42), P(y - 98), P(x + 42), P(y - 30)], fill=TEETH + (255,), outline=OUT, width=P(7))
        d.ellipse([P(x - 40), P(y + 22), P(x + 40), P(y + 58)], fill=(150, 110, 30, 255))


# ---------------------------------------------------------------- elevator safety
def draw_elevator(d, im, g, f, t):
    cy_ = kv(g.get("car"), f, 1100.0)          # car top y
    snapped = g.get("snap") is not None and f >= g["snap"]
    brake = g.get("brake") is not None and f >= g["brake"]
    sx0, sx1 = 170, 910
    # shaft
    d.rectangle([P(sx0), P(250), P(sx1), P(1850)], fill=(70, 76, 92, 255), outline=OUT, width=P(7))
    for x in (250, 640):                          # guide rails for the car
        d.rectangle([P(x - 10), P(250), P(x + 10), P(1850)], fill=(170, 176, 190, 255))
    d.rectangle([P(800), P(250), P(820), P(1850)], fill=(150, 156, 170, 255))  # counterweight rail
    # machine room: sheave (big wheel) + motor
    rot = (1100 - cy_) * 0.9
    sh_x, sh_y, sr = 615, 400, 170
    d.ellipse([P(sh_x - sr), P(sh_y - sr), P(sh_x + sr), P(sh_y + sr)], fill=(150, 156, 170, 255), outline=OUT, width=P(7))
    for k in range(4):
        a = math.radians(rot + k * 90)
        d.line([(P(sh_x), P(sh_y)), (P(sh_x + sr * math.cos(a)), P(sh_y + sr * math.sin(a)))], fill=OUT + (255,), width=P(6))
    # governor wheel
    gv_x = 230
    d.ellipse([P(gv_x - 50), P(280), P(gv_x + 50), P(380)], fill=(230, 180, 60, 255), outline=OUT, width=P(6))
    # counterweight moves opposite to the car
    cw_y = 1650 - (cy_ - 420) * 0.95
    cw_y = max(sh_y + 60, min(1580, cw_y))
    # cables
    if not snapped:
        CAB = (215, 220, 230, 255)
        for k in range(4):
            xx = 432 + k * 9
            d.line([(P(xx), P(sh_y)), (P(xx), P(cy_))], fill=CAB, width=P(5))
            xx = 774 + k * 9
            d.line([(P(xx), P(sh_y)), (P(xx), P(cw_y))], fill=CAB, width=P(5))
        d.arc([P(sh_x - sr - 12), P(sh_y - sr - 12), P(sh_x + sr + 12), P(sh_y + sr + 12)], 180, 360, fill=CAB, width=P(14))
    else:
        k = min(1, (f - g["snap"]) / 0.15)
        for j in range(4):  # snapped cable ends whipping up
            xx = 432 + j * 9
            d.line([(P(xx), P(sh_y)), (P(xx + 30 * math.sin(t * 20 + j)), P(sh_y + 200 - 80 * k))], fill=(215, 220, 230, 255), width=P(5))
    d.ellipse([P(sh_x - sr), P(sh_y - sr), P(sh_x + sr), P(sh_y + sr)], fill=(150, 156, 170, 255), outline=OUT, width=P(7))
    for k in range(4):
        a = math.radians(rot + k * 90)
        d.line([(P(sh_x), P(sh_y)), (P(sh_x + sr * math.cos(a)), P(sh_y + sr * math.sin(a)))], fill=OUT + (255,), width=P(8))
    # governor rope down to the car's safety lever
    d.line([(P(gv_x - 46), P(330)), (P(gv_x - 46), P(1850))], fill=(230, 180, 60, 255), width=P(5))
    d.line([(P(gv_x + 46), P(330)), (P(gv_x + 46), P(cy_ + 40))], fill=(230, 180, 60, 255), width=P(5))
    # counterweight
    d.rectangle([P(720), P(cw_y), P(860), P(cw_y + 260)], fill=(90, 96, 110, 255), outline=OUT, width=P(6))
    for k in range(5):
        d.line([(P(720), P(cw_y + 50 * k + 30)), (P(860), P(cw_y + 50 * k + 30))], fill=OUT + (255,), width=P(3))
    # car
    d.rounded_rectangle([P(260), P(cy_), P(630), P(cy_ + 380)], radius=P(16), fill=(235, 238, 244, 255), outline=OUT, width=P(7))
    d.rectangle([P(300), P(cy_ + 60), P(590), P(cy_ + 360)], fill=(205, 212, 224, 255), outline=OUT, width=P(4))
    d.line([(P(445), P(cy_ + 60)), (P(445), P(cy_ + 360))], fill=OUT + (255,), width=P(4))
    if g.get("people"):
        for px in (360, 520):
            d.ellipse([P(px - 28), P(cy_ + 120), P(px + 28), P(cy_ + 176)], fill=(250, 214, 180, 255), outline=OUT, width=P(4))
            d.rounded_rectangle([P(px - 40), P(cy_ + 180), P(px + 40), P(cy_ + 340)], radius=P(20), fill=(90, 140, 220, 255), outline=OUT, width=P(4))
    # safety brakes (wedges that grab the rails)
    bc = (230, 60, 60) if brake else (120, 126, 140)
    for x, side in ((250, -1), (640, 1)):
        off_ = 0 if brake else 14
        d.polygon([(P(x + side * (12 + off_)), P(cy_ + 300)), (P(x + side * (70 + off_)), P(cy_ + 300)),
                   (P(x + side * (70 + off_)), P(cy_ + 420)), (P(x + side * (12 + off_)), P(cy_ + 380))], fill=bc + (255,), outline=OUT, width=P(5))
        if brake and f < g["brake"] + 0.25:
            for k in range(6):
                a = math.radians(200 + k * 25) if side < 0 else math.radians(-20 - k * 25)
                d.line([(P(x), P(cy_ + 390)), (P(x + 50 * math.cos(a)), P(cy_ + 390 - 50 * math.sin(a)))], fill=(255, 220, 60, 255), width=P(6))


# ---------------------------------------------------------------- inside an elevator (for character scenes)
def draw_lift_inside(d, im, g, f, t):
    floor = kv(g.get("floor"), f, 1.0)
    dark = g.get("red_light", False) and int(t * 4) % 2 == 0
    wall = (120, 70, 60) if dark else (196, 178, 150)
    d.rectangle([P(0), P(0), P(W), P(H)], fill=wall + (255,))
    for x in range(60, W, 240):  # wall panels
        d.rounded_rectangle([P(x), P(600), P(x + 200), P(1500)], radius=P(14), outline=(150, 132, 110, 255), width=P(5))
    d.rectangle([P(0), P(1180), P(W), P(1210)], fill=(200, 200, 210, 255), outline=OUT, width=P(4))   # handrail
    d.rectangle([P(0), P(1560), P(W), P(H)], fill=(110, 90, 80, 255))                                   # floor
    d.line([(P(0), P(1560)), (P(W), P(1560))], fill=OUT + (255,), width=P(6))
    # ceiling light
    d.rectangle([P(240), P(90), P(840), P(150)], fill=((255, 90, 70) if dark else (255, 250, 220)) + (255,), outline=OUT, width=P(5))
    # floor display
    d.rounded_rectangle([P(380), P(440), P(700), P(550)], radius=P(16), fill=(20, 20, 26, 255), outline=OUT, width=P(6))
    arrow = g.get("arrow", "up")
    d.text((P(500), P(495)), str(int(round(floor))), font=_font(80), fill=(255, 80, 60, 255), anchor="mm")
    if arrow == "up":
        d.polygon([(P(620), P(525)), (P(680), P(525)), (P(650), P(465))], fill=(255, 80, 60, 255))
    else:
        d.polygon([(P(620), P(465)), (P(680), P(465)), (P(650), P(525))], fill=(255, 80, 60, 255))
    if g.get("doors") is not None:   # [[f, 0..1]] how far the doors are pried open
        k = kv(g.get("doors"), f, 0.0)
        d.rectangle([P(420), P(620), P(880), P(1560)], fill=(120, 120, 124, 255))      # shaft wall behind
        for yy in range(660, 1560, 90):
            d.line([(P(420), P(yy)), (P(880), P(yy))], fill=(104, 104, 108, 255), width=P(3))
        hw = 230 * (1 - 0.55 * k)
        d.rectangle([P(420), P(620), P(420 + hw), P(1560)], fill=(176, 182, 192, 255), outline=OUT, width=P(5))
        d.rectangle([P(880 - hw), P(620), P(880), P(1560)], fill=(176, 182, 192, 255), outline=OUT, width=P(5))
    # button panel
    d.rounded_rectangle([P(900), P(700), P(1030), P(1150)], radius=P(14), fill=(170, 176, 190, 255), outline=OUT, width=P(5))
    for k in range(6):
        for j in range(2):
            d.ellipse([P(925 + j * 55), P(730 + k * 68), P(965 + j * 55), P(770 + k * 68)], fill=(235, 235, 240, 255), outline=OUT, width=P(3))
