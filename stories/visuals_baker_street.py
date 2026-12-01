"""Baker Street visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "016_baker_street_robbery.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
SHAFT = [0.15, 0.41, 0.19, 0.615, [20, 16, 14], 1]
BORE = {"x0": 0.17, "y": 0.6, "x1": 0.73, "h": 0.03}
HAM = dict(hair="short", hair_color=[70, 50, 35], skin=0)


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
    {"say": take("A man sitting at home accidentally heard robbers talking inside a bank vault."), "bg": "desk",
     "props": [P("radio", 0.66, 0.55, 0.9, layer="front", rattle=True)],
     "chars": [C("civilian", 0.25, **HAM, mood="neutral", react=[[0.4, "shock", "wide", "up"]], alert=[[0.4, 0.7]])],
     "cam": [[0, 1.6, 0.66, 0.55], [0.35, 1.6, 0.66, 0.55], [1, 1.0, 0.5, 0.5]]},
    {"say": take("He called the police."), "bg": "desk",
     "props": [P("phone", 0.62, 0.6, 0.5, layer="front")],
     "chars": [C("civilian", 0.35, **HAM, mood="worried", pose="hold", mouth="open")]},
    {"say": take("But they still couldn’t find the right bank."), "bg": "office",
     "props": [P("citymap", 0.5, 0.42, 1.4), P("question", 0.5, 0.42, 0.4, 0.5)]},
    {"say": take("In 1971, a gang rented a shop in London, two doors from a bank."), "bg": "shops_cut",
     "stamp": "1971", "stamp_at": 0.05,
     "chars": [C("thief", 0.16, y=0.41, scale=0.38, mood="sly", show_at=0.3)],
     "cam": [[0, 1.1, 0.5, 0.3], [1, 1.1, 0.5, 0.33]]},
    {"say": take("From that shop, they dug a tunnel beneath the neighboring restaurant and into the bank’s vault."),
     "bg": "shops_cut", "bore": dict(BORE, until=0.9), "front": [SHAFT],
     "chars": [C("thief", 0.2, y=0.625, scale=0.22, silhouette=True, dig=True, follow_bore=True)]},
    {"say": take("A lookout on a nearby roof communicated with the thieves over a walkie-talkie."), "bg": "roof",
     "props": [P("walkie", 0.68, 0.48, 0.6, 0.2, layer="front", wobble=8)],
     "chars": [C("thief", 0.4, mood="sly", pose="hold")]},
    {"say": take("Somehow, a man listening to his home radio picked up their conversation."), "bg": "desk",
     "props": [P("radio", 0.66, 0.55, 0.9, layer="front", rattle=True)],
     "chars": [C("civilian", 0.25, **HAM, mood="shock", eyes="wide", pose="cover")]},
    {"say": take("He alerted police immediately."), "bg": "office",
     "props": [P("phone", 0.5, 0.55, 0.5, layer="front", rattle=True)],
     "chars": [C("police", 0.25, mood="shock", eyes="wide", alert=[[0.2, 0.6]])]},
    {"say": take("Officers raced around London checking hundreds of banks."), "bg": "office",
     "props": [P("citymap", 0.5, 0.42, 1.4),
               P("police_car", 0.2, 0.3, 0.22, 0.0, layer="front", path=[[0, 0.2, 0.3], [0.5, 0.75, 0.38], [1, 0.3, 0.58]]),
               P("police_car", 0.8, 0.55, 0.22, 0.0, layer="front", path=[[0, 0.8, 0.55], [0.5, 0.35, 0.45], [1, 0.7, 0.25]])],
     "stamp": "HUNDREDS OF BANKS", "stamp_at": 0.6},
    {"say": take("But they couldn’t locate the robbery in time."), "bg": "vault",
     "props": [P("time", 0.82, 0.55, 0.5, 0.0, text_keys=[[0, "..."]], wobble=6)],
     "chars": [C("thief", 0.3, mood="happy", pose="hold", path=[[0, 0.3], [1, -0.3]])]},
    {"say": take("The gang escaped with the loot, though four members were arrested weeks later."), "bg": "street_night",
     "props": [P("moneybag", 0.62, 0.62, 0.45, 0.0)],
     "chars": [C("thief", 0.3, mood="happy", pose="hold"), C("police", 0.85, mood="angry", facing="left", show_at=0.55)],
     "stamp": "4 ARRESTED", "stamp_at": 0.7},
    {"say": take("The most remarkable part?"), "bg": "desk",
     "props": [P("question", 0.5, 0.4, 0.5)]},
    {"say": take("Someone had overheard the crime while it was happening."), "bg": "desk",
     "props": [P("radio", 0.5, 0.5, 1.1, layer="front", rattle=True)],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.4, 0.5, 0.5]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
