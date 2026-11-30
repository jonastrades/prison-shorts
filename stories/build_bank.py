#!/usr/bin/env python3
"""Writes the starter story bank into stories/queue/ (real events, checked against public records).
Timing keys (at, until, exit_at, enter_at, stamp_at) are fractions of each scene's narration."""
import json
from pathlib import Path

Q = Path(__file__).resolve().parent / "queue"
Q.mkdir(parents=True, exist_ok=True)


def C(outfit="prisoner", **kw):
    d = {"outfit": outfit}
    d.update(kw)
    return d


def scene(say, bg, **kw):
    d = {"say": say, "bg": bg}
    d.update(kw)
    return d


def bub(text, who=0, at=0.15, until=1.0):
    return {"who": who, "text": text, "at": at, "until": until}


STORIES = []

# Every story follows the retention formula: hook in 1-2 s, a new beat every 3-5 s,
# BUT/THEREFORE links, escalation, and a payoff ending (see README "Writing stories").

# ---------------------------------------------------------------- 1 Alcatraz 1962
STORIES.append(json.loads(r"""{
 "id": "001_alcatraz_1962",
 "title": "3 Men Vanished From Alcatraz. Then a Letter Came.",
 "description": "In June 1962, Frank Morris and brothers John and Clarence Anglin broke out of Alcatraz using spoons, fake heads and a raincoat raft. They were never found.",
 "tags": [
  "alcatraz",
  "frank morris",
  "anglin brothers",
  "prison escape",
  "true story"
 ],
 "sources": [
  "FBI: Alcatraz Escape (fbi.gov/history/famous-cases/alcatraz-escape)",
  "US Marshals Service: Alcatraz escape case"
 ],
 "scenes": [
  {
   "say": "These three men escaped Alcatraz... using spoons.",
   "bg": "island_night",
   "searchlight": true,
   "title": "ALCATRAZ",
   "zoom": 0.06,
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "slick",
     "hair_color": [
      50,
      35,
      25
     ],
     "tag": "1441",
     "x": 0.22,
     "y": 0.86,
     "scale": 0.8,
     "pose": "hold",
     "mood": "sly",
     "enter": "pop",
     "enter_at": 0.0
    },
    {
     "outfit": "prisoner",
     "hair": "short",
     "hair_color": [
      150,
      100,
      50
     ],
     "skin": 1,
     "tag": "1476",
     "x": 0.5,
     "y": 0.86,
     "scale": 0.8,
     "pose": "hold",
     "mood": "sly",
     "enter": "pop",
     "enter_at": 0.1
    },
    {
     "outfit": "prisoner",
     "hair": "curly",
     "hair_color": [
      110,
      70,
      40
     ],
     "skin": 1,
     "tag": "1485",
     "x": 0.78,
     "y": 0.86,
     "scale": 0.8,
     "pose": "hold",
     "mood": "sly",
     "enter": "pop",
     "enter_at": 0.2
    }
   ],
   "props": [
    {
     "kind": "spoon",
     "x": 0.5,
     "y": 0.42,
     "at": 0.55,
     "scale": 0.7,
     "wobble": 10
    }
   ]
  },
  {
   "say": "Thirty six men had tried before them. Every one was caught, shot, or drowned.",
   "bg": "cell_block",
   "stamp": "0 FOR 36",
   "stamp_at": 0.55,
   "chars": [
    {
     "outfit": "guard",
     "skin": 2,
     "x": 0.5,
     "mood": "sly",
     "pose": "hips"
    }
   ],
   "bubble": {
    "who": 0,
    "text": "Nobody leaves my island.",
    "at": 0.05,
    "until": 0.5
   }
  },
  {
   "say": "So Frank Morris and the Anglin brothers didn't run. They dug.",
   "bg": "cell",
   "shake": true,
   "shake_len": 0.4,
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "slick",
     "hair_color": [
      50,
      35,
      25
     ],
     "tag": "1441",
     "x": 0.22,
     "scale": 1.05,
     "name": "Frank Morris",
     "mood": "sly",
     "enter": "pop",
     "enter_at": 0.0
    },
    {
     "outfit": "prisoner",
     "hair": "short",
     "hair_color": [
      150,
      100,
      50
     ],
     "skin": 1,
     "tag": "1476",
     "x": 0.5,
     "scale": 1.05,
     "name": "John Anglin",
     "mood": "sly",
     "enter": "pop",
     "enter_at": 0.2
    },
    {
     "outfit": "prisoner",
     "hair": "curly",
     "hair_color": [
      110,
      70,
      40
     ],
     "skin": 1,
     "tag": "1485",
     "x": 0.78,
     "scale": 1.05,
     "name": "Clarence Anglin",
     "mood": "sly",
     "enter": "pop",
     "enter_at": 0.35
    }
   ]
  },
  {
   "say": "Every night, they scraped at the concrete behind their sinks, with sharpened spoons.",
   "bg": "cell",
   "zoom": 0.16,
   "pan": 0.1,
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "slick",
     "hair_color": [
      50,
      35,
      25
     ],
     "tag": "1441",
     "x": 0.45,
     "pose": "hold",
     "mood": "angry"
    }
   ],
   "props": [
    {
     "kind": "spoon",
     "x": 0.72,
     "y": 0.62,
     "at": 0.1,
     "scale": 0.5,
     "wobble": 25
    }
   ],
   "bubble": {
    "who": 0,
    "text": "Scrape. Scrape. Scrape.",
    "at": 0.3,
    "until": 1.0
   }
  },
  {
   "say": "But guards checked every bed, every night.",
   "bg": "cell",
   "chars": [
    {
     "outfit": "guard",
     "skin": 2,
     "x": 0.75,
     "facing": "left",
     "mood": "angry",
     "pose": "point"
    },
    {
     "outfit": "prisoner",
     "hair": "slick",
     "hair_color": [
      50,
      35,
      25
     ],
     "tag": "1441",
     "x": 0.28,
     "mood": "worried",
     "eyes": "wide"
    }
   ],
   "bubble": {
    "who": 0,
    "text": "Lights out! Head count!",
    "at": 0.1,
    "until": 1.0
   }
  },
  {
   "say": "So they built fake heads. Out of soap, toilet paper, and real human hair from the prison barbershop.",
   "bg": "cell",
   "props": [
    {
     "kind": "dummy_head",
     "x": 0.25,
     "y": 0.66,
     "at": 0.15,
     "bob": 0
    }
   ],
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "short",
     "hair_color": [
      150,
      100,
      50
     ],
     "skin": 1,
     "tag": "1476",
     "x": 0.72,
     "facing": "left",
     "mood": "sly",
     "pose": "point"
    }
   ],
   "bubble": {
    "who": 0,
    "text": "Meet the new me.",
    "at": 0.55,
    "until": 1.0
   }
  },
  {
   "say": "But Alcatraz is surrounded by freezing water. They needed a boat.",
   "bg": "bay_night",
   "searchlight": true,
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "curly",
     "hair_color": [
      110,
      70,
      40
     ],
     "skin": 1,
     "tag": "1485",
     "x": 0.5,
     "y": 0.62,
     "scale": 0.9,
     "mood": "worried",
     "eyes": "wide",
     "pose": "up"
    }
   ],
   "bubble": {
    "who": 0,
    "text": "We can't swim that!",
    "at": 0.35,
    "until": 1.0
   }
  },
  {
   "say": "So they stole more than fifty raincoats, and glued them into a raft.",
   "bg": "corridor",
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "curly",
     "hair_color": [
      110,
      70,
      40
     ],
     "skin": 1,
     "tag": "1485",
     "x": 0.22,
     "mood": "sly",
     "pose": "hips"
    },
    {
     "outfit": "prisoner",
     "hair": "slick",
     "hair_color": [
      50,
      35,
      25
     ],
     "tag": "1441",
     "x": 0.78,
     "facing": "left",
     "mood": "sly"
    }
   ],
   "props": [
    {
     "kind": "raincoat",
     "x": 0.3,
     "y": 0.28,
     "at": 0.1,
     "scale": 0.5
    },
    {
     "kind": "raincoat",
     "x": 0.5,
     "y": 0.25,
     "at": 0.2,
     "scale": 0.5
    },
    {
     "kind": "raincoat",
     "x": 0.7,
     "y": 0.28,
     "at": 0.3,
     "scale": 0.5
    },
    {
     "kind": "raft",
     "x": 0.5,
     "y": 0.58,
     "at": 0.6,
     "scale": 1.2
    }
   ]
  },
  {
   "say": "June 11th, 1962. Lights out. They crawl through the walls, climb to the roof, and paddle into the dark.",
   "bg": "bay_night",
   "searchlight": true,
   "title": "JUNE 11, 1962",
   "props": [
    {
     "kind": "raft",
     "x": 0.15,
     "y": 0.62,
     "move": [
      0.7,
      0
     ],
     "scale": 1.2,
     "bob": 14
    }
   ],
   "chars": [
    {
     "outfit": "prisoner",
     "hair": "slick",
     "hair_color": [
      50,
      35,
      25
     ],
     "tag": "1441",
     "x": 0.08,
     "y": 0.61,
     "walk": 0.7,
     "scale": 0.55,
     "mood": "worried"
    },
    {
     "outfit": "prisoner",
     "hair": "short",
     "hair_color": [
      150,
      100,
      50
     ],
     "skin": 1,
     "tag": "1476",
     "x": 0.16,
     "y": 0.61,
     "walk": 0.7,
     "scale": 0.55,
     "mood": "worried"
    },
    {
     "outfit": "prisoner",
     "hair": "curly",
     "hair_color": [
      110,
      70,
      40
     ],
     "skin": 1,
     "tag": "1485",
     "x": 0.24,
     "y": 0.61,
     "walk": 0.7,
     "scale": 0.55,
     "mood": "worried"
    }
   ]
  },
  {
   "say": "The next morning, a guard reaches in to wake one of them... and his head rolls onto the floor.",
   "bg": "cell",
   "props": [
    {
     "kind": "dummy_head",
     "x": 0.25,
     "y": 0.66,
     "bob": 0,
     "move": [
      0.18,
      0.12
     ],
     "wobble": 40
    }
   ],
   "chars": [
    {
     "outfit": "guard",
     "skin": 2,
     "x": 0.78,
     "facing": "left",
     "mood": "shock",
     "eyes": "wide",
     "pose": "up"
    }
   ],
   "bubble": {
    "who": 0,
    "text": "AAAAH!",
    "at": 0.75,
    "until": 1.0
   },
   "shake": true,
   "shake_len": 99
  },
  {
   "say": "The FBI said they drowned. But no bodies were ever found.",
   "bg": "office",
   "chars": [
    {
     "outfit": "agent",
     "x": 0.5,
     "mood": "angry",
     "pose": "hips"
    }
   ],
   "bubble": {
    "who": 0,
    "text": "They drowned. Case closed.",
    "at": 0.05,
    "until": 0.45
   },
   "stamp": "NO BODIES FOUND",
   "stamp_at": 0.55
  },
  {
   "say": "Then in 2013, police got a letter, signed John Anglin. It said: we all made it that night. But barely.",
   "bg": "desk",
   "letter_text": "\"We all made it that night, but barely.\"  Signed: John Anglin"
  },
  {
   "say": "Less than a year after the escape, Alcatraz closed for good.",
   "bg": "island_night",
   "searchlight": true,
   "title": "CLOSED FOREVER",
   "props": [
    {
     "kind": "raft",
     "x": 0.8,
     "y": 0.66,
     "scale": 0.4,
     "bob": 10
    }
   ]
  }
 ]
}"""))

