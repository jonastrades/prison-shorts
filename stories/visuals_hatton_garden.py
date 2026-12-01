"""Hatton Garden visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "006_hatton_garden_2015.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
GRAY = dict(hair="short", hair_color=[215, 215, 220], skin=0, scale=0.95)
GRAY2 = dict(hair="bald", hair_color=[215, 215, 220], skin=0, scale=0.95)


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
    # 1. drill breaks through, cabinet revealed
    {"say": take("A group of older thieves finally drilled through a bank vault wall."), "bg": "concrete",
     "props": [P("hole_cabinet", 0.68, 0.5, 1.5, 0.72),
               P("drill", 0.5, 0.55, 0.9, 0.0, rattle=True, layer="front", path=[[0, 0.36, 0.58], [0.7, 0.5, 0.55]])],
     "chars": [C("crook", 0.16, **GRAY, mood="angry", pose="hold")],
     "flash": [0.72],
     "cam": [[0, 1.0, 0.5, 0.5], [0.7, 1.0, 0.5, 0.5], [1, 1.5, 0.62, 0.5]]},
    {"say": take("Then they discovered something so frustrating, they went home and came back later."), "bg": "concrete",
     "props": [P("hole_cabinet", 0.5, 0.4, 1.5), P("question", 0.5, 0.15, 0.4, 0.25)],
     "chars": [C("crook", 0.2, **GRAY, mood="shock", eyes="wide", pose="up",
                 react=[[0, "shock", "wide", "up"], [0.3, "worried", "open", "down"]],
                 path=[[0, 0.12], [0.55, 0.12], [1, -0.3]], face_keys=[[0, "right"], [0.55, "left"]]),
               C("crook", 0.8, **GRAY2, mood="shock", eyes="wide", pose="hips", facing="left",
                 react=[[0, "shock", "wide", "hips"], [0.3, "angry", "open", "hips"]],
                 path=[[0, 0.88], [0.6, 0.88], [1, -0.2]])]},
    # 2. Easter 2015, down the lift shaft
    {"say": take("Over Easter weekend in 2015, the gang entered a building in London’s jewelry district, climbed down an elevator shaft, and drilled toward the vault."),
     "bg": "shaft", "stamp": "EASTER 2015", "stamp_at": 0.05,
     "props": [P("drill", 0.62, 0.86, 0.6, 0.75)],
     "chars": [C("crook", 0.34, **GRAY, mood="sly", pose="up", path=[[0, 0.34, -0.1], [0.45, 0.34, 0.86]]),
               C("crook", 0.6, **GRAY2, mood="sly", pose="up", path=[[0, 0.68, -0.4], [0.25, 0.68, -0.4], [0.7, 0.68, 0.86]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.1, 0.5, 0.6]]},
    {"say": take("But a heavy metal cabinet stood directly behind the wall, bolted to the floor."), "bg": "concrete",
     "props": [P("cabinet", 0.5, 0.5, 1.5)],
     "stamp": "BOLTED DOWN", "stamp_at": 0.7,
     "cam": [[0, 1.8, 0.5, 0.3], [0.65, 1.8, 0.5, 0.72], [1, 1.0, 0.5, 0.5]]},
    {"say": take("They couldn’t move it."), "bg": "concrete",
     "props": [P("cabinet", 0.5, 0.5, 1.5, rattle=True, path=[[0, 0.5, 0.5], [1, 0.5, 0.5]])],
     "chars": [C("crook", 0.22, **GRAY, mood="angry", pose="up", facing="right",
                 react=[[0, "angry", "open", "up"], [0.6, "worried", "open", "down"]]),
               C("crook", 0.8, **GRAY2, mood="angry", pose="up", facing="left",
                 react=[[0, "angry", "open", "up"], [0.6, "worried", "open", "down"]])]},
    # 3. better gear, back two nights later
    {"say": take("So they left, bought better equipment, and returned two nights later."), "bg": "shop",
     "props": [P("pump", 0.72, 0.56, 0.9, 0.25), P("calendar", 0.2, 0.2, 0.5, 0.0, text_keys=[[0, "THU"], [0.7, "SAT"]])],
     "chars": [C("crook", 0.4, **GRAY, mood="sly", pose="point", react=[[0.3, "happy", "open", "point"]])]},
    {"say": take("This time, they shifted the cabinet and opened seventy-three safety deposit boxes,"), "bg": "concrete",
     "props": [P("boxes_open", 0.5, 0.42, 1.4),
               P("cabinet", 0.5, 0.45, 1.5, path=[[0, 0.5, 0.45], [0.35, 0.5, 0.45], [0.6, 1.3, 0.45]])],
     "chars": [C("crook", 0.18, **GRAY, mood="happy", pose="up", react=[[0.6, "happy", "wide", "up"]])],
     "stamp": "73 BOXES", "stamp_at": 0.7},
    {"say": take("taking roughly fourteen million pounds in gold, cash, and jewels."), "bg": "concrete",
     "props": [P("money", 0.3, 0.6, 0.7, 0.15), P("diamond", 0.55, 0.55, 0.6, 0.3), P("money", 0.75, 0.62, 0.7, 0.45),
               P("diamond", 0.42, 0.7, 0.45, 0.55)],
     "chars": [C("crook", 0.15, **GRAY, mood="happy", pose="up"), C("crook", 0.88, **GRAY2, mood="happy", pose="up", facing="left")],
     "stamp": "£14 MILLION", "stamp_at": 0.6},
    # 4. caught by their own car and their own mouths
    {"say": take("But one thief had driven his own car, and the cameras recorded it."), "bg": "street_night",
     "props": [P("car", 0.5, 0.74, 1.4, 0.0, path=[[0, 1.4, 0.74], [0.45, 0.55, 0.74]]),
               P("cctv", 0.2, 0.3, 0.7, 0.0, beam=0.7, rot_keys=[[0, -20], [0.5, -35]]),
               P("plate", 0.5, 0.42, 0.7, 0.7)],
     "flash": [0.68],
     "cam": [[0, 1.0, 0.5, 0.5], [0.65, 1.0, 0.5, 0.5], [1, 1.4, 0.5, 0.5]]},
    {"say": take("Police secretly placed listening devices in the gang’s cars."), "bg": "street_night",
     "props": [P("car", 0.36, 0.74, 1.4), P("bug", 0.36, 0.7, 0.35, 0.6, layer="front")],
     "chars": [C("police", 0.85, mood="sly", pose="hold", facing="left", scale=0.95, path=[[0, 1.2], [0.5, 0.66]])],
     "cam": [[0, 1.0, 0.5, 0.5], [0.55, 1.0, 0.5, 0.5], [1, 1.5, 0.42, 0.66]]},
    {"say": take("Then the thieves started bragging about the robbery."), "bg": "street_night",
     "props": [P("car", 0.5, 0.78, 1.6), P("bug", 0.82, 0.62, 0.3, 0.0, wobble=6)],
     "chars": [C("crook", 0.3, **GRAY, mood="happy", pose="hips", facing="right", mouth="open"),
               C("crook", 0.62, **GRAY2, mood="happy", pose="point", facing="left")],
     "bubble": {"text": "£££!", "who": 0, "at": 0.2}},
    {"say": take("Investigators listened,"), "bg": "office",
     "props": [P("headphones", 0.5, 0.42, 0.6, layer="front"), P("bug", 0.8, 0.5, 0.3)],
     "chars": [C("police", 0.5, mood="sly", pose="hips", react=[[0.4, "shock", "wide", "point"]], alert=[[0.4, 0.8]])]},
    {"say": take("and the gang went to prison."), "bg": "cell",
     "chars": [C("prisoner", 0.35, **GRAY, mood="worried"), C("prisoner", 0.65, **GRAY2, mood="worried", facing="left")],
     "stamp": "PRISON", "stamp_at": 0.3},
    {"say": take("Much of the loot was never recovered."), "bg": "concrete",
     "props": [P("boxes", 0.5, 0.45, 1.4), P("question", 0.3, 0.2, 0.35, 0.3), P("question", 0.7, 0.24, 0.3, 0.5)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.35, 0.5, 0.45]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
