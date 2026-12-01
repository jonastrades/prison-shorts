"""Mona Lisa theft visuals from Jonas's animation notes (2026-12-01). Narration is Jonas's, word for word."""
from _vis_common import C, P, build

FB = (0.5, 0.186)
VP = dict(hair="short", hair_color=[40, 30, 25], skin=0)


def mona(at=0.0, **k):
    return P("mona", FB[0], FB[1], 0.5, at, **k)


crowd = [C("civilian", 0.1 + 0.16 * i, scale=0.75, silhouette=True, y=0.9) for i in range(6)]


def make(take):
    return [
        {"say": take("One man stole the Mona Lisa by walking out of the Louvre with it hidden under his clothes."), "bg": "museum_empty",
         "props": [mona(0.0, path=[[0, FB[0], FB[1]], [0.3, FB[0], FB[1]], [0.55, 0.5, 0.5]])],
         "chars": [C("smock", 0.5, **VP, mood="sly", path=[[0, 0.5], [0.55, 0.5], [1, 1.3]])]},
        {"say": take("The theft helped turn the painting into a worldwide obsession."), "bg": "street_night",
         "props": [P("newspaper", 0.3, 0.35, 0.6, 0.0, wobble=6), P("newspaper", 0.7, 0.3, 0.6, 0.25, wobble=6), P("mona", 0.5, 0.55, 0.6, 0.5)],
         "chars": crowd},
        {"say": take("In 1911, former museum worker Vincenzo Peruggia hid inside the Louvre overnight."), "bg": "museum_empty",
         "props": [mona()], "dim": 0.15, "stamp": "1911", "stamp_at": 0.0,
         "chars": [C("civilian", 0.15, **VP, mood="sly", pose="cover", y=0.86)]},
        {"say": take("The next morning, he wore a white smock like the museum staff."), "bg": "museum_empty",
         "props": [mona()],
         "chars": [C("smock", 0.2, mood="neutral"), C("smock", 0.5, **VP, mood="sly"), C("smock", 0.8, mood="neutral", facing="left")]},
        {"say": take("He removed the painting from the wall, concealed it under his smock, and walked outside."), "bg": "museum_empty",
         "props": [mona(0.0, path=[[0, FB[0], FB[1]], [0.25, FB[0], FB[1]], [0.45, 0.5, 0.55]])],
         "chars": [C("smock", 0.5, **VP, mood="sly", pose="hold", path=[[0, 0.5], [0.5, 0.5], [1, 1.3]])]},
        {"say": take("Remarkably, the museum didn’t realize it was missing for a full day."), "bg": "museum_empty",
         "props": [P("calendar", 0.5, 0.48, 0.5, 0.0, text_keys=[[0, "MONDAY"], [0.6, "TUESDAY"]])],
         "chars": [C("guard", 0.2, mood="happy", path=[[0, -0.2], [1, 1.2]])],
         "cam": [[0, 1.4, 0.5, 0.3], [1, 1.0, 0.5, 0.5]]},
        {"say": take("Police even questioned Pablo Picasso during the investigation."), "bg": "office",
         "chars": [C("police", 0.25, mood="angry", pose="point"), C("civilian", 0.72, hair="bald", mood="shock", eyes="wide", facing="left")],
         "props": [P("question", 0.72, 0.2, 0.35, 0.3)], "stamp": "PICASSO?!", "stamp_at": 0.55},
        {"say": take("Two years later, Peruggia tried to sell the painting to an art dealer in Italy."), "bg": "desk",
         "props": [P("mona", 0.5, 0.45, 0.8, 0.2, layer="front")],
         "chars": [C("civilian", 0.15, **VP, mood="sly", pose="point"), C("suit", 0.85, mood="shock", eyes="wide", facing="left")],
         "stamp": "1913", "stamp_at": 0.0},
        {"say": take("The dealer contacted police,"), "bg": "desk",
         "props": [P("phone", 0.6, 0.6, 0.45, layer="front", rattle=True)], "chars": [C("suit", 0.4, mood="sly", pose="hold")]},
        {"say": take("and the Mona Lisa returned to Paris."), "bg": "museum_empty",
         "props": [mona(0.15)], "chars": crowd[:4]},
        {"say": take("By then, news of the theft had made it even more famous."), "bg": "museum_empty",
         "props": [mona(), P("newspaper", 0.2, 0.5, 0.5, 0.2, wobble=6), P("newspaper", 0.8, 0.5, 0.5, 0.35, wobble=6)],
         "chars": crowd, "stamp": "FAMOUS", "stamp_at": 0.6, "cam": [[0, 1.0, 0.5, 0.5], [1, 1.5, 0.5, 0.25]]},
    ]


build("026_mona_lisa_theft_1911.json", make)
