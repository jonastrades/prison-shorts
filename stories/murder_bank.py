"""Murder-case Shorts (v2 style, ~45 s). Cartoon-safe: no gore, no methods.
Focus: the mystery, the cat-and-mouse, and the one mistake that caught them.
Run: python stories/murder_bank.py  -> writes stories/drafts/<id>.json"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def C(outfit, x, **k):
    d = {"outfit": outfit, "x": x}
    d.update(k)
    return d


def P(kind, x, y, scale=0.6, at=0.0, **k):
    d = {"kind": kind, "x": x, "y": y, "scale": scale, "at": at}
    d.update(k)
    return d


def punch(at, zoom, fx, fy, hold=1):
    return [[0, 1.0, 0.5, 0.5], [at, 1.0, 0.5, 0.5], [min(1, at + 0.15), zoom, fx, fy], [1, zoom, fx, fy]]


def S(say, bg, chars=(), props=(), **k):
    d = {"say": say, "bg": bg, "chars": list(chars), "props": list(props)}
    d.update(k)
    return d


# ---------------------------------------------------------------- BTK
RADER = dict(hair="short", hair_color=[90, 70, 50], skin=0)
COP = dict(skin=2)
btk = {
    "id": "m01_btk",
    "kind": "murder",
    "title": "He Asked Police One Question. Big Mistake.",
    "description": "Dennis Rader, the BTK killer, taunted Wichita police for decades. In 2005 he asked if a floppy disk could be traced. Police said no. The disk's hidden data led straight to him.",
    "tags": ["btk", "dennis rader", "true crime", "solved case", "floppy disk"],
    "sources": ["Wichita Eagle, 2005", "Sedgwick County court records, 2005", "Kansas Bureau of Investigation"],
    "scenes": [
        S("A serial killer asked the police one question. Their answer caught him.", "office",
          [C("suit", 0.3, **RADER, mood="sly", pose="hold", facing="right"),
           C("agent", 0.72, **COP, mood="sly", facing="left", react=[[0.55, "sly", "open", "point"]])],
          [P("floppy", 0.3, 0.55, 0.35, 0.1, wobble=0)],
          cam=punch(0.5, 1.4, 0.72, 0.4)),
        S("For thirty years, the BTK killer haunted Wichita, Kansas.", "street_night",
          [C("civilian", 0.3, skin=1, mood="worried", freeze=[[0.3, 0.8]], alert=[[0.3, 0.6]]),
           C("civilian", 0.7, skin=3, hair="long", hair_color=[60, 40, 30], mood="shock", eyes="wide", facing="left")],
          [P("newspaper", 0.5, 0.3, 0.55, 0.15, path=[[0, 0.5, -0.2], [0.3, 0.5, 0.3]])]),
        S("Worse, he mailed police letters and puzzles, mocking them.", "fbi_office",
          [C("agent", 0.55, **COP, mood="angry", pose="hips",
             react=[[0, "neutral"], [0.45, "angry", "open", "hips"]], alert=[[0.45, 0.7]])],
          [P("envelope", 0.15, 0.3, 0.4, 0.0, path=[[0, -0.2, 0.2], [0.3, 0.2, 0.32]]),
           P("envelope", 0.85, 0.3, 0.4, 0.25, path=[[0.25, 1.2, 0.2], [0.55, 0.8, 0.3]]),
           P("question", 0.5, 0.2, 0.4, 0.65)], shake=False),
        S("Then... he went silent. For thirteen years.", "fbi_office",
          [C("agent", 0.5, **COP, mood="worried", pose="down", freeze=[[0.2, 1.0]])],
          [], stamp="13 YEARS", stamp_at=0.55, cam=punch(0.1, 1.3, 0.5, 0.4)),
        S("But in 2004 he came back. He missed the attention.", "office",
          [C("suit", 0.45, **RADER, mood="sly", pose="up", react=[[0, "neutral"], [0.4, "sly", "open", "up"]])],
          [P("envelope", 0.75, 0.35, 0.4, 0.35, rattle=True)]),
        S("So he asked police: if I send a floppy disk, can you trace it? Be honest.", "office",
          [C("suit", 0.35, **RADER, mood="worried", pose="hold", facing="right")],
          [P("floppy", 0.35, 0.58, 0.35, 0.0)],
          bubble={"who": 0, "text": "Be honest.", "at": 0.6, "until": 1.0}),
        S("Police answered him in a newspaper ad: Rex, it will be okay.", "fbi_office",
          [C("agent", 0.65, **COP, mood="sly", pose="point", facing="left",
             react=[[0.6, "sly", "closed", "point"]])],
          [P("newspaper", 0.28, 0.4, 0.55, 0.0)],
          bubble={"who": 0, "text": "Totally safe!", "at": 0.6, "until": 1.0}),
        S("He believed them. He mailed the disk.", "street_night",
          [C("suit", 0.3, **RADER, mood="sly", pose="point")],
          [P("floppy", 0.45, 0.5, 0.3, 0.2, path=[[0.2, 0.42, 0.5], [0.9, 1.3, 0.3]])]),
        S("Hidden inside the file: Christ Lutheran Church. Last edited by... Dennis.", "fbi_office",
          [C("agent", 0.7, **COP, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral", "open", "hold"], [0.6, "shock", "wide", "up"]], alert=[[0.6, 0.9]])],
          [P("floppy", 0.3, 0.45, 0.5, 0.0), P("magnifier", 0.32, 0.42, 0.5, 0.15,
             path=[[0.15, 0.1, 0.6], [0.55, 0.32, 0.42]])],
          stamp="DENNIS", stamp_at=0.7, cam=punch(0.45, 1.35, 0.32, 0.45)),
        S("One search later: Dennis Rader. The church council president.", "office",
          [C("suit", 0.4, **RADER, mood="shock", eyes="wide", pose="up", alert=[[0.5, 0.9]],
             react=[[0, "sly"], [0.5, "shock", "wide", "up"]]),
           C("police", 1.2, mood="angry", pose="point", facing="left", path=[[0.2, 1.2], [0.5, 0.75]])],
          [], flash=[0.5], shake=True),
        S("Ten life sentences. He fooled police for thirty years. Then he trusted them once.", "cell",
          [C("prisoner", 0.5, **RADER, mood="worried", tag="BTK")],
          [P("floppy", 0.22, 0.3, 0.3, 0.5)],
          stamp="CAUGHT", stamp_at=0.2, cam=[[0, 1.0, 0.5, 0.5], [0.6, 1.0, 0.5, 0.5], [1, 1.6, 0.22, 0.3]]),
    ],
}

# ---------------------------------------------------------------- Crippen
CRIP = dict(hair="bald", skin=0)
ETHEL = dict(hair="long", hair_color=[70, 45, 30], skin=0)
crippen = {
    "id": "m02_crippen",
    "kind": "murder",
    "title": "He Escaped Across the Ocean. A Telegram Beat Him.",
    "description": "In 1910 Dr Hawley Crippen fled London by ship after his wife vanished, with his lover disguised as a boy. The captain got suspicious and sent a wireless message, the first time wireless helped catch a murder suspect.",
    "tags": ["dr crippen", "1910", "true crime", "solved case", "scotland yard"],
    "sources": ["The Times, July 1910", "UK National Archives, Crippen case files", "Old Bailey trial, October 1910"],
    "scenes": [
        S("This man ran across an ocean to escape. A brand new invention caught him first.", "bay_night",
          [], [P("ship", 0.5, 0.62, 1.1, 0.0, rattle=True, path=[[0, 0.3, 0.62], [1, 0.7, 0.62]]),
               P("telegraph", 0.8, 0.25, 0.4, 0.55)], cam=punch(0.5, 1.3, 0.7, 0.4)),
        S("London, 1910. Doctor Crippen's wife suddenly vanished.", "office",
          [C("suit", 0.4, **CRIP, mood="sly", pose="hips"),
           C("dress", 0.75, skin=1, hair="curly", hair_color=[30, 20, 20], mood="neutral", facing="left",
             path=[[0.4, 0.75], [0.7, 1.4]])],
          [P("question", 0.75, 0.25, 0.45, 0.75)]),
        S("He told friends she moved to America... and died there.", "office",
          [C("suit", 0.35, **CRIP, mood="worried", pose="cover", facing="right"),
           C("civilian", 0.75, skin=2, mood="worried", facing="left")],
          bubble={"who": 0, "text": "So sad. Anyway...", "at": 0.6, "until": 1.0}),
        S("But then his girlfriend moved in. Wearing the wife's jewelry.", "office",
          [C("dress", 0.4, **ETHEL, mood="sly", pose="hips"),
           C("civilian", 0.78, skin=2, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral"], [0.5, "shock", "wide", "up"]], alert=[[0.5, 0.8]])],
          [P("diamond", 0.4, 0.42, 0.25, 0.3)], cam=punch(0.45, 1.35, 0.4, 0.45)),
        S("Friends went to Scotland Yard. A detective questioned Crippen. And left.", "office",
          [C("suit", 0.3, **CRIP, mood="sly", pose="hips"),
           C("agent", 0.72, skin=0, mood="neutral", facing="left", path=[[0.6, 0.72], [1, 1.3]])]),
        S("But Crippen panicked. He fled on a ship to Canada. His girlfriend dressed as a boy.", "bay_night",
          [], [P("ship", 0.5, 0.62, 1.1, 0.0, rattle=True, path=[[0, 0.2, 0.62], [1, 0.8, 0.62]])],
          stamp="RUN", stamp_at=0.3),
        S("So the detective returned... and found remains under the cellar floor.", "tunnel",
          [C("agent", 0.6, skin=0, mood="shock", eyes="wide", pose="up", freeze=[[0.5, 1.0]],
             react=[[0, "neutral", "open", "dig"], [0.5, "shock", "wide", "up"]], alert=[[0.5, 0.8]])],
          [P("shovel", 0.4, 0.75, 0.4, 0.0)], flash=[0.5], shake=True),
        S("Meanwhile at sea, the captain noticed Mister Robinson and his son... holding hands.", "corridor",
          [C("suit", 0.3, **CRIP, mood="sly", pose="hold"),
           C("civilian", 0.48, **ETHEL, scale=0.8, mood="sly", pose="hold"),
           C("captain", 0.85, skin=1, mood="neutral", facing="left",
             react=[[0.55, "shock", "wide", "down"]], alert=[[0.55, 0.85]])],
          cam=punch(0.5, 1.4, 0.4, 0.5),
          bubble={"who": 2, "text": "Hmm.", "at": 0.7, "until": 1.0}),
        S("Therefore he used the ship's new wireless to message London.", "corridor",
          [C("captain", 0.7, skin=1, mood="sly", pose="point", facing="left")],
          [P("telegraph", 0.3, 0.5, 0.6, 0.0, rattle=True)]),
        S("The detective jumped on a faster ship. And overtook them.", "bay_night",
          [], [P("ship", 0.5, 0.62, 0.8, 0.0, path=[[0, 0.55, 0.62], [1, 0.75, 0.62]]),
               P("ship", 0.2, 0.68, 0.8, 0.0, rattle=True, path=[[0, -0.3, 0.68], [1, 1.2, 0.68]])]),
        S("He came aboard dressed as a river pilot. Good morning, Doctor Crippen.", "corridor",
          [C("suit", 0.3, **CRIP, mood="shock", eyes="wide", pose="up",
             react=[[0, "sly"], [0.6, "shock", "wide", "up"]], alert=[[0.6, 0.9]]),
           C("captain", 0.75, skin=0, mood="sly", facing="left", path=[[0, 1.3], [0.4, 0.75]])],
          bubble={"who": 1, "text": "Good morning, Dr Crippen.", "at": 0.45, "until": 1.0},
          cam=punch(0.6, 1.4, 0.3, 0.4)),
        S("The first killer ever caught by wireless. He outran Scotland Yard... but not a telegram.", "cell",
          [C("prisoner", 0.5, **CRIP, mood="worried", tag="1910")],
          [P("telegraph", 0.22, 0.3, 0.3, 0.4)],
          stamp="CAUGHT", stamp_at=0.2, cam=[[0, 1.0, 0.5, 0.5], [0.6, 1.0, 0.5, 0.5], [1, 1.6, 0.22, 0.3]]),
    ],
}

# ---------------------------------------------------------------- Son of Sam
SAM = dict(hair="curly", hair_color=[40, 30, 25], skin=0)
son_of_sam = {
    "id": "m03_son_of_sam",
    "kind": "murder",
    "title": "New York's Most Wanted Man... vs a Parking Ticket",
    "description": "In 1977 the 'Son of Sam' killer terrorized New York while hundreds of detectives hunted him. He was finally traced through a parking ticket written near a fire hydrant.",
    "tags": ["son of sam", "david berkowitz", "new york 1977", "true crime", "solved case"],
    "sources": ["New York Times, August 1977", "NYPD Operation Omega records", "New York Daily News, August 1977"],
    "scenes": [
        S("The most wanted man in New York got caught... by a parking ticket.", "street_night",
          [C("civilian", 0.75, **SAM, mood="angry", facing="left")],
          [P("car", 0.35, 0.72, 0.9, 0.0), P("ticket", 0.35, 0.5, 0.3, 0.35, rattle=True)],
          cam=punch(0.4, 1.45, 0.35, 0.5)),
        S("1977. A killer calling himself Son of Sam had the whole city terrified.", "street_night",
          [C("civilian", 0.25, skin=1, mood="worried", freeze=[[0.2, 1.0]]),
           C("dress", 0.5, skin=3, hair="long", hair_color=[30, 20, 20], mood="shock", eyes="wide", alert=[[0.4, 0.7]]),
           C("civilian", 0.75, skin=2, mood="worried", pose="cover", facing="left")],
          [P("newspaper", 0.5, 0.25, 0.5, 0.0, path=[[0, 0.5, -0.2], [0.25, 0.5, 0.25]])]),
        S("Worse, he mailed letters taunting the police.", "fbi_office",
          [C("police", 0.6, mood="angry", pose="hips", facing="left",
             react=[[0, "neutral"], [0.5, "angry", "open", "hips"]], alert=[[0.5, 0.8]])],
          [P("envelope", 0.25, 0.35, 0.45, 0.0, path=[[0, -0.2, 0.2], [0.35, 0.25, 0.35]])]),
        S("Hundreds of detectives hunted him. They found nothing.", "fbi_office",
          [C("police", 0.3, mood="worried", pose="cover"), C("agent", 0.55, skin=2, mood="worried"),
           C("police", 0.8, skin=1, mood="worried", pose="hips", facing="left")],
          [P("question", 0.5, 0.2, 0.45, 0.5)], stamp="NO LEADS", stamp_at=0.6),
        S("But one night, in a hurry, he parked next to a fire hydrant.", "street_night",
          [C("civilian", 0.75, **SAM, mood="sly", path=[[0.4, 0.45], [0.9, 0.8]])],
          [P("car", 0.3, 0.72, 0.9, 0.0, path=[[0, -0.4, 0.72], [0.35, 0.3, 0.72]])]),
        S("So a cop wrote him a ticket. A woman walking her dog saw him rip it off, furious.", "street_night",
          [C("civilian", 0.55, **SAM, mood="angry", pose="up", alert=[[0.55, 0.8]]),
           C("dress", 0.88, skin=0, hair="curly", hair_color=[200, 200, 205], mood="shock", eyes="wide", facing="left",
             react=[[0.55, "shock", "wide", "cover"]])],
          [P("car", 0.25, 0.72, 0.9, 0.0), P("ticket", 0.5, 0.45, 0.25, 0.3, path=[[0.55, 0.5, 0.45], [1, 0.4, 1.2]])],
          cam=punch(0.5, 1.3, 0.6, 0.45)),
        S("Days later she told police. So they checked every ticket written that night.", "fbi_office",
          [C("police", 0.65, mood="sly", pose="hold", facing="left")],
          [P("ticket", 0.25, 0.4, 0.3, 0.0), P("ticket", 0.32, 0.45, 0.3, 0.15),
           P("ticket", 0.39, 0.5, 0.3, 0.3), P("magnifier", 0.35, 0.45, 0.45, 0.45,
             path=[[0.45, 0.1, 0.7], [0.8, 0.35, 0.45]])]),
        S("One car belonged to David Berkowitz. A quiet mailman from Yonkers.", "fbi_office",
          [C("police", 0.65, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral"], [0.4, "shock", "wide", "up"]], alert=[[0.4, 0.7]])],
          [P("envelope", 0.25, 0.4, 0.45, 0.0)], stamp="FOUND", stamp_at=0.45, flash=[0.4]),
        S("Detectives waited by his car. He walked out and said: Well, you got me.", "street_night",
          [C("civilian", 0.3, **SAM, mood="sly", pose="up", path=[[0, -0.2], [0.4, 0.3]]),
           C("police", 0.72, mood="angry", pose="point", facing="left"),
           C("police", 0.9, skin=2, mood="angry", pose="hips", facing="left")],
          [P("car", 0.12, 0.72, 0.8, 0.0)],
          bubble={"who": 0, "text": "Well, you got me.", "at": 0.55, "until": 1.0},
          cam=punch(0.5, 1.35, 0.3, 0.4)),
        S("The biggest manhunt in New York history... ended with a thirty-five dollar ticket.", "cell",
          [C("prisoner", 0.5, **SAM, mood="worried", tag="1977")],
          [P("ticket", 0.22, 0.3, 0.3, 0.4)],
          stamp="CAUGHT", stamp_at=0.2, cam=[[0, 1.0, 0.5, 0.5], [0.6, 1.0, 0.5, 0.5], [1, 1.6, 0.22, 0.3]]),
    ],
}

if __name__ == "__main__":
    out = os.path.join(HERE, "drafts")
    os.makedirs(out, exist_ok=True)
    for st in (btk, crippen, son_of_sam):
        with open(os.path.join(out, st["id"] + ".json"), "w") as f:
            json.dump(st, f, indent=1)
        print(st["id"], sum(len(s["say"].split()) for s in st["scenes"]), "words")
