"""Yoshie Shiratori visuals from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
from _vis_common import C, P, build

YS = dict(hair="short", hair_color=[25, 22, 20], skin=0)
DOOR = P("door_slot", 0.5, 0.5, 1.9, layer="front")
SLOT_Y = 0.5 + (322 - 250) / 500 * 1.9 * 500 / 1920


def make(take):
    return [
        {"say": take("A Japanese prisoner escaped four times."), "bg": "cell",
         "props": [P("lock_open", 0.2 + 0.2 * i, 0.3, 0.3, 0.1 + 0.15 * i) for i in range(4)],
         "chars": [C("prisoner", 0.5, **YS, mood="sly", y=0.9)], "stamp": "4 ESCAPES", "stamp_at": 0.75},
        {"say": take("On one occasion, his most unlikely escape tool was something served with dinner: miso soup."), "bg": "cell",
         "props": [dict(DOOR), P("soup", 0.5, 0.82, 0.6, 0.55, layer="front")], "cam": [[0, 1.0, 0.5, 0.5], [1, 1.3, 0.5, 0.7]]},
        {"say": take("In 1936, Yoshie Shiratori escaped his first prison after picking a cell lock with wire."), "bg": "cell_block",
         "props": [P("lock_open", 0.7, 0.4, 0.45, 0.5)],
         "chars": [C("prisoner", 0.35, **YS, mood="sly", pose="hold")], "stamp": "1936", "stamp_at": 0.0},
        {"say": take("At another prison, he climbed a wall and got out through a skylight."), "bg": "yard",
         "chars": [C("prisoner", 0.5, **YS, silhouette=True, pose="up", scale=0.8, path=[[0, 0.5, 0.836], [0.7, 0.5, 0.39], [1, 0.8, 0.39]])]},
        {"say": take("Authorities then sent him to an extremely cold prison, where they used special restraints."), "bg": "snow_prison",
         "props": [P("handcuffs", 0.5, 0.25, 0.6, 0.4)], "chars": [C("prisoner", 0.5, **YS, mood="worried", scale=0.9)]},
        {"say": take("But Shiratori noticed the bolts on his door."), "bg": "cell",
         "props": [dict(DOOR), P("rusty_bolt", 0.5, 0.36, 0.4, 0.0, layer="front")],
         "cam": [[0, 1.0, 0.5, 0.5], [1, 1.6, 0.5, 0.38]]},
        {"say": take("Every day, he put salty miso soup on them until they corroded."), "bg": "cell",
         "props": [dict(DOOR), P("rusty_bolt", 0.5, 0.36, 0.4, 0.45, layer="front"), P("soup", 0.3, 0.75, 0.5, 0.0, layer="front"),
                   P("calendar", 0.8, 0.75, 0.4, 0.0, layer="front", text_keys=[[0, "DAY 1"], [0.3, "DAY 30"], [0.6, "DAY 90"]])]},
        {"say": take("Then he slipped out through the narrow food hatch."), "bg": "cell",
         "props": [P("stretch", 0.3, SLOT_Y - 0.049, 1.3, 0.0, path=[[0, 0.0, SLOT_Y - 0.049], [1, 1.0, SLOT_Y - 0.049]]), dict(DOOR)],
         "cam": [[0, 1.3, 0.55, SLOT_Y], [1, 1.3, 0.6, SLOT_Y]]},
        {"say": take("After his fourth escape, a police officer offered him a cigarette, and Shiratori reportedly turned himself in."),
         "bg": "street_night",
         "props": [P("cigarette", 0.5, 0.48, 0.4, 0.2, layer="front")],
         "chars": [C("prisoner", 0.3, **YS, mood="worried", react=[[0.6, "happy", "closed", "down"]]),
                   C("police", 0.72, mood="happy", pose="point", facing="left")]},
        {"say": take("Four escapes, and a surprising moment of kindness helped bring them to an end."), "bg": "street_night",
         "props": [P("cigarette", 0.5, 0.45, 1.0)], "stamp": "KINDNESS", "stamp_at": 0.6},
    ]


build("029_yoshie_shiratori_miso.json", make)