# ---------------------------------------------------------------- 2 El Chapo 2015
CH = C(hair="short", hair_color=[30, 25, 20], skin=2, tag="3578")
STORIES.append({
    "id": "002_el_chapo_tunnel_2015",
    "title": "He Stepped Into the Shower... and Vanished",
    "description": "In July 2015, Joaquin 'El Chapo' Guzman vanished from Mexico's most secure prison through a hole in his shower floor.",
    "tags": ["el chapo", "tunnel escape", "altiplano", "prison escape", "true story"],
    "sources": ["BBC News: El Chapo escape tunnel (July 2015)", "US Department of Justice: Guzman sentencing (2019)"],
    "scenes": [
        scene("This man walked into his prison shower... and never came out.", "cell", chars=[dict(CH, x=0.5, mood="sly", exit_at=0.7)], props=[{"kind": "question", "x": 0.5, "y": 0.4, "at": 0.8, "scale": 0.6}]),
        scene("His name was El Chapo, and his cell in Mexico's most secure prison was watched by cameras all day and night.", "cell_block",
              chars=[dict(CH, x=0.3, name="El Chapo", mood="sly"), C("guard", x=0.75, facing="left", mood="sly", pose="hips")], bubble=bub("We see everything.", who=1, at=0.45)),
        scene("But the camera had one blind spot. Behind a low wall, in the shower.", "cell", zoom=0.18, pan=0.1, chars=[dict(CH, x=0.3, mood="sly", pose="point")], bubble=bub("Right here.", at=0.5)),
        scene("So his men dug a tunnel almost a mile long, straight up to that exact spot.", "tunnel", zoom=0.2, props=[{"kind": "shovel", "x": 0.5, "y": 0.55, "scale": 0.8, "wobble": 15}]),
        scene("It had lights, air pipes... and a motorbike on rails.", "tunnel", chars=[dict(CH, x=0.15, walk=0.6, scale=0.85, mood="happy")], bubble=bub("Next stop: freedom.", at=0.4)),
        scene("The camera even recorded loud banging. But no one went to check.", "cell_block", shake=True, shake_len=1.0,
              chars=[C("guard", x=0.5, mood="neutral", eyes="closed")], bubble=bub("Probably nothing.", at=0.5)),
        scene("By the time guards opened the shower, he was gone.", "cell", chars=[C("guard", x=0.5, mood="shock", eyes="wide", pose="up")], bubble=bub("WHERE IS HE?!", at=0.3)),
        scene("And it wasn't his first time. In 2001, he rolled out of another prison hidden in a laundry cart.", "cell_block", stamp="ESCAPE #2", stamp_at=0.15,
              chars=[dict(CH, x=0.5, mood="sly", pose="hips")], bubble=bub("I've done this before.", at=0.6)),
        scene("So Mexico launched a massive manhunt. Six months later, marines raided his hideout.", "street_night",
              chars=[C("police", x=0.3, mood="angry", pose="point"), C("police", x=0.55, skin=2, mood="angry")]),
        scene("He escaped into the sewers again. But police stopped his getaway car on the highway.", "street_night",
              chars=[C("police", x=0.3, mood="angry", pose="point"), dict(CH, outfit="civilian", x=0.72, facing="left", mood="worried", pose="up")], bubble=bub("Hands up!", at=0.55)),
        scene("Today he's serving life in America's most secure prison. No showers with tunnels this time.", "cell_block", title="LIFE SENTENCE",
              chars=[dict(CH, x=0.5, mood="worried")]),
    ]})

