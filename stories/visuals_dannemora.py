"""Dannemora visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "011_dannemora_2015.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
GY = 0.276
SHAFT_IN = [0.18, GY - 0.08, 0.22, 0.47, [20, 16, 14], 1]
SHAFT_OUT = [0.58, GY, 0.62, 0.47, [20, 16, 14], 1]
BORE = {"x0": 0.2, "y": 0.45, "x1": 0.6, "h": 0.03}
BED = P_BED = (0.16, 0.7)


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


def walkers(a, b, **k):
    return [C("prisoner", a, silhouette=True, scale=0.8, path=[[0, a], [1, b]], **k),
            C("prisoner", a - 0.15, silhouette=True, scale=0.8, path=[[0, a - 0.15], [1, b - 0.15]], **k)]


scenes = [
    {"say": take("Two convicted killers escaped from a New York prison"), "bg": "cell",
     "props": [P("dummy_head", 0.16, 0.66, 0.5)], "stamp": "ESCAPED", "stamp_at": 0.45,
     "cam": [[0, 1.5, 0.2, 0.66], [1, 1.0, 0.5, 0.5]]},
    {"say": take("using tools smuggled inside hamburger meat."), "bg": "desk",
     "props": [P("hacksaw", 0.5, 0.48, 0.9, 0.0, path=[[0, 0.5, 0.48], [0.4, 0.5, 0.48], [0.8, 0.5, 0.3]]),
               P("meat", 0.5, 0.5, 1.4, 0.0, layer="front", wobble=3)],
     "cam": [[0, 1.4, 0.5, 0.5], [1, 1.0, 0.5, 0.45]]},
    {"say": take("But the moment they got outside, their plan fell apart."), "bg": "woods_night",
     "props": [P("question", 0.5, 0.3, 0.4, 0.4)],
     "chars": walkers(0.6, 0.6, mood="worried")},
    {"say": take("A prison employee had grown close to the inmates and agreed to help them."), "bg": "cell_block",
     "chars": [C("civilian", 0.72, hair="long", hair_color=[150, 110, 60], mood="happy", facing="left",
                 react=[[0.6, "sly", "open", "point"]]),
               C("prisoner", 0.3, mood="sly", facing="right"), C("prisoner", 0.12, mood="sly", facing="right")]},
    {"say": take("Hacksaw blades and drill bits were hidden inside frozen meat and passed into the prison."), "bg": "desk",
     "props": [P("hacksaw", 0.5, 0.42, 0.8, 0.15, path=[[0, 0.5, 0.3], [0.35, 0.5, 0.48]]),
               P("meat", 0.5, 0.5, 1.2, 0.0, layer="front", path=[[0, 0.5, 0.5], [0.55, 0.5, 0.5], [1, 1.4, 0.5]])]},
    {"say": take("At night, the men cut through the backs of their cells and moved through utility spaces until they reached the outside."),
     "bg": "earth", "bore": dict(BORE, until=0.85), "front": [SHAFT_IN],
     "chars": [C("prisoner", 0.2, scale=0.25, y=0.475, silhouette=True, follow_bore=True)],
     "cam": [[0, 1.2, 0.35, 0.4], [1, 1.2, 0.5, 0.4]]},
    {"say": take("They stuffed their beds with clothing to make it look as though they were still asleep."), "bg": "cell",
     "props": [P("dummy_head", 0.16, 0.66, 0.5)],
     "chars": [C("guard", 0.6, mood="neutral", facing="left", path=[[0, 1.2], [0.5, 0.6], [0.65, 0.6], [1, -0.2]],
                 react=[[0.45, "sly", "closed", "down"]])]},
    {"say": take("But the employee who’d promised to collect them never arrived."), "bg": "woods_night",
     "props": [P("question", 0.5, 0.62, 0.35, 0.5)],
     "chars": [C("prisoner", 0.22, mood="worried", facing="right", scale=0.9),
               C("prisoner", 0.82, mood="angry", facing="left", scale=0.9, react=[[0.6, "worried", "open", "hips"]])]},
    {"say": take("Suddenly, they were on foot in the woods, with no getaway car."), "bg": "woods_night",
     "stamp": "NO CAR", "stamp_at": 0.6,
     "chars": walkers(0.9, 0.2, mood="worried", pose="down", facing="left")},
    {"say": take("After three weeks, police shot and killed one escapee."), "bg": "woods_night",
     "props": [P("calendar", 0.5, 0.3, 0.7, 0.0, text_keys=[[0, "JUN 6"], [0.2, "JUN 13"], [0.4, "JUN 20"], [0.6, "JUN 26"]]),
               P("police_car", 0.5, 0.78, 0.6, 0.6, rattle=True)],
     "alarm": [0.7, 1.0]},
    {"say": take("Two days later, officers shot and captured the other."), "bg": "woods_night",
     "props": [P("police_car", 0.28, 0.82, 0.9, rattle=True), P("police_car", 0.74, 0.86, 0.9, 0.2, rattle=True)],
     "stamp": "CAPTURED", "stamp_at": 0.55, "alarm": [0.0, 1.0]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
