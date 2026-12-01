"""D.B. Cooper visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "018_db_cooper_1971.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
DB = dict(hair="short", hair_color=[30, 28, 26], skin=0)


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


def jump(at=0.35):
    # plane flies right-to-left; the jumper leaves the rear stairs and drifts down
    return [P("plane_stairs", 0.55, 0.3, 1.4, 0.0, path=[[0, 0.9, 0.3], [1, 0.2, 0.3]]),
            P("parachute", 0.7, 0.4, 0.8, at, path=[[at, 0.72, 0.38], [1, 0.62, 0.85]])]


scenes = [
    {"say": take("A man boarded a passenger plane carrying a briefcase."), "bg": "airport_night",
     "props": [P("suitcase", 0.5, 0.7, 0.3, 0.0, layer="front", path=[[0, 0.02, 0.72], [1, 0.62, 0.72]])],
     "chars": [C("suit", 0.2, **DB, mood="neutral", pose="hold", path=[[0, -0.1], [1, 0.5]])]},
    {"say": take("Hours later, he jumped from that same plane into the darkness with two hundred thousand dollars."),
     "bg": "sky_night", "props": jump(0.3), "stamp": "$200,000", "stamp_at": 0.7},
    {"say": take("Nobody knows for certain what happened to him."), "bg": "sky_night",
     "props": [P("question", 0.3, 0.7, 0.4, 0.1), P("question", 0.55, 0.62, 0.5, 0.3), P("question", 0.78, 0.72, 0.35, 0.5)]},
    {"say": take("In 1971, a man in a suit handed a flight attendant a note claiming he had a bomb."), "bg": "cabin",
     "props": [P("letter", 0.5, 0.5, 0.3, 0.25, layer="front", path=[[0.25, 0.32, 0.55], [0.6, 0.62, 0.5]])],
     "chars": [C("suit", 0.22, **DB, mood="neutral", facing="right", pose="point"),
               C("dress", 0.78, hair="long", hair_color=[200, 170, 90], facing="left", mood="neutral",
                 react=[[0.65, "shock", "wide", "cover"]], alert=[[0.65, 0.9]])],
     "stamp": "1971", "stamp_at": 0.0},
    {"say": take("He demanded two hundred thousand dollars and four parachutes."), "bg": "cabin",
     "props": [P("money", 0.5, 0.3, 0.7, 0.1)] + [P("parachute", 0.2 + 0.2 * i, 0.58, 0.35, 0.45 + 0.1 * i) for i in range(4)],
     "stamp": "$200,000 + 4", "stamp_at": 0.75},
    {"say": take("The plane landed, and authorities supplied the money and parachutes."), "bg": "airport_night",
     "props": [P("moneybag", 0.3, 0.75, 0.4, 0.2, layer="front"), P("parachute", 0.55, 0.72, 0.4, 0.4, layer="front")],
     "chars": [C("agent", 0.8, mood="worried", facing="left", pose="hold")]},
    {"say": take("It took off again with the hijacker on board."), "bg": "sky_night",
     "props": [P("plane", 0.5, 0.5, 1.4, 0.0, path=[[0, 1.1, 0.75], [1, 0.1, 0.3]], rot_keys=[[0, -12], [1, -12]])]},
    {"say": take("Over the dark forests below, he opened the rear stairs and jumped out."), "bg": "sky_night",
     "props": jump(0.4), "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.6, 0.6]]},
    {"say": take("Nine years later, a boy discovered some of the money buried beside a river."), "bg": "river_day",
     "props": [P("money", 0.62, 0.82, 0.45, 0.4, layer="front")],
     "chars": [C("civilian", 0.4, scale=0.8, mood="happy", pose="point", react=[[0.45, "shock", "wide", "point"]], alert=[[0.45, 0.7]])],
     "stamp": "1980", "stamp_at": 0.05},
    {"say": take("But neither the man nor the rest of the cash was found."), "bg": "sky_night",
     "props": [P("question", 0.35, 0.72, 0.45, 0.1), P("question", 0.68, 0.66, 0.4, 0.35)]},
    {"say": take("The hijacker became known as D.B. Cooper, and his fate remains a mystery."), "bg": "sky_night",
     "chars": [C("suit", 0.5, **DB, silhouette=True, scale=1.1)],
     "props": [P("question", 0.5, 0.3, 0.5, 0.6)],
     "stamp": "D.B. COOPER", "stamp_at": 0.3},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
