"""Colditz glider visuals from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
from _vis_common import C, P, build

ROOF = (0.5, 0.15)


def make(take):
    return [
        {"say": take("Prisoners secretly built an airplane inside a castle."), "bg": "desk",
         "props": [P("glider", 0.5, 0.5, 1.6, 0.0)],
         "chars": [C("soldier", 0.15, mood="sly", scale=0.9), C("soldier", 0.85, mood="happy", scale=0.9, facing="left")],
         "cam": [[0, 1.4, 0.5, 0.5], [1, 1.0, 0.5, 0.5]]},
        {"say": take("Their escape plan was almost ready, until the war ended before they could try it."), "bg": "castle",
         "cam": [[0, 1.6, 0.5, 0.2], [1, 1.0, 0.5, 0.5]], "stamp": "WAR OVER", "stamp_at": 0.75},
        {"say": take("During World War Two, Colditz Castle in Germany held Allied prisoners who had repeatedly attempted escapes."),
         "bg": "castle", "stamp": "WW2", "stamp_at": 0.05},
        {"say": take("The walls and guards made getting out extremely difficult."), "bg": "castle",
         "chars": [C("rebel", 0.2, mood="angry"), C("rebel", 0.8, mood="angry", facing="left")]},
        {"say": take("Two prisoners decided they needed to fly over them."), "bg": "castle",
         "props": [P("glider", 0.5, 0.1, 0.6, 0.45, path=[[0.45, 0.3, 0.12], [1, 0.8, 0.08]])],
         "chars": [C("soldier", 0.3, mood="sly", pose="point"), C("soldier", 0.7, mood="happy", pose="up", facing="left")]},
        {"say": take("In a hidden attic, they constructed a glider using wooden bed boards and sleeping bags."), "bg": "desk",
         "props": [P("wood", 0.25, 0.75, 0.5, 0.0, layer="front"), P("wood", 0.75, 0.75, 0.5, 0.15, layer="front"),
                   P("glider", 0.5, 0.45, 1.4, 0.45)],
         "chars": [C("soldier", 0.2, mood="happy", pose="hold"), C("soldier", 0.8, mood="happy", pose="hold", facing="left")]},
        {"say": take("To launch it, they planned to use a bathtub filled with concrete as a counterweight."), "bg": "desk",
         "props": [P("bathtub", 0.5, 0.7, 0.9, 0.1, layer="front"), P("glider", 0.5, 0.3, 0.9, 0.0)],
         "stamp": "BATHTUB?!", "stamp_at": 0.5},
        {"say": take("But the war ended before they could test their creation."), "bg": "castle",
         "props": [P("calendar", 0.5, 0.6, 0.6, 0.0, text_keys=[[0, "1944"], [0.5, "1945"]])], "stamp": "WAR OVER", "stamp_at": 0.6},
        {"say": take("The glider never flew."), "bg": "desk", "dim": 0.4,
         "props": [P("glider", 0.5, 0.5, 1.5)]},
        {"say": take("Decades later, in 2012, a replica was launched from the same roof, and it worked."), "bg": "castle",
         "props": [P("glider", ROOF[0], ROOF[1], 0.6, 0.15, path=[[0.15, 0.5, 0.15], [1, 1.2, 0.6]], rot_keys=[[0, -8]])],
         "stamp": "2012", "stamp_at": 0.0},
        {"say": take("The prisoners’ wild idea had been possible after all."), "bg": "castle",
         "props": [P("glider", 0.3, 0.3, 0.5, 0.0, path=[[0, 0.2, 0.3], [1, 0.9, 0.5]], rot_keys=[[0, -8]])],
         "cam": [[0, 1.0, 0.5, 0.5], [1, 1.15, 0.6, 0.45]]},
    ]


build("028_colditz_glider.json", make)