# ---------------------------------------------------------------- 3 Pascal Payet helicopters
PP = C(hair="bald", skin=0, tag="2007")
STORIES.append({
    "id": "003_pascal_payet_helicopters",
    "title": "Why France Keeps Moving This Prisoner Around",
    "description": "French criminal Pascal Payet used hijacked helicopters to break out of prison, and to break his friends out too.",
    "tags": ["pascal payet", "helicopter escape", "france", "prison break", "true story"],
    "sources": ["The Guardian: Helicopter escape prisoner recaptured (2007)", "BBC News: Pascal Payet escape (2007)"],
    "scenes": [
        scene("This prisoner's ride out of jail... was a helicopter.", "yard", props=[{"kind": "helicopter", "x": 0.3, "y": 0.2, "move": [0.4, 0.05], "scale": 1.3, "bob": 18}],
              chars=[dict(PP, x=0.6, mood="happy", pose="up")]),
        scene("2001. Pascal Payet is locked in a French prison for murder.", "cell", chars=[dict(PP, x=0.5, name="Pascal Payet", mood="sly")]),
        scene("But his friends hijack a helicopter, land it inside the prison, and fly him out.", "yard",
              props=[{"kind": "helicopter", "x": 0.75, "y": 0.22, "scale": 1.2, "bob": 18}], chars=[dict(PP, x=0.3, walk=0.3, mood="happy")], bubble=bub("My ride is here!", at=0.6)),
        scene("He's caught. But two years later, another helicopter lands at the same prison, and frees three more prisoners.", "yard",
              props=[{"kind": "helicopter", "x": 0.75, "y": 0.18, "scale": 1.1, "bob": 18, "at": 0.4}], chars=[C("guard", x=0.3, mood="shock", eyes="wide", pose="up")], bubble=bub("NOT AGAIN!", at=0.6)),
        scene("Police say Payet planned it. So France moves him to a different prison.", "cell_block", chars=[dict(PP, x=0.5, mood="sly", pose="hips")], bubble=bub("Who, me?", at=0.4)),
        scene("July 14th, 2007. Bastille Day. Four men hijack a helicopter, and land it on the roof.", "roof", title="BASTILLE DAY",
              props=[{"kind": "helicopter", "x": 0.85, "y": 0.3, "move": [-0.35, 0.05], "scale": 1.2, "bob": 15}]),
        scene("Payet climbs in, and is gone in minutes. Again.", "roof", chars=[dict(PP, x=0.2, walk=0.35, mood="happy")],
              props=[{"kind": "helicopter", "x": 0.75, "y": 0.4, "scale": 1.2, "bob": 15}], bubble=bub("Au revoir!", at=0.3)),
        scene("So police hunt him across Europe. Weeks later, they find him in Spain... with a brand new face from plastic surgery.", "street_night",
              chars=[C("police", x=0.3, mood="angry", pose="point"), dict(PP, outfit="civilian", hair="short", x=0.72, facing="left", mood="shock", eyes="wide")], bubble=bub("Nice new face.", at=0.7)),
        scene("Since then, France keeps moving him from prison to prison... so no one can plan the next helicopter.", "cell_block", title="NO MORE RIDES"),
    ]})

