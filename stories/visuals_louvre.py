"""Louvre jewels (2025) visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "025_louvre_jewels_2025.json"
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


CROWN = P("crown", 0.5, 0.78, 0.6, layer="front")
LIFT = P("lift_truck", 0.45, 0.6, 2.0)
scenes = [
    {"say": take("Thieves stole priceless French jewels from the Louvre in minutes."), "bg": "museum_ext_day",
     "props": [P("jewels", 0.5, 0.45, 1.0, 0.3, layer="front")], "cam": [[0, 1.0, 0.5, 0.5], [1, 1.15, 0.5, 0.45]]},
    {"say": take("But during their getaway, they dropped something you’d think would be impossible to lose: an empress’s crown."),
     "bg": "museum_ext_day", "props": [dict(CROWN, at=0.55)],
     "cam": [[0, 1.0, 0.5, 0.5], [0.5, 1.0, 0.5, 0.5], [1, 1.8, 0.5, 0.75]]},
    {"say": take("In 2025, just after the Paris museum opened, a truck with a furniture lift pulled up outside."), "bg": "museum_ext_day",
     "props": [dict(LIFT, path=[[0, -0.6, 0.6], [0.6, 0.45, 0.6]])], "stamp": "2025", "stamp_at": 0.0},
    {"say": take("Two men rode the lift toward an upper window."), "bg": "museum_ext_day",
     "props": [dict(LIFT)],
     "chars": [C("thief", 0.6, silhouette=True, scale=0.3, y=0.75, path=[[0, 0.6, 0.75], [1, 0.86, 0.38]]),
               C("thief", 0.55, silhouette=True, scale=0.3, y=0.8, path=[[0, 0.55, 0.8], [1, 0.82, 0.42]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.75, 0.4]]},
    {"say": take("They broke through the glass and headed straight for a display of French crown jewels."), "bg": "museum_empty",
     "props": [P("display", 0.6, 0.55, 1.1), P("jewels", 0.6, 0.46, 0.4, layer="front")],
     "chars": [C("thief", 0.2, silhouette=True, pose="point", path=[[0, -0.2], [0.6, 0.25]])], "flash": [0.1]},
    {"say": take("They escaped with necklaces, earrings, and a tiara valued at about eighty-eight million euros,"), "bg": "museum_empty",
     "props": [P("display", 0.6, 0.55, 1.1), P("jewels", 0.6, 0.46, 0.4, 0.0, layer="front", path=[[0, 0.6, 0.46], [0.3, 0.6, 0.46], [0.6, 0.2, 0.5]]),
               P("crown", 0.6, 0.47, 0.3, 0.0, layer="front", path=[[0, 0.6, 0.47], [0.4, 0.6, 0.47], [0.7, 0.2, 0.52]])],
     "chars": [C("thief", 0.2, silhouette=True, pose="hold")], "stamp": "€88 MILLION", "stamp_at": 0.7},
    {"say": take("then sped away on scooters."), "bg": "street_night",
     "props": [P("motorbike", 0.5, 0.75, 0.8, 0.0, path=[[0, 0.1, 0.75], [1, 1.3, 0.75]]),
               P("motorbike", 0.3, 0.8, 0.8, 0.0, path=[[0, -0.2, 0.8], [1, 1.0, 0.8]])]},
    {"say": take("But in the rush, they dropped an empress’s crown outside."), "bg": "museum_ext_day",
     "props": [P("crown", 0.5, 0.78, 0.6, 0.0, layer="front", path=[[0, 0.3, 0.6], [0.4, 0.5, 0.78]], rot_keys=[[0, 0], [0.4, 25]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.6, 0.5, 0.72]]},
    {"say": take("The extraordinary theft lasted only minutes,"), "bg": "museum_ext_day",
     "props": [P("time", 0.5, 0.3, 0.6, 0.0, text_keys=[[0, "9:30"], [0.6, "9:38"]])]},
    {"say": take("and the crown left on the ground became one of its most unforgettable images."), "bg": "museum_ext_day",
     "props": [dict(CROWN)],
     "chars": [C("guard", 0.25, mood="shock", eyes="wide", facing="right", path=[[0, -0.2], [0.4, 0.25]]),
               C("guard", 0.78, mood="shock", eyes="wide", facing="left", path=[[0, 1.2], [0.45, 0.76]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.5, 0.65]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
