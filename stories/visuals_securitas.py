"""Securitas depot visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "017_securitas_depot_2006.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
MGR = dict(hair="short", hair_color=[90, 70, 50], skin=0)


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


def cash(n, at0=0.1, step=0.08):
    return [P("money", 0.2 + 0.15 * (i % 5), 0.5 + 0.08 * (i // 5), 0.4, at0 + step * i, layer="front") for i in range(n)]


scenes = [
    {"say": take("A man was pulled over by what looked like the police."), "bg": "street_night",
     "props": [P("mirror", 0.5, 0.3, 1.0, layer="front"), P("car", 0.4, 0.75, 1.2),
               P("police_car", 0.75, 0.75, 1.2, 0.0, path=[[0, 1.4, 0.75], [0.5, 0.9, 0.75]])],
     "alarm": [0.3, 1.0]},
    {"say": take("By the next day, thieves had taken fifty-three million pounds from the place he managed."), "bg": "vault",
     "props": [P("lorry", 0.5, 0.72, 1.4)] + cash(8),
     "stamp": "£53 MILLION", "stamp_at": 0.6},
    {"say": take("The man managed a cash depot in Kent, England."), "bg": "depot_night",
     "chars": [C("suit", 0.25, **MGR, mood="neutral", pose="hips", y=0.9)]},
    {"say": take("One evening, men pretending to be police stopped him on his way home and kidnapped him."), "bg": "street_night",
     "props": [P("car", 0.3, 0.76, 1.2), P("police_car", 0.75, 0.76, 1.2)],
     "chars": [C("suit", 0.45, **MGR, mood="shock", eyes="wide", pose="up", react=[[0, "neutral"], [0.3, "shock", "wide", "up"]]),
               C("police", 0.7, silhouette=True, pose="point", facing="left", show_at=0.15),
               C("police", 0.88, silhouette=True, facing="left", show_at=0.3)],
     "stamp": "FAKE COPS", "stamp_at": 0.65},
    {"say": take("They also took his wife and young son hostage."), "bg": "house_night",
     "chars": [C("dress", 0.35, hair="long", hair_color=[120, 80, 50], silhouette=True, pose="cover"),
               C("civilian", 0.55, silhouette=True, scale=0.75, pose="cover")]},
    {"say": take("With his family threatened, the manager helped the gang enter the depot."), "bg": "depot_night",
     "props": [P("key", 0.5, 0.55, 0.4, 0.3, layer="front")],
     "chars": [C("suit", 0.35, **MGR, mood="worried", y=0.9, path=[[0, 0.15], [0.6, 0.42]]),
               C("thief", 0.8, silhouette=True, facing="left", y=0.9)]},
    {"say": take("Inside, they loaded a truck with bundles of cash."), "bg": "vault",
     "props": [P("lorry", 0.5, 0.72, 1.4)] + cash(10, 0.05, 0.08),
     "chars": [C("thief", 0.15, silhouette=True, pose="hold"), C("thief", 0.85, silhouette=True, pose="hold", facing="left")]},
    {"say": take("They took fifty-three million pounds"), "bg": "vault",
     "props": [P("lorry", 0.5, 0.72, 1.4)] + cash(10, 0.0, 0.0), "stamp": "£53 MILLION", "stamp_at": 0.3},
    {"say": take("and left more than a hundred million behind because the vehicle was full."), "bg": "vault",
     "props": [P("lorry", 0.5, 0.72, 1.4, 0.0, path=[[0, 0.5, 0.72], [0.5, 0.5, 0.72], [1, 1.4, 0.72]])] + cash(10, 0.0, 0.0),
     "stamp": "TRUCK FULL", "stamp_at": 0.25},
    {"say": take("The family returned safely, and police eventually caught several members of the gang."), "bg": "house_night",
     "chars": [C("dress", 0.3, hair="long", hair_color=[120, 80, 50], mood="happy"), C("civilian", 0.47, mood="happy", scale=0.75),
               C("suit", 0.64, **MGR, mood="happy", facing="left"), C("police", 0.88, mood="sly", facing="left", show_at=0.6)]},
    {"say": take("But more than thirty million pounds was never recovered."), "bg": "black",
     "props": [P("money", 0.5, 0.45, 0.9, 0.0, path=[[0, 0.5, 0.45], [0.4, 0.5, 0.45], [1, 0.5, 1.4]])],
     "stamp": "£30M+ MISSING", "stamp_at": 0.45},
    {"say": take("The robbers got into a high-security cash depot by first targeting the one person who could open it."),
     "bg": "depot_night",
     "props": [P("key", 0.45, 0.6, 0.35, 0.4, layer="front")],
     "chars": [C("suit", 0.5, **MGR, mood="worried", y=0.9, pose="hold")],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.4, 0.5, 0.55]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