# ---------------------------------------------------------------- 4 Antwerp diamond heist 2003
LN = C("thief", hair="short", skin=0)
STORIES.append({
    "id": "004_antwerp_diamond_heist",
    "title": "A Half-Eaten Sandwich Ruined a $100M Heist",
    "description": "In 2003, thieves beat ten layers of security at the Antwerp Diamond Centre. They were caught because of a half-eaten sandwich.",
    "tags": ["antwerp diamond heist", "notarbartolo", "heist", "diamonds", "true story"],
    "sources": ["Wired: The Untold Story of the World's Biggest Diamond Heist (2009)", "BBC News: Antwerp diamond heist convictions"],
    "scenes": [
        scene("This heist was perfect... until a sandwich ruined it.", "vault", props=[{"kind": "diamond", "x": 0.5, "y": 0.45, "scale": 0.8, "wobble": 8}], stamp="RUINED", stamp_at=0.6),
        scene("2003. Antwerp, Belgium. A diamond vault with ten layers of security.", "vault", title="10 LAYERS", zoom=0.12),
        scene("So the thief, Leonardo Notarbartolo, rented an office in the building, and studied it for years.", "office", chars=[dict(LN, x=0.5, name="Notarbartolo", mood="sly", pose="point")]),
        scene("One weekend, his crew walks in. Heat sensor? Sprayed with hairspray. Light sensor? Covered with tape.", "vault",
              chars=[dict(LN, x=0.3, mood="sly", pose="hold"), C("thief", x=0.7, skin=1, facing="left", mood="sly")], bubble=bub("Shhh.", at=0.3)),
        scene("They empty more than a hundred safe deposit boxes. Over one hundred million dollars.", "vault",
              props=[{"kind": "diamond", "x": 0.3, "y": 0.4, "at": 0.1, "scale": 0.6}, {"kind": "money", "x": 0.65, "y": 0.5, "at": 0.3, "scale": 0.7}], title="$100,000,000+"),
        scene("But on the way home, they stop in a forest to dump the evidence.", "yard", chars=[C("thief", x=0.5, skin=1, mood="sly", pose="hold")], bubble=bub("No one will look here.", at=0.5)),
        scene("A farmer finds the bags. Inside: vault tapes, and a half eaten salami sandwich.", "yard",
              chars=[C("civilian", x=0.5, hair="curly", hair_color=[120, 120, 120], mood="shock", eyes="wide", pose="up")], bubble=bub("A SANDWICH?", at=0.6)),
        scene("Police trace the receipts in the bags... straight to Notarbartolo.", "office",
              chars=[C("police", x=0.3, mood="angry", pose="point"), dict(LN, x=0.72, facing="left", mood="worried", eyes="wide")], bubble=bub("Nice sandwich.", at=0.5)),
        scene("He got ten years in prison. But most of the diamonds? Still missing today.", "desk", stamp="STILL MISSING", stamp_at=0.5,
              props=[{"kind": "diamond", "x": 0.5, "y": 0.5, "scale": 0.7, "wobble": 6}]),
    ]})

