"""Dresden Green Vault visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "024_dresden_green_vault.json"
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


CASE = [P("display", 0.5, 0.52, 1.2), P("jewels", 0.5, 0.4, 0.7, layer="front")]
scenes = [
    {"say": take("A museum held jewels worth more than a hundred million euros."), "bg": "museum_empty",
     "props": [dict(p) for p in CASE], "stamp": "€100 MILLION+", "stamp_at": 0.55,
     "cam": [[0, 1.6, 0.5, 0.42], [1, 1.1, 0.5, 0.48]]},
    {"say": take("One morning, thieves made the streetlights go dark and smashed their way inside."), "bg": "museum_ext_night",
     "dim": 0.3, "flash": [0.75],
     "chars": [C("thief", 0.3, silhouette=True, path=[[0, -0.2], [0.7, 0.3]])]},
    {"say": take("The Green Vault museum in Dresden, Germany, displayed centuries-old treasures covered in diamonds."), "bg": "museum_empty",
     "props": [P("display", 0.3, 0.55, 0.9), P("jewels", 0.3, 0.47, 0.35, layer="front"),
               P("display", 0.72, 0.55, 0.9), P("crown", 0.72, 0.47, 0.3, layer="front")]},
    {"say": take("Before dawn in 2019, thieves set fire to an electrical box nearby, cutting power to streetlights in the area."),
     "bg": "museum_ext_night", "stamp": "2019", "stamp_at": 0.0, "dim": 0.6,
     "props": [P("fire", 0.85, 0.74, 0.5, 0.25, layer="front", wobble=5)]},
    {"say": take("They climbed through a window, used an axe to smash a display case, and grabbed diamond-covered royal jewelry."),
     "bg": "museum_empty",
     "props": [P("display", 0.5, 0.55, 1.1), P("jewels", 0.5, 0.46, 0.4, 0.0, layer="front", path=[[0, 0.5, 0.46], [0.65, 0.5, 0.46], [0.9, 0.2, 0.5]]),
               P("axe", 0.72, 0.4, 0.5, 0.3, layer="front", rot_keys=[[0.3, 30], [0.45, -30]], path=[[0.3, 0.72, 0.38], [0.45, 0.62, 0.45]])],
     "chars": [C("thief", 0.15, silhouette=True, pose="hold")], "flash": [0.45]},
    {"say": take("In just minutes, they were gone."), "bg": "museum_ext_night", "dim": 0.0,
     "props": [P("time", 0.5, 0.3, 0.6, 0.0, text_keys=[[0, "5:00"], [0.5, "5:06"]])],
     "chars": [C("thief", 0.4, silhouette=True, path=[[0, 0.4], [1, 1.3]]), C("thief", 0.25, silhouette=True, path=[[0, 0.25], [1, 1.2]])]},
    {"say": take("Several members of a crime family were later caught."), "bg": "office",
     "props": [P("board", 0.5, 0.42, 1.3)], "stamp": "CAUGHT", "stamp_at": 0.5},
    {"say": take("Much of the jewelry was returned, although some pieces remained missing."), "bg": "museum_empty",
     "props": [P("display", 0.3, 0.55, 0.9), P("jewels", 0.3, 0.47, 0.35, 0.2, layer="front"),
               P("display", 0.72, 0.55, 0.9), P("question", 0.72, 0.45, 0.3, 0.6, layer="front")]},
    {"say": take("A few minutes in a darkened museum had become one of Germany’s most spectacular jewel thefts."), "bg": "museum_ext_night",
     "dim": 0.5, "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.5, 0.45]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
