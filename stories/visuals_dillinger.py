"""Dillinger visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "007_dillinger_wooden_gun.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
JD = dict(hair="short", hair_color=[45, 35, 28], skin=0)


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
    {"say": take("A notorious bank robber walked out of a supposedly escape-proof jail with a gun."), "bg": "cell_block",
     "props": [P("pistol", 0.5, 0.36, 1.3, wobble=4)],
     "chars": [C("suit", 0.5, **JD, silhouette=True, pose="point", path=[[0, 0.2], [1, 0.75]])],
     "alarm": [0.0, 1.0],
     "cam": [[0, 1.7, 0.5, 0.36], [0.45, 1.7, 0.5, 0.36], [1, 1.0, 0.5, 0.5]]},
    {"say": take("There was just one problem with the gun: it wasn’t real."), "bg": "black",
     "props": [P("pistol", 0.5, 0.45, 1.5, 0.0, rot_keys=[[0, 0], [0.4, 25]], path=[[0, 0.5, 0.45], [1, 0.5, 0.45]]),
               P("pistol_wood", 0.5, 0.45, 1.5, 0.45, wobble=6)],
     "stamp": "FAKE", "stamp_at": 0.7},
    {"say": take("In 1934, John Dillinger was locked in a small-town Indiana jail."), "bg": "cell",
     "chars": [C("striped", 0.55, **JD, mood="sly", pose="hips")],
     "stamp": "1934", "stamp_at": 0.1},
    {"say": take("He later said he’d carved a pistol from wood and darkened it with shoe polish."), "bg": "cell",
     "props": [P("wood", 0.7, 0.45, 0.7, 0.05, layer="front"), P("pistol_wood", 0.7, 0.45, 0.7, 0.35, layer="front"),
               P("polish", 0.66, 0.6, 0.45, 0.6, layer="front"), P("pistol", 0.7, 0.45, 0.7, 0.8, layer="front")],
     "chars": [C("striped", 0.22, **JD, mood="sly", pose="hold", react=[[0.82, "happy", "open", "point"]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.25, 0.6, 0.5]]},
    {"say": take("When he pointed it at a guard, the guard believed it was genuine."), "bg": "cell_block",
     "props": [P("pistol", 0.42, 0.5, 0.45)],
     "chars": [C("striped", 0.25, **JD, mood="angry", pose="point", facing="right"),
               C("guard", 0.78, mood="shock", eyes="wide", pose="up", facing="left", freeze=[[0.3, 1.0]],
                 react=[[0, "neutral", "open", "down"], [0.25, "shock", "wide", "up"]], alert=[[0.25, 0.55]])]},
    {"say": take("Dillinger forced the guards into cells,"), "bg": "cell_block",
     "chars": [C("guard", 0.6, mood="worried", pose="up", path=[[0, 0.6], [1, 1.3]]),
               C("guard", 0.8, mood="worried", pose="up", path=[[0, 0.8], [1, 1.5]]),
               C("striped", 0.25, **JD, mood="sly", pose="point", path=[[0, 0.2], [1, 0.45]])],
     "stamp": "LOCKED IN", "stamp_at": 0.75},
    {"say": take("took two real machine guns,"), "bg": "corridor",
     "props": [P("rifle", 0.3, 0.35, 0.9, 0.1, layer="front"), P("rifle", 0.7, 0.55, 0.9, 0.35, layer="front")],
     "chars": [C("striped", 0.5, **JD, mood="sly", pose="hips")]},
    {"say": take("and headed for the exit."), "bg": "corridor",
     "props": [P("key", 0.85, 0.35, 0.4, 0.0, path=[[0, 0.85, 0.35], [0.3, 0.85, 0.35], [0.6, 0.55, 0.5]])],
     "chars": [C("striped", 0.3, **JD, mood="happy", pose="hold", path=[[0, 0.3], [0.55, 0.5], [1, 1.2]])]},
    {"say": take("And his choice of getaway vehicle made the whole escape even more outrageous:"), "bg": "street_night",
     "props": [P("question", 0.5, 0.25, 0.4, 0.2)],
     "chars": [C("suit", 0.5, **JD, mood="sly", pose="hips")]},
    {"say": take("he drove off in the sheriff’s own car."), "bg": "street_night",
     "props": [P("car", 0.5, 0.72, 1.6, 0.0, text_keys=[[0, "SHERIFF"]], rattle=True,
                 path=[[0, 0.55, 0.72], [0.55, 0.55, 0.72], [1, 1.4, 0.72]])],
     "cam": [[0, 1.3, 0.55, 0.65], [0.55, 1.3, 0.55, 0.65], [1, 1.0, 0.5, 0.5]],
     "chars": [C("police", 0.15, mood="shock", eyes="wide", pose="up", react=[[0.4, "angry", "open", "up"]], alert=[[0.4, 0.7]])]},
    {"say": take("But his freedom didn’t last."), "bg": "office",
     "props": [P("calendar", 0.5, 0.4, 1.1, 0.0, text_keys=[[0, "MARCH"], [0.25, "APRIL"], [0.5, "MAY"], [0.7, "JUNE"], [0.88, "JULY"]])]},
    {"say": take("Four months later, FBI agents shot him outside a Chicago movie theater."), "bg": "theater_night",
     "chars": [C("agent", 0.12, mood="angry", facing="right", silhouette=True, show_at=0.1),
               C("agent", 0.88, mood="angry", facing="left", silhouette=True, show_at=0.25)],
     "flash": [0.7], "stamp": "JULY 1934", "stamp_at": 0.75},
    {"say": take("The fake-gun escape became one of the most famous moments of his criminal career."), "bg": "desk",
     "props": [P("newspaper", 0.45, 0.5, 1.4), P("pistol_wood", 0.7, 0.72, 0.6, 0.4, wobble=6)],
     "stamp": "FAMOUS", "stamp_at": 0.6,
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.5, 0.5]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