# ---------------------------------------------------------------- 5 Great Escape 1944
STORIES.append({
    "id": "005_great_escape_1944",
    "title": "76 Men Crawled Out. Only 3 Made It Home.",
    "description": "In March 1944, Allied airmen escaped the German camp Stalag Luft III through a tunnel they called Harry.",
    "tags": ["great escape", "stalag luft iii", "ww2", "tunnel escape", "true story"],
    "sources": ["Imperial War Museums: The real Great Escape", "Royal Air Force Museum: The Great Escape"],
    "scenes": [
        scene("Six hundred prisoners helped dig this tunnel. Only three made it home.", "tunnel", title="ONLY 3", zoom=0.15),
        scene("1944. A Nazi prison camp for Allied airmen, built on sand, so any tunnel would collapse.", "yard", chars=[C("guard", x=0.5, mood="sly", pose="hips")], bubble=bub("Dig all you want.", at=0.5)),
        scene("So the prisoners held up the walls with boards from their own beds.", "tunnel", chars=[C("prisoner", x=0.5, hair="short", hair_color=[180, 130, 60], mood="sly", pose="hold")]),
        scene("But where do you hide tons of yellow sand? In bags inside your trousers, shaken out while walking in the yard.", "yard",
              chars=[C("prisoner", x=0.25, walk=0.3, hair="slick", mood="sly"), C("guard", x=0.8, facing="left", mood="neutral")], bubble=bub("Lovely day for a walk.", at=0.6)),
        scene("Their tunnel, Harry, ran thirty feet underground, and over three hundred feet long.", "tunnel", zoom=0.2),
        scene("On March 24th, they start crawling out. But the tunnel is too short. It comes up before the trees, right near a guard tower.", "roof", searchlight=True,
              chars=[C("prisoner", x=0.3, mood="worried", eyes="wide", pose="up")], bubble=bub("We're short!", at=0.6)),
        scene("Seventy six men get out. Then a guard spots number seventy seven.", "yard",
              chars=[C("guard", x=0.7, facing="left", mood="shock", eyes="wide", pose="point")], bubble=bub("HALT!", at=0.55)),
        scene("So a massive manhunt begins. Seventy three are caught. Fifty are executed.", "office", stamp="73 CAUGHT", stamp_at=0.4),
        scene("Only three reach freedom. Two Norwegians... and one Dutchman.", "street_night",
              chars=[C("civilian", x=0.25, hair="short", hair_color=[220, 190, 120], mood="happy", enter="pop", enter_at=0.2), C("civilian", x=0.5, hair="slick", mood="happy", enter="pop", enter_at=0.4), C("civilian", x=0.75, hair="curly", mood="happy", enter="pop", enter_at=0.75)]),
    ]})

