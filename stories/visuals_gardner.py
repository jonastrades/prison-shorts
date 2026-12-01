"""Gardner Museum visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "008_gardner_museum_heist.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
FA = (0.186, 0.242)
FB = (0.5, 0.186)
FC = (0.814, 0.242)
PS = 0.46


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


def art(gone=None):
    """Paintings in the three frames; gone=[t,t,t] makes each slide out at that fraction."""
    out = []
    for (fx, fy), kind, g in zip((FA, FB, FC), ("painting2", "painting", "painting2"), gone or [None] * 3):
        p = P(kind, fx, fy, PS)
        if g is not None:
            p["path"] = [[0, fx, fy], [g, fx, fy], [g + 0.15, fx, 1.3]]
        out.append(p)
    return out


FAKE = dict(mood="sly", scale=1.05)
scenes = [
    {"say": take("Two police officers knocked on a museum door in the middle of the night."), "bg": "museum_door",
     "props": [P("cctv", 0.2, 0.3, 0.6, 0.0, beam=0.5, rot_keys=[[0, -30]])],
     "chars": [C("police", 0.36, **FAKE, facing="right", pose="point", alert=[[0.45, 0.65]]),
               C("police", 0.18, **FAKE, facing="right")],
     "cam": [[0, 1.6, 0.4, 0.55], [1, 1.0, 0.5, 0.5]]},
    {"say": take("By morning, thirteen masterpieces were gone."), "bg": "museum_empty",
     "props": art([0.1, 0.25, 0.4]), "stamp": "13 GONE", "stamp_at": 0.65},
    {"say": take("The officers weren’t officers at all."), "bg": "museum_door",
     "chars": [C("police", 0.35, **FAKE, facing="right", silhouette=True),
               C("police", 0.65, **FAKE, facing="left", silhouette=True)],
     "stamp": "FAKE COPS", "stamp_at": 0.45},
    {"say": take("It was 1990, just after one in the morning, at a Boston museum."), "bg": "museum_door",
     "props": [P("time", 0.5, 0.42, 0.8, 0.15, text_keys=[[0, "1:24 AM"]])],
     "stamp": "1990", "stamp_at": 0.0,
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.15, 0.5, 0.45]]},
    {"say": take("The men claimed they were responding to a call."), "bg": "museum_door",
     "chars": [C("police", 0.3, **FAKE, facing="right", pose="point", mouth="open"),
               C("police", 0.12, **FAKE, facing="right", pose="hips")],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.55, 0.55]]},
    {"say": take("A young security guard let them inside, even though doing so broke the rules."), "bg": "security_room",
     "chars": [C("civilian", 0.5, mood="worried", pose="down", facing="right",
                 react=[[0, "worried", "open", "down"], [0.35, "neutral", "open", "point"]])],
     "props": [P("question", 0.5, 0.18, 0.35, 0.05)],
     "stamp": "AGAINST THE RULES", "stamp_at": 0.7},
    {"say": take("The men handcuffed both guards and left them tied up in the basement."), "bg": "corridor",
     "props": [P("handcuffs", 0.5, 0.22, 0.8, 0.2)],
     "chars": [C("civilian", 0.45, mood="worried", pose="down", facing="left", path=[[0, 0.55], [1, 0.0]]),
               C("civilian", 0.7, mood="worried", pose="down", facing="left", path=[[0, 0.8], [1, 0.3]]),
               C("police", 1.0, **FAKE, facing="left", path=[[0, 1.1], [1, 0.62]])]},
    {"say": take("Then they spent more than an hour moving through the galleries, cutting paintings out of their frames."),
     "bg": "museum_empty",
     "props": art([0.25, 0.5, 0.75]) + [P("time", 0.5, 0.48, 0.55, 0.0, text_keys=[[0, "1:24"], [0.25, "1:50"], [0.5, "2:15"], [0.75, "2:45"]])],
     "chars": [C("police", 0.2, **FAKE, pose="hold", path=[[0, 0.2], [0.3, 0.2], [0.55, 0.45], [0.8, 0.6]]),
               C("police", 0.85, **FAKE, pose="hold", facing="left")]},
    {"say": take("They carried away thirteen works of art."), "bg": "street_night",
     "props": [P("car", 0.6, 0.74, 1.4, 0.0, path=[[0, 0.6, 0.74], [0.55, 0.6, 0.74], [1, 1.5, 0.74]])],
     "chars": [C("police", 0.25, **FAKE, silhouette=True, pose="hold", path=[[0, 0.1], [0.5, 0.45]])],
     "stamp": "13 STOLEN", "stamp_at": 0.6},
    {"say": take("Decades later, none had been recovered, and the empty frames still hung on the museum walls."),
     "bg": "museum_empty",
     "cam": [[0, 1.6, 0.18, 0.25], [0.5, 1.6, 0.5, 0.2], [1, 1.6, 0.82, 0.25]]},
    {"say": take("The most haunting part of the robbery is what the thieves left behind: spaces where irreplaceable art should be."),
     "bg": "museum_empty",
     "props": [P("frame", 0.5, 0.42, 1.5)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.25, 0.5, 0.42]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
