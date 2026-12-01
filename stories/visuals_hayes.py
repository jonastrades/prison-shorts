"""Billy Hayes visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "023_billy_hayes_imrali.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
BH = dict(hair="short", hair_color=[130, 95, 60], skin=0)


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


BOAT = P("rowboat", 0.2, 0.55, 0.9, 0.0, rattle=True, wobble=8, path=[[0, 0.18, 0.5], [1, 0.82, 0.48]])
scenes = [
    {"say": take("A prisoner reached the end of a four-year sentence, only to be told he might spend the rest of his life behind bars."),
     "bg": "office", "props": [P("chart", 0.5, 0.42, 1.0, 0.0, text_keys=[[0, "4 YEARS"], [0.55, "LIFE"]])],
     "stamp": "LIFE", "stamp_at": 0.6, "shake": False},
    {"say": take("So he escaped an island prison during a storm."), "bg": "sea_storm", "props": [dict(BOAT)]},
    {"say": take("In 1970, American Billy Hayes was caught at Istanbul airport trying to smuggle hashish."), "bg": "airport_night",
     "props": [P("suitcase", 0.42, 0.72, 0.35, layer="front")],
     "chars": [C("civilian", 0.3, **BH, mood="shock", eyes="wide", pose="up", react=[[0, "neutral", "open", "down"], [0.4, "shock", "wide", "up"]]),
               C("police", 0.72, mood="angry", facing="left", pose="point", show_at=0.3)],
     "stamp": "1970", "stamp_at": 0.0},
    {"say": take("He was sentenced to four years."), "bg": "cell",
     "chars": [C("prisoner", 0.5, **BH, mood="worried")], "stamp": "4 YEARS", "stamp_at": 0.3},
    {"say": take("But near the end of that term, a court increased the sentence to life."), "bg": "office",
     "props": [P("calendar", 0.3, 0.3, 0.6, 0.0, text_keys=[[0, "YEAR 1"], [0.2, "YEAR 2"], [0.4, "YEAR 3"]]),
               P("chart", 0.68, 0.42, 0.9, 0.0, text_keys=[[0, "4 YEARS"], [0.65, "LIFE"]])],
     "stamp": "LIFE", "stamp_at": 0.7},
    {"say": take("After being moved to a prison on an island, Hayes began planning to escape."), "bg": "sea_storm",
     "cam": [[0, 1.8, 0.1, 0.4], [1, 1.5, 0.15, 0.4]]},
    {"say": take("During a storm, he took a small boat and rowed about seventeen miles to the mainland."), "bg": "sea_storm",
     "props": [dict(BOAT)], "stamp": "17 MILES", "stamp_at": 0.7},
    {"say": take("He then crossed Turkey and swam across a river into Greece."), "bg": "river_day",
     "props": [P("map", 0.5, 0.25, 0.6, 0.0)],
     "chars": [C("civilian", 0.3, **BH, silhouette=True, y=0.55, pose="up", path=[[0, 0.1, 0.5], [0.7, 0.6, 0.55], [1, 0.7, 0.85]])]},
    {"say": take("His story later inspired the film Midnight Express."), "bg": "theater_night",
     "props": [P("question", 0.5, 0.2, 0.01)], "stamp": "MIDNIGHT EXPRESS", "stamp_at": 0.4},
    {"say": take("He had been surrounded by water, but used the storm as his chance to get away."), "bg": "sea_storm",
     "props": [P("rowboat", 0.7, 0.5, 0.9, 0.0, rattle=True, wobble=8, path=[[0, 0.6, 0.5], [1, 0.9, 0.47]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.6, 0.45]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
