"""Escobar La Catedral visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "022_escobar_la_catedral.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
PE = dict(hair="curly", hair_color=[30, 25, 22], skin=1)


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


scenes = [
    {"say": take("A drug lord agreed to go to prison, but only after the government let him build it himself."), "bg": "compound",
     "props": [P("ball", 0.3, 0.68, 0.2, 0.0, path=[[0, 0.2, 0.7], [0.5, 0.7, 0.64], [1, 0.3, 0.7]])],
     "chars": [C("civilian", 0.55, **PE, mood="sly", pose="hips")],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.15, 0.45, 0.42]]},
    {"say": take("You can probably guess how that went."), "bg": "compound",
     "props": [P("question", 0.5, 0.2, 0.4, 0.1)], "chars": [C("civilian", 0.55, **PE, mood="happy", pose="up")]},
    {"say": take("In 1991, Pablo Escobar was Colombia’s most wanted man."), "bg": "office",
     "chars": [C("civilian", 0.5, **PE, mood="angry", pose="hips")], "stamp": "MOST WANTED", "stamp_at": 0.4},
    {"say": take("He negotiated his surrender on the condition that he could build the prison where he would be held."), "bg": "desk",
     "props": [P("chart", 0.3, 0.45, 0.8, 0.0, text_keys=[[0, "SURRENDER"]]), P("chart", 0.7, 0.45, 0.8, 0.4, text_keys=[[0, "HIS PRISON"]])],
     "stamp": "DEAL", "stamp_at": 0.75},
    {"say": take("Inside, he had a bar, a soccer field, and guards he had chosen."), "bg": "compound",
     "props": [P("mug", 0.2, 0.62, 0.35, 0.1, layer="front"), P("ball", 0.5, 0.7, 0.25, 0.35, layer="front")],
     "chars": [C("guard", 0.78, mood="happy", facing="left", show_at=0.65), C("guard", 0.92, mood="happy", facing="left", show_at=0.72)]},
    {"say": take("He even continued operating his drug business."), "bg": "compound",
     "props": [P("phone", 0.68, 0.55, 0.4, 0.1, layer="front")],
     "chars": [C("civilian", 0.45, **PE, mood="sly", pose="hold", mouth="open")]},
    {"say": take("Eventually, the government decided he needed to be moved to a real prison."), "bg": "office",
     "props": [P("chart", 0.35, 0.42, 0.9, 0.0, text_keys=[[0, "TRANSFER"]])],
     "chars": [C("suit", 0.75, mood="angry", facing="left", pose="point")], "stamp": "MOVE HIM", "stamp_at": 0.6},
    {"say": take("When soldiers arrived, Escobar slipped out through the fence and vanished."), "bg": "compound",
     "chars": [C("soldier", 0.1, mood="angry", path=[[0, -0.3], [0.6, 0.25]]), C("soldier", 0.0, mood="angry", path=[[0, -0.5], [0.6, 0.08]]),
               C("civilian", 0.7, **PE, silhouette=True, path=[[0, 0.7], [0.3, 0.7], [0.9, 1.3]])],
     "stamp": "GONE", "stamp_at": 0.8},
    {"say": take("About a year and a half later, police found him, and he was shot dead on a rooftop."), "bg": "roof",
     "props": [P("calendar", 0.5, 0.25, 0.5, 0.0, text_keys=[[0, "JUL 1992"], [0.3, "1993"], [0.55, "DEC 1993"]])],
     "chars": [C("police", 0.25, silhouette=True, show_at=0.5), C("police", 0.75, silhouette=True, facing="left", show_at=0.6)]},
    {"say": take("The prison built to hold him had been one he controlled all along."), "bg": "compound",
     "props": [P("newspaper", 0.5, 0.62, 0.8, 0.35, layer="front")],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.5, 0.45]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
