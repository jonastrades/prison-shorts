"""Paleokostas double helicopter escape visuals from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
from _vis_common import C, P, build


def heli(keys, rider_from=None, hs=1.0):
    """Helicopter following keys [[f,x,y]...] with a rope ladder hanging under it; optional rider on the ladder."""
    lad = [[f, x - 0.032 * hs, y + 0.172 * hs] for f, x, y in keys]
    out = {"props": [P("ladder_rope", keys[0][1], keys[0][2], 1.0 * hs, 0.0, path=lad),
                     P("helicopter", keys[0][1], keys[0][2], hs, 0.0, rattle=True, path=keys)], "chars": []}
    if rider_from is not None:
        rid = [[f, x - 0.032 * hs, y + 0.30 * hs] for f, x, y in keys if f >= rider_from]
        out["chars"].append(C("prisoner", rid[0][1], silhouette=True, pose="up", scale=0.45, path=[[0, rid[0][1], rid[0][2]]] + rid))
    return out


def make(take):
    a = heli([[0, -0.3, 0.2], [0.45, 0.5, 0.25], [0.6, 0.5, 0.25], [1, 1.3, 0.05]], rider_from=0.6)
    b = heli([[0, 1.3, 0.2], [0.5, 0.5, 0.25], [1, 0.5, 0.25]])
    c = heli([[0, -0.3, 0.15], [0.4, 0.5, 0.25], [0.65, 0.5, 0.25], [1, 1.3, 0.05]], rider_from=0.65)
    d = heli([[0, 0.5, 0.25], [0.3, 0.5, 0.25], [1, -0.4, 0.05]], rider_from=0.0)
    return [
        {"say": take("Imagine watching a helicopter fly into a maximum-security prison and carry a prisoner away."), "bg": "yard", **a},
        {"say": take("Now imagine it happening at the same prison again."), "bg": "yard", **b, "stamp": "AGAIN?", "stamp_at": 0.6},
        {"say": take("In 2006, Vassilis Paleokostas was being held in a prison in Greece."), "bg": "cell",
         "chars": [C("prisoner", 0.5, mood="sly", hair="short", hair_color=[50, 40, 30])], "stamp": "2006", "stamp_at": 0.05},
        {"say": take("A helicopter swooped over the yard, lowered a rope ladder, and carried him away."), "bg": "yard", **c,
         "alarm": [0.5, 1.0]},
        {"say": take("Two years later, police recaptured him and returned him to the very same prison."), "bg": "prison_gate",
         "props": [P("calendar", 0.2, 0.25, 0.5, 0.0, text_keys=[[0, "2006"], [0.3, "2007"], [0.55, "2008"]])],
         "chars": [C("prisoner", 0.45, mood="angry", path=[[0, 1.2], [1, 0.45]], facing="left"),
                   C("police", 0.65, mood="sly", path=[[0, 1.4], [1, 0.68]], facing="left")]},
        {"say": take("Security was tightened."), "bg": "yard",
         "chars": [C("guard", 0.2 + 0.2 * i, mood="angry", show_at=0.1 * i, scale=0.9) for i in range(4)]},
        {"say": take("Surely they wouldn’t let him escape the same way twice."), "bg": "yard",
         "chars": [C("guard", 0.5, mood="happy", pose="hips")], "props": [P("question", 0.5, 0.2, 0.35, 0.4)]},
        {"say": take("Then, in 2009, the guards heard helicopter blades overhead again."), "bg": "yard",
         "chars": [C("guard", 0.3, mood="shock", eyes="wide", pose="up", react=[[0, "neutral"], [0.3, "shock", "wide", "up"]], alert=[[0.3, 0.7]]),
                   C("guard", 0.7, mood="shock", eyes="wide", pose="up", facing="left", react=[[0, "neutral"], [0.35, "shock", "wide", "up"]])],
         "stamp": "2009", "stamp_at": 0.0},
        {"say": take("Same prison."), "bg": "prison_gate"},
        {"say": take("Same escape partner."), "bg": "yard",
         "chars": [C("prisoner", 0.35, mood="sly"), C("prisoner", 0.65, mood="sly", facing="left", hair="curly")]},
        {"say": take("Another helicopter."), "bg": "yard", **b},
        {"say": take("And once again, Paleokostas got away."), "bg": "yard", **d, "stamp": "TWICE", "stamp_at": 0.6},
    ]


build("027_paleokostas_helicopter_twice.json", make)
