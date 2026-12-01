"""Lufthansa heist visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "015_lufthansa_heist_1978.json"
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


SPOTS = [(0.26, 0.33), (0.5, 0.29), (0.74, 0.34), (0.36, 0.52), (0.64, 0.54)]


def board(gone=None, at0=0.0):
    out = [P("board", 0.5, 0.42, 1.4)]
    for i, (x, y) in enumerate(SPOTS):
        p = P("photo", x, y, 0.3, at0 + 0.08 * i if at0 else 0.0)
        if gone and i < len(gone):
            p["path"] = [[0, x, y], [gone[i], x, y], [gone[i] + 0.12, x, 1.3]]
        out.append(p)
    return out


scenes = [
    {"say": take("A gang stole millions from an airport vault."), "bg": "vault",
     "props": [P("moneybag", 0.25 + 0.17 * i, 0.72, 0.55, 0.1 + 0.12 * i, layer="front") for i in range(4)] +
              [P("money", 0.5, 0.5, 0.7, 0.55, layer="front")],
     "cam": [[0, 1.3, 0.5, 0.6], [1, 1.0, 0.5, 0.5]]},
    {"say": take("But afterward, people connected to the robbery began disappearing."), "bg": "office",
     "props": board([0.35, 0.55, 0.75])},
    {"say": take("In 1978, a cargo building at New York’s JFK Airport held millions of dollars in cash."), "bg": "airport_night",
     "props": [P("money", 0.38, 0.62, 0.5, 0.5, layer="front")],
     "stamp": "1978", "stamp_at": 0.05, "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.38, 0.6]]},
    {"say": take("A group of thieves broke in and escaped with around five million dollars, plus jewelry, in roughly an hour."),
     "bg": "vault",
     "props": [P("time", 0.8, 0.55, 0.5, 0.0, text_keys=[[0, "3:10"], [0.3, "3:30"], [0.6, "3:50"], [0.85, "4:15"]]),
               P("diamond", 0.5, 0.55, 0.4, 0.5)],
     "chars": [C("thief", 0.2, mood="sly", pose="hold", silhouette=True, path=[[0, 0.2], [0.5, 0.2], [1, 1.3]]),
               C("thief", 0.75, mood="sly", pose="hold", silhouette=True, path=[[0, 0.75], [0.55, 0.75], [1, 1.5]])],
     "stamp": "$5 MILLION", "stamp_at": 0.45},
    {"say": take("At first, it seemed like a spectacular success."), "bg": "street_night",
     "props": [P("money", 0.5, 0.4, 0.6, 0.2, wobble=10)],
     "chars": [C("thief", 0.25, mood="happy", pose="up"), C("thief", 0.75, mood="happy", pose="up", facing="left")]},
    {"say": take("But the man behind the robbery began worrying that anyone who knew about it might talk to police."),
     "bg": "office", "props": board(),
     "chars": [C("suit", 0.78, mood="angry", facing="left", silhouette=True, scale=1.1)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.55, 0.45]]},
    {"say": take("In the months that followed, several people tied to the robbery were found dead or vanished."),
     "bg": "office", "props": board([0.1, 0.25, 0.4, 0.55, 0.7])},
    {"say": take("Almost none of the stolen money was ever recovered."), "bg": "black",
     "props": [P("suitcase", 0.5, 0.6, 0.9), P("money", 0.5, 0.4, 0.6, 0.0, path=[[0, 0.5, 0.4], [0.5, 0.5, 0.4], [1, 0.5, 1.4]])],
     "stamp": "NEVER FOUND", "stamp_at": 0.55},
    {"say": take("What began as a huge payday became a story of suspicion and fear."), "bg": "office",
     "props": [P("board", 0.5, 0.42, 1.4), P("question", 0.5, 0.42, 0.4, 0.3)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.4, 0.5, 0.42]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
