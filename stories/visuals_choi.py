"""Choi Gap-bok visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "013_choi_gap_bok_food_slot.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
CH = dict(hair="short", hair_color=[25, 22, 20], skin=0)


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


DOOR = P("door_slot", 0.5, 0.5, 1.9, layer="front")
SLOT_Y = 0.5 + (322 - 250) / 500 * 1.9 * 500 / 1920  # slot centre in view units


def tray(a=0.1, b=0.7):
    y = SLOT_Y - 0.013
    return P("tray", 0.5, y, 0.55, 0.0, path=[[0, 1.05, y], [a, 1.05, y], [b, -0.1, y]])


scenes = [
    {"say": take("A prisoner escaped from a police cell through a gap barely tall enough for a dinner tray."), "bg": "cell",
     "props": [tray(), dict(DOOR)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.25, 0.5, SLOT_Y]]},
    {"say": take("The opening was only fifteen centimeters high."), "bg": "corridor",
     "props": [dict(DOOR), P("ruler", 0.72, SLOT_Y, 0.3, 0.1, layer="front")],
     "stamp": "15 CM", "stamp_at": 0.45,
     "cam": [[0, 1.4, 0.55, SLOT_Y], [1, 1.6, 0.6, SLOT_Y]]},
    {"say": take("In 2012, a man named Choi was being held in a South Korean police station while awaiting trial."), "bg": "cell",
     "chars": [C("prisoner", 0.55, **CH, mood="sly", pose="hips")], "stamp": "2012", "stamp_at": 0.05},
    {"say": take("His cell door had a narrow slot for meals."), "bg": "cell",
     "props": [tray(0.0, 0.6), dict(DOOR)]},
    {"say": take("Most people would never consider it a way out."), "bg": "corridor",
     "props": [dict(DOOR), P("question", 0.5, 0.15, 0.4, 0.2)],
     "chars": [C("police", 0.15, mood="happy", pose="hips", facing="right", scale=1.0)]},
    {"say": take("But Choi practiced yoga and was unusually flexible."), "bg": "cell",
     "chars": [C("prisoner", 0.5, **CH, mood="happy",
                 react=[[0, "happy", "open", "up"], [0.25, "happy", "closed", "hips"], [0.5, "happy", "open", "up"], [0.75, "happy", "closed", "cover"]])],
     "stamp": "YOGA", "stamp_at": 0.4},
    {"say": take("He covered his body with skin ointment and,"), "bg": "cell",
     "props": [P("ointment", 0.75, 0.55, 0.6, 0.0, layer="front", wobble=10)],
     "chars": [C("prisoner", 0.4, **CH, mood="sly", pose="hold")]},
    {"say": take("while officers were dozing,"), "bg": "office",
     "props": [P("zzz", 0.3, 0.25, 0.5, 0.0), P("zzz", 0.75, 0.25, 0.5, 0.2)],
     "chars": [C("police", 0.28, mood="neutral", eyes="closed", scale=1.05), C("police", 0.72, mood="neutral", eyes="closed", facing="left", scale=1.05)]},
    {"say": take("slowly squeezed headfirst through the opening."), "bg": "cell",
     "props": [P("stretch", 0.3, SLOT_Y - 0.049, 1.3, 0.0, path=[[0, 0.0, SLOT_Y - 0.049], [1, 1.0, SLOT_Y - 0.049]]), dict(DOOR)],
     "cam": [[0, 1.3, 0.55, SLOT_Y], [1, 1.3, 0.6, SLOT_Y]]},
    {"say": take("He stood up on the other side and simply walked out of the station."), "bg": "corridor",
     "chars": [C("prisoner", 0.3, **CH, mood="happy", path=[[0, 0.3], [0.3, 0.3], [1, 1.3]])]},
    {"say": take("It took police six days to track him down and lock him up again."), "bg": "office",
     "props": [P("calendar", 0.5, 0.3, 0.7, 0.0, text_keys=[[0, "DAY 1"], [0.15, "DAY 2"], [0.3, "DAY 3"], [0.45, "DAY 4"], [0.6, "DAY 5"], [0.75, "DAY 6"]])],
     "chars": [C("police", 0.25, mood="worried", pose="hips", scale=1.0)], "stamp": "CAUGHT", "stamp_at": 0.85},
    {"say": take("A door built to keep him inside had one very unexpected weakness."), "bg": "corridor",
     "props": [dict(DOOR)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.7, 0.5, SLOT_Y]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
