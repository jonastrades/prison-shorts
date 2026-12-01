"""Son of Sam visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "005b_m03_son_of_sam.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
SAM = dict(hair="curly", hair_color=[40, 30, 25], skin=0)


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


def reuse(i, say, **extra):
    d = {k: v for k, v in old[i].items() if k not in ("say", "animation")}
    d["say"] = take(say)
    d.update(extra)
    return d


scenes = [
    {"say": take("For a year, New York detectives hunted a killer they couldn’t identify."), "bg": "street_night",
     "props": [P("car", 0.5, 0.74, 1.7), P("ticket", 0.5, 0.66, 0.3, rattle=True, wobble=12)],
     "cam": [[0, 2.2, 0.5, 0.66], [0.5, 2.2, 0.5, 0.66], [1, 1.0, 0.5, 0.5]]},
    {"say": take("The clue that helped lead them to him? A parking ticket."), "bg": "office",
     "props": [P("board", 0.5, 0.42, 1.15), P("question", 0.5, 0.42, 0.35, 0.1),
               P("ticket", 0.5, 0.42, 0.35, 0.55, wobble=8)],
     "chars": [C("police", 0.15, mood="worried", facing="right"), C("agent", 0.86, skin=2, mood="worried", facing="left",
                                                                 react=[[0.55, "shock", "wide", "up"]], alert=[[0.55, 0.8]])],
     "cam": [[0, 1.0, 0.5, 0.5], [0.5, 1.0, 0.5, 0.5], [0.7, 1.5, 0.5, 0.42], [1, 1.5, 0.5, 0.42]]},
    reuse(1, "Starting in 1976, someone attacked people at night, often couples sitting in parked cars."),
    reuse(2, "Six people were killed and seven were wounded."),
    {"say": take("The attacker sent letters to police and a newspaper, signing them “Son of Sam.”"), "bg": "office",
     "letter_text": "Son of Sam",
     "props": [P("envelope", 0.3, 0.3, 0.4, 0.0, path=[[0, -0.2, 0.15], [0.25, 0.3, 0.3]])],
     "chars": [C("police", 0.72, mood="angry", pose="hips", facing="left", react=[[0.4, "angry", "open", "hips"]])]},
    {"say": take("The city was frightened, and hundreds of detectives searched for him."), "bg": "street_night",
     "props": [P("police_car", 0.3, 0.76, 1.2, 0.0, rattle=True, path=[[0, -0.4, 0.74], [1, 0.6, 0.74]]),
               P("police_car", 0.7, 0.84, 1.2, 0.3, rattle=True, path=[[0.3, 1.4, 0.8], [1, 0.35, 0.8]])],
     "chars": [C("civilian", 0.82, skin=1, mood="worried", pose="cover", facing="left", freeze=[[0.0, 1.0]])]},
    {"say": take("In July 1977, a car was ticketed near a fire hydrant."), "bg": "street_night",
     "props": [P("car", 0.3, 0.74, 1.3), P("hydrant", 0.66, 0.79, 0.45),
               P("ticket", 0.3, 0.68, 0.25, 0.65, rattle=True)],
     "chars": [C("police", 0.62, mood="sly", pose="hold", facing="left", path=[[0, 1.2], [0.4, 0.62]])],
     "cam": [[0, 1.0, 0.5, 0.5], [0.55, 1.0, 0.5, 0.5], [0.75, 1.4, 0.5, 0.6], [1, 1.4, 0.5, 0.6]]},
    reuse(5, "That same night, a young couple was shot nearby."),
    {"say": take("A woman walking her dog had noticed a man removing a ticket from his car, and she later told police."),
     "bg": "street_night",
     "props": [P("car", 0.18, 0.74, 1.2), P("hydrant", 0.33, 0.79, 0.4),
               P("dog", 0.72, 0.8, 0.5, 0.0, path=[[0, 1.1, 0.8], [0.35, 0.7, 0.8]]),
               P("ticket", 0.42, 0.5, 0.22, 0.3, path=[[0.35, 0.42, 0.5], [0.7, 0.32, 1.2]])],
     "chars": [C("civilian", 0.45, **SAM, mood="angry", pose="up", alert=[[0.4, 0.55]]),
               C("dress", 0.88, skin=0, hair="curly", hair_color=[200, 200, 205], mood="neutral", facing="left",
                 path=[[0, 1.25], [0.35, 0.88]], react=[[0.4, "shock", "wide", "cover"]])]},
    reuse(7, "Detectives checked the tickets issued in that area."),
    {"say": take("One car was registered to David Berkowitz, a postal worker from Yonkers."), "bg": "office",
     "props": [P("ticket", 0.3, 0.42, 0.45), P("magnifier", 0.32, 0.4, 0.45, 0.2, path=[[0.2, 0.1, 0.7], [0.5, 0.32, 0.4]])],
     "chars": [C("police", 0.72, mood="shock", eyes="wide", pose="up", facing="left",
                 react=[[0, "neutral"], [0.55, "shock", "wide", "up"]], alert=[[0.55, 0.8]])],
     "stamp": "BERKOWITZ", "stamp_at": 0.6},
    {"say": take("Detectives located his car and spotted a rifle inside."), "bg": "street_night",
     "props": [P("car", 0.45, 0.74, 1.5), P("rifle", 0.45, 0.69, 0.5, 0.45)],
     "chars": [C("police", 0.85, mood="shock", eyes="wide", facing="left", react=[[0.5, "shock", "wide", "point"]],
                 alert=[[0.5, 0.75]])],
     "cam": [[0, 1.0, 0.5, 0.5], [0.45, 1.0, 0.5, 0.5], [0.65, 1.6, 0.45, 0.68], [1, 1.6, 0.45, 0.68]]},
    reuse(9, "When he came out of his apartment, they arrested him.", cam=[[0, 1.0, 0.5, 0.5], [1, 1.15, 0.4, 0.45]]),
    {"say": take("After a massive manhunt, an ordinary parking violation had helped crack the case."), "bg": "street_night",
     "props": [P("car", 0.5, 0.74, 1.7), P("ticket", 0.5, 0.66, 0.3, rattle=True, wobble=12)],
     "stamp": "CAUGHT", "stamp_at": 0.6,
     "cam": [[0, 1.0, 0.5, 0.5], [0.4, 1.0, 0.5, 0.5], [1, 2.2, 0.5, 0.66]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, "narration changed"
notes = {}
for s in old:
    notes[s["say"]] = s.get("animation", "")
for s in scenes:
    s["animation"] = next((v for k, v in notes.items() if s["say"] in k), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
