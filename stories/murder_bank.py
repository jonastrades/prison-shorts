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
    "title": "He Asked Police for Honest Advice. Big Mistake.",
    "description": "The BTK killer taunted Wichita police for decades. In 2005 he asked them if a floppy disk could be traced, and they said no. Hidden data in the file led straight to Dennis Rader.",
    "tags": ["btk", "dennis rader", "true crime", "solved case", "floppy disk"],
    "sources": ["Wichita Eagle, 2005", "Sedgwick County court records, 2005", "Kansas Bureau of Investigation"],
    "scenes": [
        S("A serial killer once asked the police for honest advice. Their answer got him caught.", "office",
          [C("suit", 0.3, **RADER, mood="sly", pose="hold", facing="right"),
           C("police", 0.72, mood="sly", facing="left", react=[[0.6, "sly", "closed", "point"]])],
          [P("floppy", 0.3, 0.55, 0.35, 0.0)], cam=punch(0.55, 1.4, 0.72, 0.4)),
        S("In 1974, in Wichita, Kansas, a man started breaking into people's homes. He'd cut the phone line, wait inside, and when his victims came home, he tied them up and strangled them.", "house_night",
          [C("suit", 0.15, **RADER, scale=0.8, mood="angry", pose="down", path=[[0.1, 0.12], [0.5, 0.5]])],
          [], lights_out={"at": 0.6, "until": 1.0, "door": [0.5, 0.86], "pose": "up"},
          scream=[0.68], cam=punch(0.6, 1.2, 0.5, 0.55)),
        S("He even named himself after what he did: BTK. Bind, torture, kill. Over the years, he killed ten people.", "office",
          [], [P("newspaper", 0.5, 0.38, 0.75, 0.0, path=[[0, 0.5, -0.3], [0.2, 0.5, 0.38]])],
          stamp="10 VICTIMS", stamp_at=0.75, cam=punch(0.3, 1.3, 0.5, 0.38)),
        S("Then he mailed letters to the police and newspapers, bragging about it. But nobody knew who he was.", "office",
          [C("police", 0.62, mood="angry", pose="hips", facing="left",
             react=[[0, "neutral"], [0.35, "angry", "open", "hips"]], alert=[[0.35, 0.55]])],
          [P("envelope", 0.25, 0.35, 0.45, 0.0, path=[[0, -0.2, 0.2], [0.25, 0.25, 0.35]]),
           P("question", 0.62, 0.15, 0.4, 0.7)]),
        S("Then the letters stopped. For about twenty-five years, nothing. Many people thought he was dead.", "office",
          [C("police", 0.5, mood="worried", pose="down")],
          [], stamp="25 YEARS", stamp_at=0.5, cam=punch(0.1, 1.25, 0.5, 0.4)),
        S("But in 2004, a newspaper ran a story about the old case, and BTK couldn't resist. He started writing again.", "street_night",
          [C("police", 0.7, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral"], [0.6, "shock", "wide", "up"]], alert=[[0.6, 0.85]])],
          [P("newspaper", 0.3, 0.4, 0.55, 0.0), P("envelope", 0.3, 0.35, 0.35, 0.6, path=[[0.6, -0.2, 0.2], [0.8, 0.35, 0.3]])]),
        S("This time he wanted to send a computer floppy disk. The problem was, he didn't know if it could be traced back to him.", "office",
          [C("suit", 0.4, **RADER, mood="worried", pose="hold", facing="right")],
          [P("floppy", 0.4, 0.58, 0.35, 0.0), P("question", 0.62, 0.2, 0.4, 0.55)]),
        S("So he asked the police directly: if I send a disk, can you trace it? Be honest.", "office",
          [C("suit", 0.35, **RADER, mood="worried", pose="hold", facing="right")],
          [P("floppy", 0.35, 0.58, 0.35, 0.0)],
          bubble={"who": 0, "text": "Be honest.", "at": 0.7, "until": 1.0}),
        S("Police answered him with a newspaper ad. It said: Rex, it will be okay.", "office",
          [C("police", 0.68, mood="sly", pose="point", facing="left")],
          [P("newspaper", 0.28, 0.4, 0.55, 0.0)],
          bubble={"who": 0, "text": "Rex, it will be ok", "at": 0.55, "until": 1.0}),
        S("He believed them, and mailed a floppy disk to a TV station.", "street_night",
          [C("suit", 0.3, **RADER, mood="sly", pose="point")],
          [P("floppy", 0.45, 0.5, 0.3, 0.15, path=[[0.15, 0.42, 0.5], [0.9, 1.3, 0.3]])]),
        S("But here's where he messed up. Computer files quietly save information about who made them.", "office",
          [C("police", 0.7, mood="sly", pose="hold", facing="left")],
          [P("floppy", 0.3, 0.45, 0.5, 0.0), P("magnifier", 0.32, 0.42, 0.5, 0.3,
             path=[[0.3, 0.1, 0.65], [0.7, 0.32, 0.42]])], cam=punch(0.6, 1.3, 0.32, 0.45)),
        S("Inside this file, police found two names: Christ Lutheran Church, and Dennis.", "office",
          [C("police", 0.7, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral"], [0.75, "shock", "wide", "up"]], alert=[[0.75, 1.0]])],
          [P("floppy", 0.3, 0.45, 0.5, 0.0)], stamp="DENNIS", stamp_at=0.8, cam=punch(0.7, 1.3, 0.4, 0.4)),
        S("They looked up the church. The president of its council was a man named Dennis Rader.", "office",
          [C("suit", 0.4, **RADER, mood="sly", react=[[0.6, "shock", "wide", "up"]], alert=[[0.6, 0.9]])],
          [P("magnifier", 0.4, 0.3, 0.5, 0.2, path=[[0.2, 1.1, 0.6], [0.55, 0.42, 0.3]])], flash=[0.6]),
        S("To be sure, they tested DNA from an old medical sample of his daughter's. It was a family match.", "office",
          [C("police", 0.68, mood="sly", pose="point", facing="left")],
          [P("dna", 0.3, 0.42, 0.55, 0.0, rattle=True)], stamp="MATCH", stamp_at=0.75),
        S("Rader got ten life sentences. He fooled police for thirty years, and got caught the moment he trusted them.", "cell",
          [C("prisoner", 0.5, **RADER, mood="worried", tag="BTK")],
          [P("floppy", 0.22, 0.3, 0.3, 0.4)],
          stamp="CAUGHT", stamp_at=0.2, cam=[[0, 1.0, 0.5, 0.5], [0.6, 1.0, 0.5, 0.5], [1, 1.6, 0.22, 0.3]]),
    ],
}

# ---------------------------------------------------------------- Crippen
CRIP = dict(hair="bald", skin=0)
ETHEL = dict(hair="long", hair_color=[70, 45, 30], skin=0)
crippen = {
    "id": "m02_crippen",
    "kind": "murder",
    "title": "He Escaped Across the Ocean. A Telegram Was Faster.",
    "description": "In 1910 Dr Hawley Crippen fled London by ship after police found remains under his cellar floor. The captain recognised him and sent a wireless message, making Crippen the first suspect caught with the help of wireless.",
    "tags": ["dr crippen", "1910", "true crime", "solved case", "scotland yard"],
    "sources": ["The Times, July 1910", "UK National Archives, Crippen case files", "Old Bailey Proceedings, October 1910"],
    "scenes": [
        S("This is how a London doctor killed his wife, escaped across the ocean in disguise, and got caught by a brand new invention: the wireless telegraph.", "bay_night",
          [], [P("ship", 0.5, 0.62, 1.1, 0.0, rattle=True, path=[[0, 0.3, 0.62], [1, 0.7, 0.62]]),
               P("telegraph", 0.8, 0.25, 0.4, 0.6)], cam=punch(0.6, 1.3, 0.7, 0.35)),
        S("Doctor Hawley Crippen lived in London with his wife, Cora. One night, after a dinner party, Cora disappeared.", "office",
          [C("suit", 0.35, **CRIP, mood="neutral"),
           C("dress", 0.7, skin=1, hair="curly", hair_color=[30, 20, 20], mood="neutral", facing="left",
             path=[[0.55, 0.7], [0.9, 1.4]])],
          [P("question", 0.75, 0.25, 0.45, 0.85)]),
        S("Crippen told her friends she'd gone to America. A few weeks later, he told them she'd died there.", "office",
          [C("suit", 0.35, **CRIP, mood="worried", pose="cover", facing="right"),
           C("civilian", 0.75, skin=2, mood="worried", facing="left")]),
        S("But her friends noticed something strange. Crippen's young girlfriend had moved in, and she was wearing Cora's jewelry.", "office",
          [C("dress", 0.4, **ETHEL, mood="sly", pose="hips"),
           C("civilian", 0.78, skin=2, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral"], [0.6, "shock", "wide", "up"]], alert=[[0.6, 0.85]])],
          [P("diamond", 0.4, 0.42, 0.25, 0.45)], cam=punch(0.5, 1.35, 0.4, 0.45)),
        S("So they went to Scotland Yard. A detective questioned Crippen, and Crippen admitted he'd lied. He said Cora had really run off with another man.", "office",
          [C("suit", 0.3, **CRIP, mood="worried", pose="hips"),
           C("agent", 0.72, skin=0, mood="neutral", pose="hold", facing="left")]),
        S("The detective searched the house, found nothing, and left. But Crippen panicked. The next day, he and his girlfriend were gone.", "office",
          [C("suit", 0.3, **CRIP, mood="shock", eyes="wide", path=[[0.55, 0.3], [0.9, -0.4]]),
           C("dress", 0.45, **ETHEL, mood="worried", path=[[0.6, 0.45], [0.95, -0.3]])],
          stamp="GONE", stamp_at=0.85),
        S("That made the detective suspicious. He came back, dug under the cellar floor, and found human remains.", "tunnel",
          [C("agent", 0.6, skin=0, mood="shock", eyes="wide", pose="up", freeze=[[0.75, 1.0]],
             react=[[0, "neutral", "open", "dig"], [0.75, "shock", "wide", "up"]], alert=[[0.75, 0.95]])],
          [P("shovel", 0.4, 0.75, 0.4, 0.0)], flash=[0.75], shake=True),
        S("Investigators believed Crippen had poisoned Cora with a drug he'd bought weeks earlier, then buried her under his own house.", "house_night",
          [], lights_out={"at": 0.25, "until": 1.0, "door": [0.5, 0.86], "pose": "hold"}, scream=[0.4]),
        S("Meanwhile, Crippen was on a ship to Canada. He'd shaved off his mustache, and his girlfriend was dressed as a boy. They called themselves Mister Robinson and son.", "corridor",
          [C("suit", 0.35, **CRIP, mood="sly", pose="hold"),
           C("civilian", 0.55, **ETHEL, scale=0.8, mood="sly", pose="hold")]),
        S("But here's where they slipped up. The captain noticed the father and son squeezing hands, and the boy's trousers were held up with safety pins.", "corridor",
          [C("suit", 0.3, **CRIP, mood="sly", pose="hold"),
           C("civilian", 0.48, **ETHEL, scale=0.8, mood="sly", pose="hold"),
           C("captain", 0.85, skin=1, mood="neutral", facing="left",
             react=[[0.45, "shock", "wide", "down"]], alert=[[0.45, 0.7]])],
          cam=punch(0.4, 1.4, 0.4, 0.5)),
        S("The captain had read about the case. And his ship had something brand new: a wireless telegraph. So he sent a message to London.", "corridor",
          [C("captain", 0.7, skin=1, mood="sly", pose="point", facing="left")],
          [P("telegraph", 0.3, 0.5, 0.6, 0.3, rattle=True)]),
        S("The detective jumped on a faster ship, reached Canada first, and boarded Crippen's ship dressed as a river pilot.", "bay_night",
          [], [P("ship", 0.5, 0.62, 0.8, 0.0, path=[[0, 0.55, 0.62], [1, 0.75, 0.62]]),
               P("ship", 0.2, 0.68, 0.8, 0.0, rattle=True, path=[[0, -0.3, 0.68], [1, 1.2, 0.68]])]),
        S("He walked up and said: Good morning, Doctor Crippen. Do you know me?", "corridor",
          [C("suit", 0.3, **CRIP, mood="shock", eyes="wide", pose="up",
             react=[[0, "sly"], [0.75, "shock", "wide", "up"]], alert=[[0.75, 1.0]]),
           C("captain", 0.75, skin=0, mood="sly", facing="left", path=[[0, 1.3], [0.3, 0.75]])],
          bubble={"who": 1, "text": "Good morning, Dr Crippen.", "at": 0.35, "until": 1.0},
          cam=punch(0.7, 1.4, 0.3, 0.4)),
        S("Crippen was found guilty and hanged. He ran across an ocean, but a message traveled faster.", "cell",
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
    "title": "New York's Biggest Manhunt Came Down to a Parking Ticket",
    "description": "In 1976-77 the 'Son of Sam' killer terrorized New York while hundreds of detectives hunted him. He was finally traced through a parking ticket written near a fire hydrant.",
    "tags": ["son of sam", "david berkowitz", "new york 1977", "true crime", "solved case"],
    "sources": ["New York Times, August 1977", "NYPD Operation Omega records", "New York Daily News, August 1977"],
    "scenes": [
        S("This is how one man terrorized New York City for a whole year, and got caught because of a parking ticket.", "street_night",
          [], [P("car", 0.4, 0.72, 0.9, 0.0), P("ticket", 0.4, 0.5, 0.3, 0.35, rattle=True)],
          cam=punch(0.4, 1.45, 0.4, 0.5)),
        S("It started in 1976. He'd sneak up on people at night, often young couples sitting in parked cars, and shoot them with a big revolver.", "street_night",
          [C("civilian", 0.15, **SAM, mood="angry", path=[[0.1, -0.1], [0.45, 0.28]])],
          [P("car", 0.62, 0.72, 0.9, 0.0)],
          lights_out={"at": 0.62, "until": 1.0, "door": [0.62, 0.86], "pose": "point"}, scream=[0.7]),
        S("Over the next year, he killed six people and wounded seven more.", "street_night",
          [], [P("newspaper", 0.5, 0.38, 0.75, 0.0, path=[[0, 0.5, -0.3], [0.2, 0.5, 0.38]])],
          stamp="6 KILLED", stamp_at=0.6),
        S("Then he started writing letters to the police and to a newspaper writer. He signed them: Son of Sam.", "office",
          [C("police", 0.62, mood="angry", pose="hips", facing="left",
             react=[[0, "neutral"], [0.5, "angry", "open", "hips"]], alert=[[0.5, 0.7]])],
          [P("envelope", 0.25, 0.35, 0.45, 0.0, path=[[0, -0.2, 0.2], [0.3, 0.25, 0.35]])]),
        S("The whole city panicked. Couples stopped going out at night. Hundreds of detectives hunted him, but they had no idea who he was.", "office",
          [C("police", 0.3, mood="worried", pose="cover"), C("agent", 0.55, skin=2, mood="worried"),
           C("police", 0.8, skin=1, mood="worried", pose="hips", facing="left")],
          [P("question", 0.5, 0.2, 0.45, 0.5)], stamp="NO LEADS", stamp_at=0.75),
        S("But in July 1977, he made one tiny mistake. He was in a hurry, so he parked next to a fire hydrant, and his car got a parking ticket.", "street_night",
          [C("civilian", 0.75, **SAM, mood="sly", path=[[0.3, 0.45], [0.6, 0.8]])],
          [P("car", 0.3, 0.72, 0.9, 0.0, path=[[0, -0.4, 0.72], [0.3, 0.3, 0.72]]),
           P("ticket", 0.3, 0.52, 0.25, 0.75, rattle=True)], cam=punch(0.75, 1.35, 0.3, 0.55)),
        S("That same night, nearby, he shot a young couple. One of them died.", "house_night",
          [], lights_out={"at": 0.15, "until": 1.0, "door": [0.5, 0.86], "pose": "point"}, scream=[0.3]),
        S("A woman walking her dog had seen a man rip a ticket off his car and walk away. Days later, she told the police.", "street_night",
          [C("civilian", 0.5, **SAM, mood="angry", pose="up", alert=[[0.3, 0.5]]),
           C("dress", 0.85, skin=0, hair="curly", hair_color=[200, 200, 205], mood="shock", eyes="wide", facing="left",
             react=[[0.3, "shock", "wide", "cover"]])],
          [P("car", 0.2, 0.72, 0.9, 0.0), P("ticket", 0.45, 0.45, 0.25, 0.1, path=[[0.3, 0.45, 0.45], [0.7, 0.35, 1.2]])]),
        S("So police checked every parking ticket written in that area that night.", "office",
          [C("police", 0.65, mood="sly", pose="hold", facing="left")],
          [P("ticket", 0.25, 0.4, 0.3, 0.0), P("ticket", 0.32, 0.45, 0.3, 0.15),
           P("ticket", 0.39, 0.5, 0.3, 0.3), P("magnifier", 0.35, 0.45, 0.45, 0.45,
             path=[[0.45, 0.1, 0.7], [0.8, 0.35, 0.45]])]),
        S("One car belonged to David Berkowitz, a twenty-four-year-old postal worker from Yonkers.", "office",
          [C("police", 0.65, mood="shock", eyes="wide", pose="up", facing="left",
             react=[[0, "neutral"], [0.4, "shock", "wide", "up"]], alert=[[0.4, 0.7]])],
          [P("envelope", 0.25, 0.4, 0.45, 0.0)], stamp="FOUND", stamp_at=0.45, flash=[0.4]),
        S("Detectives found his car outside his apartment, with a rifle on the back seat. When he walked out, they arrested him. And he said: Well, you got me.", "street_night",
          [C("civilian", 0.3, **SAM, mood="sly", pose="up", path=[[0.35, -0.2], [0.6, 0.3]]),
           C("police", 0.72, mood="angry", pose="point", facing="left"),
           C("police", 0.9, skin=2, mood="angry", pose="hips", facing="left")],
          [P("car", 0.12, 0.72, 0.8, 0.0)],
          bubble={"who": 0, "text": "Well, you got me.", "at": 0.75, "until": 1.0},
          cam=punch(0.7, 1.35, 0.3, 0.4)),
        S("He got six life sentences. A whole city hunted him for a year, and he got caught because he parked next to a fire hydrant.", "cell",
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
