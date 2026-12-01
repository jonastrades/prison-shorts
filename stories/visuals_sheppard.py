"""Jack Sheppard visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "014_jack_sheppard_newgate.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
JS = dict(hair="curly", hair_color=[90, 60, 35], skin=0)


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


CHAIN = P("chain", 0.58, 0.83, 1.1, layer="front")
ROUTE = [[0, 0.25, 0.9], [0.12, 0.47, 0.9], [0.35, 0.47, 0.545], [0.5, 0.8, 0.545], [0.62, 0.8, 0.366],
         [0.78, 0.55, 0.366], [0.92, 0.55, 0.19], [1, 0.7, 0.19]]
DOORS = [(0.47, 0.72, 0.2), (0.47, 0.6, 0.3), (0.65, 0.545, 0.42), (0.8, 0.45, 0.56), (0.66, 0.366, 0.7), (0.55, 0.27, 0.85)]
crowd = [C("civilian", 0.08 + 0.12 * (i % 8), y=0.86 + 0.06 * (i // 8), scale=0.35, silhouette=True)
         for i in range(16)]
scenes = [
    {"say": take("Prison guards chained a repeat escapee to the floor."), "bg": "cell",
     "props": [dict(CHAIN)],
     "chars": [C("civilian", 0.4, **JS, mood="angry", pose="hips")],
     "cam": [[0, 1.7, 0.6, 0.8], [0.5, 1.7, 0.6, 0.8], [1, 1.0, 0.5, 0.5]]},
    {"say": take("Somehow, that still wasn’t enough to keep him locked up."), "bg": "cell",
     "props": [dict(CHAIN), P("question", 0.5, 0.3, 0.4, 0.3)], "stamp": "GONE", "stamp_at": 0.55},
    {"say": take("In 1724, a young English thief named Jack Sheppard had already escaped from jail three times."),
     "bg": "cell_block", "stamp": "1724", "stamp_at": 0.0,
     "props": [P("lock_open", 0.25 + 0.25 * i, 0.4, 0.35, 0.45 + 0.15 * i) for i in range(3)],
     "chars": [C("civilian", 0.5, **JS, mood="sly", pose="hips", y=0.9)]},
    {"say": take("When he was caught again, Newgate Prison decided to take no chances."), "bg": "cell_block",
     "chars": [C("civilian", 0.5, **JS, mood="worried"), C("guard", 0.2, mood="angry", facing="right"),
               C("guard", 0.8, mood="angry", facing="left")]},
    {"say": take("They chained him to the floor."), "bg": "cell",
     "props": [dict(CHAIN)], "chars": [C("civilian", 0.45, **JS, mood="angry")],
     "stamp": "CHAINED", "stamp_at": 0.4, "shake": True},
    {"say": take("But Sheppard picked the locks on his restraints with a small nail."), "bg": "cell",
     "props": [dict(CHAIN), P("nail", 0.62, 0.6, 0.4, 0.2, layer="front", wobble=15)],
     "chars": [C("civilian", 0.4, **JS, mood="sly", pose="hold", react=[[0.7, "happy", "open", "up"]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.4, 0.58, 0.68]]},
    {"say": take("Then he climbed up the chimney, broke through six locked doors, and reached the roof."), "bg": "newgate_cut",
     "props": [P("lock_open", x, y - 0.05, 0.24, t) for x, y, t in DOORS],
     "chars": [C("civilian", 0.25, y=0.9, scale=0.24, silhouette=True, path=ROUTE)]},
    {"say": take("From there, he climbed down using a blanket."), "bg": "newgate_cut",
     "props": [P("blanket", 0.94, 0.42, 0.95, 0.0)],
     "chars": [C("civilian", 0.94, y=0.19, scale=0.24, silhouette=True, pose="up",
                 path=[[0, 0.7, 0.19], [0.2, 0.94, 0.19], [1, 0.94, 0.66]])],
     "cam": [[0, 1.15, 0.68, 0.35], [1, 1.15, 0.68, 0.5]]},
    {"say": take("He was free again, though not for long."), "bg": "street_night",
     "chars": [C("civilian", 0.2, **JS, mood="happy", path=[[0, -0.2], [0.6, 0.5], [1, 0.6]],
                 react=[[0.7, "worried", "open", "down"]])]},
    {"say": take("Two weeks later he was caught drunk."), "bg": "street_night",
     "props": [P("calendar", 0.25, 0.25, 0.5, 0.0, text_keys=[[0, "WEEK 1"], [0.3, "WEEK 2"]]), P("mug", 0.62, 0.55, 0.4, 0.35, wobble=12)],
     "chars": [C("civilian", 0.45, **JS, mood="happy", eyes="closed", path=[[0, 0.42], [0.25, 0.48], [0.5, 0.42], [0.75, 0.48]]),
               C("guard", 0.85, mood="sly", facing="left", show_at=0.6)],
     "stamp": "CAUGHT", "stamp_at": 0.75},
    {"say": take("When he was later hanged, a huge crowd gathered to watch."), "bg": "yard",
     "chars": crowd, "cam": [[0, 1.0, 0.5, 0.5], [1, 1.1, 0.5, 0.6]]},
    {"say": take("Chaining him to the floor had only made his escape more extraordinary."), "bg": "cell",
     "props": [dict(CHAIN)], "cam": [[0, 1.0, 0.5, 0.5], [1, 1.7, 0.6, 0.78]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
