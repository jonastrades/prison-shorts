"""Ronnie Biggs visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "020_ronnie_biggs_escape.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
RB = dict(hair="short", hair_color=[110, 80, 50], skin=0)
OLD = dict(hair="short", hair_color=[215, 215, 220], skin=0)
WALL_TOP = 0.39
GROUND = 0.836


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


def ladder(drop=0.0, until=0.25):
    y = (WALL_TOP + GROUND) / 2
    return P("ladder_rope", 0.55, y, 1.75, 0.0, path=[[0, 0.55, -0.4], [drop, 0.55, -0.4], [until, 0.55, y]])


scenes = [
    {"say": take("A train robber climbed over a prison wall on a rope ladder."), "bg": "yard",
     "props": [ladder(0.0, 0.25)],
     "chars": [C("prisoner", 0.55, silhouette=True, pose="up", scale=0.8,
                 path=[[0, 0.55, GROUND], [0.3, 0.55, GROUND], [0.85, 0.55, WALL_TOP], [1, 0.75, WALL_TOP]])]},
    {"say": take("He stayed out of British custody for thirty-six years."), "bg": "office",
     "props": [P("calendar", 0.5, 0.4, 1.0, 0.0, text_keys=[[0, "1965"], [0.15, "1975"], [0.3, "1985"], [0.45, "1995"], [0.6, "2001"]])],
     "stamp": "36 YEARS", "stamp_at": 0.7},
    {"say": take("Ronnie Biggs helped rob a mail train in England in 1963."), "bg": "woods_night",
     "props": [P("train", 0.5, 0.74, 1.4, 0.0, rattle=True, path=[[0, 1.3, 0.74], [0.6, 0.5, 0.74]])],
     "chars": [C("thief", 0.15, **RB, mood="sly", facing="right", show_at=0.55)],
     "stamp": "1963", "stamp_at": 0.05},
    {"say": take("He was caught and sentenced to thirty years in prison."), "bg": "cell",
     "chars": [C("prisoner", 0.5, **RB, mood="worried")], "stamp": "30 YEARS", "stamp_at": 0.45},
    {"say": take("But during exercise time the following year, friends threw a rope ladder over the wall."), "bg": "yard",
     "props": [ladder(0.5, 0.75)],
     "chars": [C("prisoner", 0.2, **RB, mood="sly", path=[[0, 0.1], [0.5, 0.35]]),
               C("prisoner", 0.85, mood="neutral", facing="left", path=[[0, 0.95], [0.5, 0.8]])]},
    {"say": take("Biggs climbed it and disappeared."), "bg": "yard",
     "props": [ladder(0.0, 0.0)],
     "chars": [C("prisoner", 0.55, **RB, mood="happy", pose="up", scale=0.8,
                 path=[[0, 0.55, GROUND], [0.75, 0.55, WALL_TOP], [1, 0.9, WALL_TOP]])]},
    {"say": take("He changed his appearance with plastic surgery"), "bg": "hospital",
     "chars": [C("suit", 0.6, hair="curly", hair_color=[60, 45, 30], mood="sly", path=[[0, 1.3], [0.5, 1.3], [0.8, 0.6]]),
               C("suit", 0.6, **RB, mood="neutral", path=[[0, 0.6], [0.45, 0.6], [0.7, -0.3]])]},
    {"say": take("and eventually moved to Brazil."), "bg": "desk",
     "props": [P("map", 0.5, 0.45, 1.5), P("plane", 0.3, 0.6, 0.35, 0.1, layer="front", path=[[0.1, 0.2, 0.65], [0.9, 0.78, 0.25]])],
     "stamp": "BRAZIL", "stamp_at": 0.7},
    {"say": take("British authorities wanted him returned, but Brazil wouldn’t extradite him, partly because he had a Brazilian son."),
     "bg": "office",
     "props": [P("chart", 0.4, 0.42, 0.9, 0.0, text_keys=[[0, "RETURN"]])],
     "chars": [C("suit", 0.78, hair="curly", hair_color=[60, 45, 30], mood="happy", facing="left"),
               C("civilian", 0.92, scale=0.6, mood="happy", facing="left", show_at=0.7)],
     "stamp": "DENIED", "stamp_at": 0.5},
    {"say": take("Then, in 2001, Biggs made a surprising decision."), "bg": "office",
     "props": [P("question", 0.5, 0.2, 0.4, 0.4)],
     "chars": [C("suit", 0.5, **OLD, mood="worried")], "stamp": "2001", "stamp_at": 0.05},
    {"say": take("Old and unwell, he flew back to England voluntarily."), "bg": "sky_night",
     "props": [P("plane", 0.5, 0.45, 1.4, 0.0, path=[[0, 1.2, 0.45], [1, -0.2, 0.5]])]},
    {"say": take("Police arrested him as soon as he landed."), "bg": "airport_night",
     "props": [P("handcuffs", 0.5, 0.25, 0.6, 0.5)],
     "chars": [C("suit", 0.45, **OLD, mood="worried", path=[[0, 0.1], [0.4, 0.45]]),
               C("police", 0.75, mood="angry", facing="left"), C("police", 0.92, mood="sly", facing="left")]},
    {"say": take("After decades avoiding capture, he finally came home by choice."), "bg": "airport_night",
     "chars": [C("suit", 0.5, **OLD, mood="happy", eyes="closed")],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.4, 0.5, 0.4]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