# ---------------------------------------------------------------- 6 Hatton Garden 2015
OLD = C("thief", hair="bald", skin=0)
STORIES.append({
    "id": "006_hatton_garden_2015",
    "title": "How Did a Gang of Grandpas Rob a £14M Vault?",
    "description": "In 2015, a gang of men mostly in their 60s and 70s drilled into a London safe deposit vault over Easter weekend.",
    "tags": ["hatton garden heist", "london", "heist", "true story"],
    "sources": ["BBC News: Hatton Garden raid (2015-2016)", "Metropolitan Police: Hatton Garden investigation"],
    "scenes": [
        scene("These grandpas pulled off one of the biggest burglaries in British history.", "street_night",
              chars=[dict(OLD, x=0.3, mood="sly", enter="pop"), C("thief", x=0.7, hair="curly", hair_color=[200, 200, 200], skin=1, facing="left", mood="sly", enter="pop", enter_at=0.2)]),
        scene("Easter weekend, 2015. London. They climb down an elevator shaft to a vault.", "corridor", title="EASTER 2015", chars=[dict(OLD, x=0.5, mood="sly")]),
        scene("They drill three holes through half a meter of concrete.", "vault", shake=True, shake_len=99, props=[{"kind": "drill", "x": 0.5, "y": 0.5, "wobble": 5}]),
        scene("But behind the wall, there's a metal cabinet, bolted to the floor. They're stuck.", "vault", chars=[dict(OLD, x=0.5, mood="angry", pose="up")], bubble=bub("You're kidding me.", at=0.6)),
        scene("So they go home, buy new tools, and come back two nights later.", "street_night", chars=[dict(OLD, x=0.1, walk=0.55, mood="sly")], bubble=bub("Round two.", at=0.5)),
        scene("This time, they get in, and empty seventy three boxes of gold, gems, and cash.", "vault",
              props=[{"kind": "diamond", "x": 0.3, "y": 0.4, "at": 0.2, "scale": 0.5}, {"kind": "money", "x": 0.65, "y": 0.5, "at": 0.4, "scale": 0.7}]),
        scene("But they're old school. Police track their cars, and secretly record them bragging in a pub.", "street_night",
              chars=[dict(OLD, x=0.3, mood="happy"), C("thief", x=0.7, hair="curly", hair_color=[200, 200, 200], skin=1, facing="left", mood="happy")], bubble=bub("Biggest job ever!", at=0.6)),
        scene("They all went to prison. But some of the loot? Never found.", "office", stamp="NEVER FOUND", stamp_at=0.5),
    ]})

