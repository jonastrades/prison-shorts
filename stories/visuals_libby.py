"""Libby Prison visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "010_libby_prison_tunnel.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
GY = 0.276  # ground line (view) on the earth set
SHAFT_IN = [0.24, GY, 0.29, 0.52, [20, 16, 14], 1]
SHAFT_OUT = [0.76, GY, 0.81, 0.52, [20, 16, 14], 1]
BORE = {"x0": 0.265, "y": 0.5, "x1": 0.785, "h": 0.035}


def take(t):
    assert t in full, t
    return t


def C(outfit, x, **k):
    d = {"outfit": outfit, "x": x}
    d.update(k)
    return d


def P(kind, x, y, scale=0.6, at=0.0, **k):
    d = {"kind": kind, "x": x, "y": y, "scale": scale, "at": at, "bob": 0}
    d.update(k)
    return d


def rats(n=4, seed=0):
    out = []
    for i in range(n):
        y = 0.86 + 0.04 * (i % 2)
        a, b = (1.2, -0.2) if (i + seed) % 2 else (-0.2, 1.2)
        st_ = (i * 0.17) % 0.6
        out.append(P("rat", a, y, 0.55, 0.0, flip=(a > b), path=[[0, a, y], [st_, a, y], [min(1, st_ + 0.45), b, y]]))
    return out


UNION = dict(mood="sly", scale=1.0)
scenes = [
    {"say": take("A prison had one place the guards refused to enter: a cellar crawling with rats."), "bg": "cellar",
     "props": rats(5),
     "chars": [C("rebel", 0.13, y=0.3, scale=0.6, mood="worried", pose="hips", facing="right",
                 react=[[0.5, "shock", "wide", "cover"]], alert=[[0.5, 0.75]])],
     "cam": [[0, 1.3, 0.5, 0.75], [0.45, 1.3, 0.5, 0.75], [1, 1.0, 0.5, 0.5]]},
    {"say": take("The prisoners realized that made it the perfect place to dig."), "bg": "cellar",
     "props": rats(3, 1) + [P("chisel", 0.5, 0.42, 0.5, 0.5)],
     "chars": [C("guard", 0.3, **UNION, facing="right"), C("guard", 0.72, **UNION, facing="left",
                                                          react=[[0.4, "happy", "open", "point"]])]},
    {"say": take("In 1864, during the American Civil War, more than a thousand Union officers were held in Libby Prison, a former warehouse in Virginia."),
     "bg": "warehouse", "stamp": "1864", "stamp_at": 0.05,
     "chars": [C("rebel", 0.82, mood="neutral", facing="left", scale=0.9)],
     "cam": [[0, 1.0, 0.5, 0.45], [1, 1.15, 0.5, 0.35]]},
    {"say": take("Beneath it was a cellar they called “Rat Hell.”"), "bg": "cellar",
     "props": rats(6, 1), "stamp": "RAT HELL", "stamp_at": 0.4},
    {"say": take("The guards kept their distance."), "bg": "cellar",
     "props": rats(3),
     "chars": [C("rebel", 0.13, y=0.3, scale=0.6, mood="worried", pose="cover", facing="right",
                 path=[[0, 0.13, 0.3], [0.6, 0.13, 0.3], [1, -0.2, 0.3]])]},
    {"say": take("Working in darkness, prisoners dug a tunnel with a chisel"), "bg": "earth",
     "bore": dict(BORE, until=0.95), "front": [SHAFT_IN],
     "props": [P("chisel", 0.5, 0.7, 0.6, 0.2)],
     "chars": [C("guard", 0.3, scale=0.3, y=0.53, mood="angry", dig=True, follow_bore=True)]},
    {"say": take("and carried away dirt using old spittoons."), "bg": "cellar",
     "props": [P("spittoon", 0.6, 0.72, 0.5, 0.0, path=[[0, 0.9, 0.72], [1, 0.35, 0.72]])],
     "chars": [C("guard", 0.6, **UNION, pose="hold", facing="left", path=[[0, 0.95], [1, 0.4]])]},
    {"say": take("After seventeen days, their tunnel reached beyond the prison walls."), "bg": "earth",
     "bore": dict(BORE, until=0.0), "front": [SHAFT_IN, SHAFT_OUT],
     "props": [P("calendar", 0.5, 0.68, 0.7, 0.0, text_keys=[[0, "DAY 1"], [0.2, "DAY 5"], [0.4, "DAY 9"], [0.6, "DAY 13"], [0.8, "DAY 17"]])],
     "stamp": "17 DAYS", "stamp_at": 0.85},
    {"say": take("That night, 109 prisoners crawled through the passage."), "bg": "earth",
     "bore": dict(BORE, until=0.0), "front": [SHAFT_IN, SHAFT_OUT],
     "chars": [C("guard", 0.84 + 0.05 * i, y=GY, scale=0.28, silhouette=True, show_at=0.1 + 0.15 * i,
                 path=[[0, 0.785, GY], [0.1 + 0.15 * i, 0.785, GY], [0.3 + 0.15 * i, 0.93 - 0.03 * i, GY]]) for i in range(5)],
     "cam": [[0, 1.0, 0.5, 0.5], [0.3, 1.0, 0.5, 0.5], [1, 1.7, 0.8, 0.3]],
     "stamp": "109 OUT", "stamp_at": 0.6},
    {"say": take("Forty-eight were later caught, but fifty-nine reached Union lines."), "bg": "desk",
     "props": [P("map", 0.5, 0.45, 1.5)],
     "stamp": "59 FREE", "stamp_at": 0.6},
    {"say": take("The place the guards hated most had become the prisoners’ way out."), "bg": "cellar",
     "props": rats(4) + [P("hole", 0.62, 0.8, 0.7)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.5, 0.62, 0.75]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
