"""Steven Russell visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "012_steven_russell_fake_death.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
SR = dict(hair="short", hair_color=[120, 90, 60], skin=0)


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
    {"say": take("A prisoner convinced the authorities he was dying."), "bg": "hospital",
     "props": [P("chart", 0.72, 0.48, 0.8, 0.1, layer="front", text_keys=[[0, ""], [0.45, "DYING"]])],
     "chars": [C("prisoner", 0.3, **SR, mood="worried", eyes="closed", pose="cover")],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.2, 0.6, 0.5]]},
    {"say": take("Then he made a phone call claiming he was already dead."), "bg": "hospital",
     "props": [P("chart", 0.25, 0.4, 0.6, 0.0, text_keys=[[0, "DECEASED"]]), P("phone", 0.66, 0.5, 0.4, 0.3, layer="front")],
     "chars": [C("scrubs", 0.6, **SR, mood="sly", pose="hold", mouth="open", facing="left")],
     "stamp": "DEAD?", "stamp_at": 0.6},
    {"say": take("Steven Russell was a Texas con man known for repeatedly escaping custody."), "bg": "cell",
     "chars": [C("prisoner", 0.5, **SR, mood="sly", pose="hips", path=[[0, 0.5], [0.5, 0.5], [1, 1.3]])],
     "stamp": "STEVEN RUSSELL", "stamp_at": 0.1},
    {"say": take("During one earlier escape, he walked out wearing medical scrubs he’d dyed to resemble a doctor’s uniform."),
     "bg": "corridor",
     "chars": [C("scrubs", 0.2, **SR, mood="happy", path=[[0, -0.2], [1, 1.2]]),
               C("guard", 0.78, mood="neutral", facing="left", react=[[0.5, "happy", "closed", "down"]])]},
    {"say": take("When he was locked up again,"), "bg": "cell", "props": [P("handcuffs", 0.5, 0.18, 0.6)],
     "chars": [C("prisoner", 0.5, **SR, mood="angry")]},
    {"say": take("he falsified medical records to make it look as if he had a terminal illness."), "bg": "desk",
     "props": [P("chart", 0.3, 0.5, 0.8, 0.0), P("chart", 0.5, 0.48, 0.8, 0.25), P("chart", 0.7, 0.5, 0.8, 0.5, text_keys=[[0, "TERMINAL"]])],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.7, 0.5]]},
    {"say": take("Officials moved him to a nursing home because they believed he was close to death."), "bg": "street_night",
     "props": [P("van", 0.5, 0.74, 1.4, 0.0, rattle=True, path=[[0, -0.5, 0.74], [0.6, 0.5, 0.74]])],
     "chars": [C("guard", 0.85, mood="worried", facing="left")]},
    {"say": take("Then Russell called the prison, posed as a doctor, and reported that Steven Russell had died."), "bg": "hospital",
     "props": [P("phone", 0.62, 0.52, 0.4, 0.0, layer="front")],
     "chars": [C("scrubs", 0.5, **SR, mood="sly", pose="hold", mouth="open", react=[[0.6, "happy", "closed", "hold"]])]},
    {"say": take("For a time, the story worked."), "bg": "office",
     "props": [P("chart", 0.5, 0.42, 0.9, 0.0, text_keys=[[0, "RUSSELL"]])],
     "stamp": "DECEASED", "stamp_at": 0.4},
    {"say": take("But he was soon caught again"), "bg": "street_night",
     "props": [P("police_car", 0.7, 0.76, 1.2, 0.0, rattle=True, path=[[0, 1.5, 0.76], [0.4, 0.7, 0.76]])],
     "chars": [C("scrubs", 0.25, **SR, mood="shock", eyes="wide", pose="up", react=[[0, "sly"], [0.35, "shock", "wide", "up"]])]},
    {"say": take("and eventually received a 144-year sentence."), "bg": "cell",
     "chars": [C("prisoner", 0.5, **SR, mood="worried")], "stamp": "144 YEARS", "stamp_at": 0.4},
    {"say": take("His strangest escape involved convincing the prison he no longer existed."), "bg": "office",
     "props": [P("chart", 0.42, 0.45, 0.9, 0.0, text_keys=[[0, "DECEASED"]]), P("question", 0.75, 0.25, 0.35, 0.4)],
     "chars": [C("scrubs", 0.8, **SR, mood="sly", facing="left", show_at=0.55)]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
