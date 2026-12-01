"""Fortaleza bank tunnel visuals rebuilt from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent / "queue" / "021_fortaleza_bank_tunnel.json"
st = json.loads(F.read_text())
old = st["scenes"]
full = " ".join(s["say"] for s in old)
GY = 0.41  # ground (view)
SHAFT = [0.16, GY, 0.2, 0.62, [20, 16, 14], 1]
BORE = {"x0": 0.18, "y": 0.6, "x1": 0.75, "h": 0.03}
SURF = [[0, 1.25, 0.5, 0.33], [1, 1.3, 0.5, 0.33]]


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


def dirt_truck(a=0.0, b=1.0):
    return [P("lorry", 0.3, GY - 0.04, 0.55, 0.0, rattle=True, path=[[a, 0.22, GY - 0.04], [b, 1.2, GY - 0.04]]),
            P("dirt", 0.27, GY - 0.085, 0.3, 0.0, path=[[a, 0.18, GY - 0.085], [b, 1.16, GY - 0.085]])]


bulbs = [P("bulb", 0.3 + 0.1 * i, 0.585, 0.08, 0.25 + 0.1 * i) for i in range(5)]
scenes = [
    {"say": take("A lawn company kept hauling dirt away from a house for months."), "bg": "fortaleza_cut",
     "props": dirt_truck(0.2, 1.0), "cam": SURF},
    {"say": take("It looked like ordinary business."), "bg": "fortaleza_cut",
     "props": [P("turf", 0.3, GY - 0.035, 0.28)],
     "chars": [C("civilian", 0.5, y=GY, scale=0.3, mood="happy", path=[[0, 0.75], [1, 0.4]], facing="left")], "cam": SURF},
    {"say": take("In reality, the workers were digging into a bank."), "bg": "fortaleza_cut",
     "bore": dict(BORE, until=0.95), "front": [SHAFT],
     "chars": [C("thief", 0.2, y=0.625, scale=0.2, silhouette=True, dig=True, follow_bore=True)],
     "cam": [[0, 1.25, 0.5, 0.33], [0.35, 1.0, 0.5, 0.5], [1, 1.0, 0.5, 0.5]]},
    {"say": take("In 2005, a business selling artificial lawns opened near Brazil’s central bank."), "bg": "fortaleza_cut",
     "props": [P("turf", 0.3, GY - 0.035, 0.28, 0.3)], "stamp": "2005", "stamp_at": 0.05, "cam": SURF},
    {"say": take("Trucks regularly carried soil away from the property, which seemed reasonable for a landscaping business."),
     "bg": "fortaleza_cut", "props": dirt_truck(0.1, 0.5) + [P("turf", 0.3, GY - 0.035, 0.28, 0.55)], "cam": SURF},
    {"say": take("But beneath the house, a gang was secretly digging."), "bg": "fortaleza_cut",
     "bore": dict(BORE, x1=0.4, until=0.95), "front": [SHAFT],
     "chars": [C("thief", 0.2, y=0.625, scale=0.2, silhouette=True, dig=True, follow_bore=True)],
     "cam": [[0, 1.4, 0.3, 0.55], [1, 1.4, 0.35, 0.55]]},
    {"say": take("Over three months, they built a long tunnel beneath the street, complete with lights and air conditioning."),
     "bg": "fortaleza_cut", "bore": dict(BORE, until=0.6), "front": [SHAFT],
     "props": bulbs + [P("calendar", 0.5, 0.82, 0.45, 0.0, text_keys=[[0, "MONTH 1"], [0.33, "MONTH 2"], [0.66, "MONTH 3"]])]},
    {"say": take("It led directly toward the bank vault."), "bg": "fortaleza_cut",
     "bore": dict(BORE, until=0.0), "front": [SHAFT], "props": [dict(b, at=0) for b in bulbs],
     "cam": [[0, 1.0, 0.5, 0.5], [1, 1.6, 0.75, 0.6]]},
    {"say": take("One weekend, the thieves broke into the vault and carried out roughly three and a half tons of cash."), "bg": "vault",
     "props": [P("money", 0.2 + 0.15 * (i % 5), 0.6 + 0.08 * (i // 5), 0.4, 0.0, layer="front",
                 path=[[0, 0.2 + 0.15 * (i % 5), 0.6 + 0.08 * (i // 5)], [0.3 + 0.06 * i, 0.2 + 0.15 * (i % 5), 0.6 + 0.08 * (i // 5)], [0.45 + 0.06 * i, -0.3, 0.75]])
               for i in range(10)],
     "chars": [C("thief", 0.85, silhouette=True, pose="hold", facing="left")],
     "stamp": "3.5 TONS OF CASH", "stamp_at": 0.6},
    {"say": take("Some were later arrested,"), "bg": "street_night",
     "props": [P("handcuffs", 0.4, 0.3, 0.6, 0.3)],
     "chars": [C("thief", 0.35, mood="worried", pose="up"), C("police", 0.75, mood="angry", facing="left")]},
    {"say": take("but most of the money was never recovered."), "bg": "black",
     "props": [P("money", 0.5, 0.45, 0.9, 0.0, path=[[0, 0.5, 0.45], [0.3, 0.5, 0.45], [1, 0.5, 1.4]])],
     "stamp": "NEVER FOUND", "stamp_at": 0.5},
    {"say": take("The fake lawn business had been hiding one of Brazil’s most extraordinary bank robberies."), "bg": "fortaleza_cut",
     "bore": dict(BORE, until=0.0), "front": [SHAFT], "props": [P("turf", 0.3, GY - 0.035, 0.28)] + [dict(b, at=0) for b in bulbs],
     "cam": [[0, 1.25, 0.5, 0.33], [1, 1.0, 0.5, 0.5]]},
]
spoken = " ".join(s["say"] for s in scenes)
assert spoken == full, (spoken, full)
for s in scenes:
    s["animation"] = next((o.get("animation", "") for o in old if s["say"] in o["say"] or o["say"] in s["say"]), "")
st["scenes"] = scenes
st["visuals"] = "v4-jonas-guide"
F.write_text(json.dumps(st, indent=1))
print("ok", len(scenes))
