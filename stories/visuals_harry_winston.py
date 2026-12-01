"""Harry Winston heist visuals from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
from _vis_common import C, P, build

WIG = [dict(hair="long", hair_color=[200, 160, 70]), dict(hair="long", hair_color=[60, 40, 30]), dict(hair="long", hair_color=[150, 60, 40])]


def gang(enter=True, mood="sly"):
    out = []
    for i in range(4):
        x = 0.15 + 0.23 * i
        k = dict(WIG[i]) if i < 3 else {}
        c = C("dress" if i < 3 else "thief", x, mood=mood, scale=0.95, **k)
        if enter:
            c["path"] = [[0, x - 1.0], [0.5 + 0.1 * i, x]]
        out.append(c)
    return out


def make(take):
    return [
        {"say": take("Four people walked into a luxury jewelry store in Paris."), "bg": "jewelry_store", "chars": gang()},
        {"say": take("Three were men disguised as women."), "bg": "jewelry_store", "chars": gang(False), "stamp": "DISGUISED", "stamp_at": 0.4},
        {"say": take("But the disguises weren’t the only secret the robbers had."), "bg": "jewelry_store",
         "chars": [C("guard", 0.5, mood="sly", silhouette=False)], "props": [P("question", 0.5, 0.18, 0.4, 0.3)], "dim": 0.4},
        {"say": take("In 2008, the Harry Winston store held millions of euros in diamonds and other jewelry."), "bg": "jewelry_store",
         "props": [P("jewels", 0.3, 0.4, 0.6, 0.2), P("diamond", 0.7, 0.38, 0.4, 0.35), P("ring", 0.5, 0.3, 0.4, 0.5)],
         "stamp": "2008", "stamp_at": 0.0},
        {"say": take("Four robbers entered, and some were wearing wigs and dresses."), "bg": "jewelry_store", "chars": gang()},
        {"say": take("They pulled out guns and began calling employees by their actual names."), "bg": "jewelry_store",
         "chars": [C("dress", 0.18, mood="angry", pose="point", **WIG[0]),
                   C("suit", 0.6, mood="shock", eyes="wide", pose="up", facing="left", alert=[[0.45, 0.7]]),
                   C("suit", 0.85, mood="shock", eyes="wide", pose="up", facing="left", hair="long", alert=[[0.6, 0.85]])],
         "props": [P("question", 0.72, 0.15, 0.35, 0.6)]},
        {"say": take("That was no lucky guess: a security guard had been secretly helping the gang."), "bg": "jewelry_store",
         "chars": [C("guard", 0.5, mood="sly", scale=1.2)], "dim": 0.2, "stamp": "INSIDER", "stamp_at": 0.6,
         "cam": [[0, 1.0, 0.5, 0.5], [1, 1.4, 0.5, 0.35]]},
        {"say": take("The robbers left with jewelry worth about eighty-five million euros."), "bg": "street_night",
         "props": [P("jewels", 0.5, 0.35, 0.6, 0.0, wobble=8)],
         "chars": [C("dress", 0.3, mood="happy", path=[[0, 0.3], [1, 1.3]], **WIG[1])], "stamp": "€85 MILLION", "stamp_at": 0.5},
        {"say": take("Years later, police recovered some of the jewels hidden inside a drainpipe and arrested members of the gang."),
         "bg": "street_night",
         "props": [P("drainpipe", 0.35, 0.5, 1.4), P("jewels", 0.35, 0.8, 0.45, 0.35, layer="front", path=[[0.35, 0.35, 0.6], [0.6, 0.35, 0.82]])],
         "chars": [C("police", 0.72, mood="shock", eyes="wide", facing="left", react=[[0.6, "happy", "open", "point"]])],
         "stamp": "FOUND", "stamp_at": 0.7},
        {"say": take("The disguises helped them enter, but an insider had given them something even more valuable: information."),
         "bg": "jewelry_store", "chars": [C("guard", 0.5, mood="sly", scale=1.2)], "stamp": "INFORMATION", "stamp_at": 0.75,
         "cam": [[0, 1.0, 0.5, 0.5], [1, 1.5, 0.5, 0.3]]},
    ]


build("030_harry_winston_disguise.json", make)
