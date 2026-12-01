"""Great Escape visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json, sys
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "005_great_escape_1944.json"
st = json.loads(F.read_text())
src = [s["say"] for s in st["scenes"]]
full = " ".join(src)


def take(text):
    assert text in full, text
    return text


GROUND = [214, 186, 112]
COVER = [[0.55, 0.838, 0.72, 1.3, GROUND, 0]]  # hides bodies below ground at the tunnel exit
HOLE = {"kind": "hole", "x": 0.63, "y": 0.845, "scale": 0.55, "at": 0, "wobble": 0, "bob": 0, "layer": "front"}
SL = {"origin": [0.66, 0.626]}
SHAFT_IN = [0.16, 0.27, 0.20, 0.43, [40, 28, 20], 0]
SHAFT_OUT = [0.60, 0.27, 0.64, 0.43, [40, 28, 20], 0]
POW = dict(outfit="civilian", skin=0, hair="short", hair_color=[90, 70, 40])


def C(outfit, x, **k):
    d = {"outfit": outfit, "x": x}
    d.update(k)
    return d


A = {s["say"]: s.get("animation", "") for s in st["scenes"]}
note = lambda i: st["scenes"][min(i, len(st["scenes"]) - 1)].get("animation", "")

scenes = [
    {"say": take("After a year of secret digging, prisoners finally reached the end of their escape tunnel."),
     "bg": "camp_night", "front": COVER, "props": [HOLE],
     "chars": [C("civilian", 0.63, **{k: v for k, v in POW.items() if k != "outfit"}, scale=0.9, mood="sly",
                 path=[[0, 0.63, 1.32], [0.6, 0.63, 1.12]])],
     "cam": [[0, 1.7, 0.63, 0.78], [1, 1.7, 0.63, 0.78]]},
    {"say": take("Then they realized it stopped in the wrong place."),
     "bg": "camp_night", "front": COVER, "props": [HOLE], "searchlight": dict(SL, ang=[[0, 200], [1, 160]]),
     "chars": [C("civilian", 0.63, **{k: v for k, v in POW.items() if k != "outfit"}, y=1.12, scale=0.9,
                 mood="shock", eyes="wide", freeze=[[0.15, 1.0]], alert=[[0.15, 0.5]])],
     "cam": [[0, 1.7, 0.63, 0.78], [0.25, 1.7, 0.63, 0.78], [0.75, 1.0, 0.5, 0.5], [1, 1.0, 0.5, 0.5]]},
    {"say": take("It was 1944. The Nazi prison camp sat on soft yellow sand."),
     "bg": "camp_night", "stamp": "1944", "stamp_at": 0.15,
     "chars": [C("guard", 0.4, scale=0.75, mood="neutral", facing="right", path=[[0, 0.25], [1, 0.45]])]},
    {"say": take("Tunnels could collapse, and the guards could spot the sand on anyone’s clothes."),
     "bg": "tunnel", "shake": True, "shake_len": 0.6,
     "props": [{"kind": "dirt", "x": 0.3, "y": 0.2, "scale": 0.5, "at": 0, "path": [[0, 0.3, 0.05], [0.35, 0.3, 0.75]]},
               {"kind": "dirt", "x": 0.6, "y": 0.2, "scale": 0.4, "at": 0, "path": [[0.1, 0.6, 0.05], [0.45, 0.6, 0.75]]}],
     "chars": [C("civilian", 0.5, **{k: v for k, v in POW.items() if k != "outfit"}, mood="shock", eyes="wide",
                 pose="cover", freeze=[[0.0, 0.5]], react=[[0.55, "worried", "open", "down"]]),
               C("guard", 1.3, mood="sly", pose="point", facing="left", path=[[0.5, 1.3], [0.75, 0.82]],
                 alert=[[0.75, 0.95]])]},
    {"say": take("So prisoners hid dirt in little bags inside their trousers and scattered it while walking around the yard."),
     "bg": "camp_night",
     "chars": [C("civilian", 0.1, **{k: v for k, v in POW.items() if k != "outfit"}, mood="sly", sand=True, scale=0.75, path=[[0, 0.05], [1, 0.4]]),
               C("civilian", 0.25, skin=1, hair="slick", hair_color=[40, 30, 20], mood="sly", sand=True, scale=0.75, path=[[0, -0.1], [1, 0.25]]),
               C("guard", 0.72, scale=0.75, mood="neutral", facing="left", react=[[0.5, "neutral", "closed", "down"]])],
     "cam": [[0, 1.0, 0.5, 0.5], [0.4, 1.0, 0.5, 0.5], [0.6, 1.4, 0.3, 0.72], [1, 1.4, 0.3, 0.72]]},
    {"say": take("About six hundred men worked on the tunnel."),
     "bg": "earth_camp", "bore": {"x0": 0.18, "y": 0.42, "x1": 0.6, "until": 0.95, "h": 0.04}, "front": [SHAFT_IN],
     "props": [{"kind": "calendar", "x": 0.82, "y": 0.18, "scale": 0.45, "at": 0,
                "text_keys": [[0, "APR 43"], [0.2, "JUN 43"], [0.4, "SEP 43"], [0.6, "DEC 43"], [0.8, "MAR 44"]]}],
     "chars": [C("civilian", 0.2, scale=0.3, y=0.45, mood="angry", dig=True, follow_bore=True)],
     "stamp": "600 MEN", "stamp_at": 0.55},
    {"say": take("But when it finally broke through, the exit didn’t reach the trees. It opened dangerously close to a guard tower."),
     "bg": "earth_camp", "bore": {"x0": 0.18, "y": 0.42, "x1": 0.62, "until": 0.0, "h": 0.04}, "front": [SHAFT_IN, SHAFT_OUT],
     "cam": [[0, 1.0, 0.5, 0.5], [0.35, 1.0, 0.5, 0.5], [0.6, 1.5, 0.7, 0.35], [1, 1.5, 0.7, 0.35]],
     "stamp": "TOO SHORT", "stamp_at": 0.75},
    {"say": take("With everything ready, they chose to go anyway."),
     "bg": "camp_night", "front": COVER, "props": [HOLE], "searchlight": dict(SL, ang=[[0, 120], [1, 150]]),
     "chars": [C("civilian", 0.63, **{k: v for k, v in POW.items() if k != "outfit"}, y=1.12, scale=0.9, mood="angry")],
     "cam": [[0, 1.35, 0.6, 0.65], [1, 1.35, 0.6, 0.65]]},
    {"say": take("One by one, seventy-six men crawled out."),
     "bg": "camp_night", "props": [dict(HOLE, layer="back")], "searchlight": dict(SL, ang=[[0, 110], [1, 125]]),
     "chars": [C("civilian", 0.63, silhouette=True, scale=0.8, show_at=f, path=[[f, 0.63], [f + 0.35, 1.15]])
               for f in (0.0, 0.18, 0.36, 0.54)],
     "stamp": "76 OUT", "stamp_at": 0.7},
    {"say": take("Then a guard spotted the next prisoner, and the alarm sounded."),
     "bg": "camp_night", "front": COVER, "props": [HOLE], "searchlight": dict(SL, ang=[[0, 120], [0.35, 108], [1, 108]]),
     "chars": [C("civilian", 0.63, silhouette=True, y=1.1, scale=0.85, freeze=[[0.35, 1.0]], alert=[[0.35, 0.6]])],
     "alarm": [0.55, 1.0], "shake": False, "cam": [[0, 1.0, 0.5, 0.5], [0.3, 1.0, 0.5, 0.5], [0.45, 1.4, 0.63, 0.7], [1, 1.4, 0.63, 0.7]]},
    {"say": take("Seventy-three were caught, and fifty were executed on Hitler’s orders."),
     "bg": "black", "stamp": "73 CAUGHT", "stamp_at": 0.2},
    {"say": take("Only three reached freedom. After all that work, the tunnel was just a few meters too short."),
     "bg": "earth_camp", "bore": {"x0": 0.18, "y": 0.42, "x1": 0.62, "until": 0.0, "h": 0.04}, "front": [SHAFT_IN, SHAFT_OUT],
     "stamp": "3 FREE", "stamp_at": 0.15,
     "cam": [[0, 1.0, 0.5, 0.5], [0.5, 1.0, 0.5, 0.5], [1, 1.6, 0.72, 0.3]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((v for k, v in A.items() if s["say"] in k), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes), "scenes")
