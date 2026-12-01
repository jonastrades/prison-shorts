"""Brink's-Mat visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "019_brinks_mat_gold.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)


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


GOLD = [P("goldbar", 0.2 + 0.3 * (i % 3), 0.58 + 0.15 * (i // 3), 0.65, 0.0, layer="front") for i in range(6)]


def thieves(react_at=None, **k):
    out = []
    for x, f in ((0.15, "right"), (0.85, "left")):
        c = C("thief", x, mood="sly", facing=f, **k)
        if react_at is not None:
            c["react"] = [[react_at, "shock", "wide", "up"]]
            c["freeze"] = [[react_at, 1.0]]
        out.append(c)
    return out


scenes = [
    {"say": take("A gang broke into a warehouse expecting to steal cash."), "bg": "warehouse_night",
     "chars": [C("thief", 0.3, silhouette=True, y=0.9, path=[[0, -0.1], [1, 0.4]]), C("thief", 0.15, silhouette=True, y=0.9, path=[[0, -0.3], [1, 0.22]])],
     "props": [P("money", 0.7, 0.3, 0.5, 0.3, wobble=8)]},
    {"say": take("Instead, they discovered something far heavier, and far more valuable."), "bg": "vault",
     "props": [dict(g, at=0.25 + 0.05 * i) for i, g in enumerate(GOLD)], "chars": thieves(0.25), "flash": [0.25]},
    {"say": take("In 1983, near Heathrow Airport in London, a security guard secretly helped robbers get inside a warehouse."),
     "bg": "warehouse_night", "stamp": "1983", "stamp_at": 0.0,
     "props": [P("key", 0.5, 0.62, 0.35, 0.35, layer="front")],
     "chars": [C("guard", 0.5, mood="sly", y=0.9, pose="hold"), C("thief", 0.8, silhouette=True, y=0.9, facing="left", show_at=0.55),
               C("thief", 0.92, silhouette=True, y=0.9, facing="left", show_at=0.65)]},
    {"say": take("They expected a few million pounds in banknotes."), "bg": "vault",
     "props": [P("money", 0.5, 0.3, 0.8, 0.1, wobble=8)], "chars": thieves()},
    {"say": take("But when they reached the vault, they found hardly any cash."), "bg": "vault",
     "props": [P("money", 0.5, 0.6, 0.25, 0.0)], "chars": thieves(0.4), "stamp": "NO CASH?", "stamp_at": 0.55},
    {"say": take("There were thousands of gold bars instead: about three tons of gold, worth twenty-six million pounds."), "bg": "vault",
     "props": [dict(g, at=0.05 * i) for i, g in enumerate(GOLD)], "stamp": "3 TONS OF GOLD", "stamp_at": 0.55},
    {"say": take("So they loaded the bars into a van."), "bg": "street_night",
     "props": [P("lorry", 0.5, 0.74, 1.4, 0.0, rot_keys=[[0, 0], [0.7, 4]], path=[[0, 0.5, 0.74], [0.7, 0.5, 0.77]]),
               P("goldbar", 0.2, 0.7, 0.4, 0.0, path=[[0, 0.15, 0.72], [0.35, 0.45, 0.6]])],
     "chars": [C("thief", 0.12, mood="worried", pose="hold")]},
    {"say": take("Much of the gold was never recovered."), "bg": "black",
     "props": [P("goldbar", 0.5, 0.45, 1.0, 0.0, path=[[0, 0.5, 0.45], [0.4, 0.5, 0.45], [1, 0.5, 1.4]])],
     "stamp": "NEVER FOUND", "stamp_at": 0.5},
    {"say": take("Investigators believed some had been melted down and sold, meaning pieces of the stolen gold may eventually have ended up in ordinary jewelry."),
     "bg": "desk",
     "props": [P("goldbar", 0.3, 0.5, 0.7, 0.0), P("ring", 0.65, 0.4, 0.6, 0.45), P("ring", 0.78, 0.62, 0.5, 0.6),
               P("ring", 0.5, 0.7, 0.45, 0.75)]},
    {"say": take("The thieves came for cash and left with an entirely different kind of fortune."), "bg": "desk",
     "props": [P("ring", 0.5, 0.48, 0.9), P("question", 0.5, 0.2, 0.4, 0.5)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.5, 0.45]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