# ---------------------------------------------------------------- 7 Dillinger wooden gun 1934
JD = C(hair="slick", hair_color=[60, 40, 25], skin=0, tag="1934")
STORIES.append({
    "id": "007_dillinger_wooden_gun",
    "title": "His Gun Was Made of Wood. The Guards Never Knew.",
    "description": "In March 1934, bank robber John Dillinger broke out of the 'escape-proof' Crown Point jail in Indiana with a fake wooden gun.",
    "tags": ["john dillinger", "crown point", "wooden gun", "jailbreak", "true story"],
    "sources": ["FBI: John Dillinger (fbi.gov/history/famous-cases/john-dillinger)"],
    "scenes": [
        scene("This man broke out of jail... with a gun made of wood.", "cell_block", chars=[dict(JD, x=0.5, mood="sly", pose="point")], stamp="FAKE GUN", stamp_at=0.6),
        scene("1934. John Dillinger, America's most wanted bank robber, is locked in a jail the newspapers call escape proof.", "cell_block",
              chars=[dict(JD, x=0.5, name="John Dillinger", mood="sly", pose="hips")], title="ESCAPE PROOF?"),
        scene("So he carves a pistol out of wood, and blackens it with shoe polish.", "cell", chars=[dict(JD, x=0.4, pose="hold", mood="sly")], bubble=bub("Looks real enough.", at=0.6)),
        scene("He points it at a guard. And the guard believes it.", "cell_block", shake=True,
              chars=[dict(JD, x=0.3, pose="point", mood="angry"), C("guard", x=0.72, facing="left", mood="shock", eyes="wide", pose="up")], bubble=bub("Open up. Now.", at=0.2)),
        scene("So Dillinger locks the guards in cells, grabs two real machine guns, and walks out the front door.", "corridor", chars=[dict(JD, x=0.15, walk=0.55, mood="happy")]),
        scene("But how do you get out of town? He steals the sheriff's own car.", "street_night", chars=[dict(JD, x=0.1, walk=0.7, mood="happy")], bubble=bub("Thanks, sheriff!", at=0.6)),
        scene("The escape made him a legend. But four months later, FBI agents caught up with him outside a Chicago movie theater.", "street_night",
              chars=[C("agent", x=0.3, mood="angry", pose="point"), dict(JD, outfit="suit", x=0.72, facing="left", mood="shock", eyes="wide")]),
        scene("It was his last escape.", "office", stamp="THE END", stamp_at=0.2),
    ]})

# ---------------------------------------------------------------- 8 Gardner Museum 1990
STORIES.append({
    "id": "008_gardner_museum_heist",
    "title": "Two 'Cops' Stole $500M of Art. It's Never Been Found.",
    "description": "In March 1990, two men dressed as police tricked their way into Boston's Isabella Stewart Gardner Museum. The 13 artworks are still missing.",
    "tags": ["gardner museum heist", "art heist", "boston", "unsolved", "true story"],
    "sources": ["FBI: Isabella Stewart Gardner Museum Theft", "Isabella Stewart Gardner Museum: The Theft"],
    "scenes": [
        scene("Two cops walked into a museum... and stole five hundred million dollars of art.", "office", chars=[C("police", x=0.3, mood="sly"), C("police", x=0.7, skin=1, facing="left", mood="sly")], title="$500,000,000"),
        scene("March 18th, 1990. Boston. 1 a.m. Two police officers knock on the museum door.", "street_night",
              chars=[C("police", x=0.3, mood="neutral"), C("police", x=0.55, skin=1, mood="neutral")], bubble=bub("Police. Open up.", at=0.6)),
        scene("The night guard lets them in. But they're not police.", "office", chars=[C("guard", x=0.7, facing="left", mood="shock", eyes="wide", pose="up")], stamp="FAKE COPS", stamp_at=0.55),
        scene("So they handcuff both guards, and tape them up in the basement.", "corridor", chars=[C("guard", x=0.5, mood="worried", eyes="wide")], bubble=bub("Mmmph!", at=0.5)),
        scene("Then, for eighty one minutes, they cut masterpieces right out of their frames.", "office", chars=[C("police", x=0.5, mood="sly", pose="hold")], bubble=bub("Don't need the frame.", at=0.5)),
        scene("Thirteen artworks. Rembrandt. Vermeer. Gone.", "office", title="13 GONE"),
        scene("The museum offers a ten million dollar reward.", "desk", props=[{"kind": "money", "x": 0.5, "y": 0.45, "scale": 0.9, "wobble": 5}], title="$10,000,000"),
        scene("No one has ever claimed it. And today, the empty frames still hang on the walls... waiting.", "office", stamp="UNSOLVED", stamp_at=0.6),
    ]})

for s in STORIES:
    (Q / f"{s['id']}.json").write_text(json.dumps(s, indent=1))
print(f"wrote {len(STORIES)} stories to {Q}")
