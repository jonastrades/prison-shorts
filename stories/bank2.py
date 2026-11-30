#!/usr/bin/env python3
"""Story bank, batch 2 (stories 009-030). Real events from public records.
Same format and retention formula as build_bank.py. Run once: python stories/bank2.py"""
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


def P(kind, x=0.5, y=0.45, **kw):
    d = {"kind": kind, "x": x, "y": y, "scale": 0.8, "wobble": 6}
    d.update(kw)
    return d


S = []


def story(sid, title, desc, tags, sources, scenes):
    S.append({"id": sid, "title": title, "description": desc, "tags": tags + ["true story"],
              "sources": sources, "scenes": scenes})


story("009_maze_prison_1983", "38 Prisoners Escaped in a Food Truck",
      "On 25 September 1983, 38 prisoners broke out of HMP Maze in Northern Ireland, the biggest prison escape in UK history.",
      ["maze prison escape", "northern ireland", "prison break"],
      ["BBC News: Maze escape 1983", "Hennessy Report (1984)"],
      [scene("Thirty eight prisoners escaped... in a food delivery truck.", "yard", title="38 ESCAPED",
             chars=[C(x=0.25, mood="sly", enter="pop"), C(x=0.5, skin=1, mood="sly", enter="pop", enter_at=0.1), C(x=0.75, skin=2, mood="sly", enter="pop", enter_at=0.2)]),
       scene("The Maze was called the most secure prison in Europe.", "cell_block", chars=[C("guard", x=0.5, mood="sly", pose="hips")], bubble=bub("Nobody gets out.", at=0.4)),
       scene("But in September 1983, prisoners in Block Seven had smuggled in pistols.", "cell", chars=[C(x=0.5, mood="sly", pose="hold")], stamp="SMUGGLED", stamp_at=0.6),
       scene("So at lunchtime, they took over their entire block. Without firing an alarm.", "corridor", chars=[C("guard", x=0.3, mood="shock", eyes="wide", pose="up"), C(x=0.7, facing="left", mood="angry", pose="point")]),
       scene("Then a food truck pulled up. They hijacked it.", "street_night", chars=[C(x=0.5, mood="sly", pose="point")], bubble=bub("Drive. Normally.", at=0.4)),
       scene("Thirty eight men hid in the back, and the truck drove right to the main gate.", "yard", shake=True, chars=[C("guard", x=0.7, facing="left", mood="worried")]),
       scene("At the gate, guards realized. A fight broke out. But the prisoners ran for the fences.", "yard", shake=True, stamp="BREAKOUT", stamp_at=0.4,
             chars=[C(x=0.3, mood="angry", pose="up", walk=0.3), C("guard", x=0.75, facing="left", mood="shock", eyes="wide")]),
       scene("Half were caught within days. The other half? Gone. The biggest jailbreak in British history.", "black", title="19 GOT AWAY")])

story("010_libby_prison_tunnel", "109 Officers Crawled Out Through Rat Hell",
      "In February 1864, 109 Union officers escaped Libby Prison in Richmond, Virginia through a tunnel dug from a rat-infested cellar.",
      ["libby prison", "civil war", "tunnel escape"],
      ["American Battlefield Trust: Libby Prison escape", "Encyclopedia Virginia: Libby Prison"],
      [scene("A hundred and nine prisoners escaped... through a cellar called Rat Hell.", "tunnel", title="RAT HELL",
             chars=[C("striped", x=0.5, mood="shock", eyes="wide", enter="pop")]),
       scene("1864. Libby Prison, Virginia. Over a thousand Union officers packed into one warehouse.", "cell_block", chars=[C("striped", x=0.3, mood="worried"), C("striped", x=0.7, skin=1, mood="worried", facing="left")]),
       scene("But under the kitchen was a dark cellar, crawling with rats. Guards never went in.", "tunnel", chars=[C("striped", x=0.5, mood="sly")], bubble=bub("Perfect.", at=0.5)),
       scene("So they dug. With a chisel and a few spittoons. In total darkness.", "tunnel", props=[P("shovel", 0.5, 0.42)], chars=[C("striped", x=0.5, mood="angry", pose="hold")]),
       scene("Seventeen days later, the tunnel was fifty feet long. And it came up in a shed outside the walls.", "street_night", stamp="BREAKTHROUGH", stamp_at=0.6),
       scene("On February ninth, 109 men crawled out, one by one.", "street_night", chars=[C("striped", x=0.2, mood="sly", walk=0.5), C("striped", x=0.4, skin=1, mood="sly", walk=0.5)]),
       scene("Forty eight were caught. Two drowned. But fifty nine made it all the way home.", "black", title="59 FREE")])

story("011_dannemora_2015", "They Left a Note: Have a Nice Day",
      "In June 2015, Richard Matt and David Sweat cut their way out of Clinton Correctional Facility in Dannemora, New York using tools smuggled in hamburger meat.",
      ["dannemora escape", "richard matt", "david sweat", "prison escape"],
      ["New York State Inspector General report (2016)", "NY Times coverage, June 2015"],
      [scene("Two killers escaped prison... and left a note saying, have a nice day.", "cell", props=[P("letter", 0.5, 0.42)], chars=[C("guard", x=0.5, mood="shock", eyes="wide", pose="up")]),
       scene("Clinton prison, New York. Nobody had escaped in over a hundred years.", "cell_block", stamp="100+ YEARS", stamp_at=0.5),
       scene("But a prison worker fell for one of the inmates. And she smuggled him power tools.", "office", chars=[C("civilian", x=0.35, mood="worried"), C(x=0.7, facing="left", mood="sly")], props=[P("drill", 0.5, 0.35)]),
       scene("How? Hidden inside frozen hamburger meat.", "desk", title="HAMBURGER", props=[P("drill", 0.5, 0.5)]),
       scene("So every night, they cut through their cell walls, and crawled through a steam pipe.", "tunnel", chars=[C(x=0.4, mood="angry", pose="hold"), C(x=0.65, skin=1, mood="angry")]),
       scene("They stuffed their beds with sweatshirts so guards saw sleeping bodies.", "cell", props=[P("dummy_head", 0.5, 0.55)], stamp="FAKE", stamp_at=0.55),
       scene("Then they popped out of a manhole, outside the walls. But their getaway driver never showed up.", "street_night", chars=[C(x=0.5, mood="shock", eyes="wide", pose="up")], bubble=bub("Where is she?!", at=0.6)),
       scene("Three weeks on foot through the woods. One was shot. One was caught. The worker went to prison too.", "black", title="CAUGHT")])

story("012_steven_russell_fake_death", "He Escaped Prison by Faking His Own Death",
      "Steven Jay Russell escaped Texas prisons four times, including in 1996 by faking a terminal illness and then his own death.",
      ["steven russell", "texas", "con man", "prison escape"],
      ["Houston Chronicle coverage", "Texas Department of Criminal Justice records"],
      [scene("This man escaped prison four times. The last time, he faked his own death.", "cell", title="4 ESCAPES", chars=[C(x=0.5, mood="sly", enter="pop")]),
       scene("Steven Russell was a con man in Texas. He once walked out dressed as a doctor.", "corridor", chars=[C("civilian", x=0.5, mood="sly", pose="hips")], bubble=bub("Doctor Russell.", at=0.4)),
       scene("He got caught. So he tried something crazier.", "cell", chars=[C(x=0.5, mood="sly")], props=[P("question", 0.5, 0.35)]),
       scene("He starved himself and faked his medical records, so it looked like he was dying.", "office", chars=[C(x=0.5, mood="worried", eyes="closed")], stamp="DYING?", stamp_at=0.55),
       scene("Therefore the prison released him to a nursing home.", "street_night", chars=[C("civilian", x=0.5, mood="sly", walk=0.3)]),
       scene("Then he called the prison, pretending to be a doctor, and reported his own death.", "desk", chars=[C("civilian", x=0.5, mood="sly", pose="hold")], bubble=bub("Sadly, he passed.", at=0.4)),
       scene("But he was caught days later. His new sentence? One hundred forty four years.", "black", title="144 YEARS")])

story("013_choi_gap_bok_food_slot", "He Escaped Through a Food Slot 15cm Tall",
      "In September 2012, Choi Gap-bok greased himself with skin ointment and slipped out of a South Korean police cell through a tiny food slot.",
      ["choi gap bok", "south korea", "prison escape"],
      ["The Korea Herald, September 2012", "BBC News: Korean suspect escapes through food slot"],
      [scene("This man escaped a jail cell... through a slot made for food trays.", "cell", title="15 CM", chars=[C(x=0.5, mood="sly", enter="pop")]),
       scene("South Korea, 2012. Choi was locked in a police station cell.", "cell", chars=[C("police", x=0.25, mood="neutral"), C(x=0.7, facing="left", mood="sly")]),
       scene("The food slot was fifteen centimeters tall. Smaller than a shoebox.", "cell", stamp="TOO SMALL", stamp_at=0.55),
       scene("But Choi did yoga. And he smeared his whole body with skin ointment.", "cell", chars=[C(x=0.5, mood="sly", pose="up")], bubble=bub("Slippery.", at=0.6)),
       scene("While three officers slept, he squeezed out head first.", "corridor", chars=[C("police", x=0.3, mood="neutral", eyes="closed"), C(x=0.7, mood="shock", eyes="wide")]),
       scene("Then he went back... and pulled his clothes out through the slot.", "corridor", chars=[C(x=0.5, mood="sly", pose="hold")]),
       scene("It took police six days to find him. And they measured the slot in disbelief.", "black", title="CAUGHT")])

story("014_jack_sheppard_newgate", "Chained to the Floor. He Still Got Out.",
      "In 1724, thief Jack Sheppard escaped London jails four times, including from a locked room in Newgate Prison while chained to the floor.",
      ["jack sheppard", "newgate prison", "london", "history"],
      ["Old Bailey Online", "Oxford Dictionary of National Biography: Jack Sheppard"],
      [scene("This thief was chained to the floor of London's worst prison. He still escaped.", "cell", title="NEWGATE", chars=[C("striped", x=0.5, mood="sly", enter="pop")]),
       scene("1724. Jack Sheppard was a small, skinny thief. He had already escaped jail three times.", "cell_block", stamp="3 ESCAPES", stamp_at=0.6),
       scene("So Newgate locked him in a room called the Castle, chained to the floor.", "cell", chars=[C("guard", x=0.3, mood="sly", pose="hips"), C("striped", x=0.7, facing="left", mood="worried")], bubble=bub("Try now, Jack.", at=0.4)),
       scene("But Jack picked his handcuffs with a nail, and climbed up the chimney.", "roof", props=[P("key", 0.5, 0.4)], chars=[C("striped", x=0.5, mood="sly", pose="up")]),
       scene("Then he broke through six locked doors. Still dragging leg irons.", "corridor", shake=True, title="6 DOORS"),
       scene("He went back for a blanket, and used it to climb down from the roof.", "street_night", chars=[C("striped", x=0.5, mood="sly", walk=0.3)]),
       scene("He was famous. But two weeks later he got drunk and was caught. Two hundred thousand people came to watch his hanging.", "black", title="200,000")])

story("015_lufthansa_heist_1978", "$5 Million Stolen. Then the Robbers Vanished.",
      "On 11 December 1978, robbers took about $5 million in cash and $875,000 in jewelry from a Lufthansa cargo vault at JFK Airport. Most of those involved were later killed.",
      ["lufthansa heist", "jfk airport", "goodfellas", "heist"],
      ["FBI records", "New York Times coverage, 1978-1979"],
      [scene("Six men pulled off the biggest cash robbery in America. Then, one by one, they disappeared.", "vault", title="$5,000,000", props=[P("money", 0.5, 0.42)]),
       scene("December 1978. JFK Airport. A Lufthansa cargo vault full of untraceable cash.", "vault", chars=[C("guard", x=0.5, mood="neutral")]),
       scene("An inside man told the gang exactly how to get in.", "office", chars=[C("civilian", x=0.3, mood="sly"), C("thief", x=0.7, facing="left", mood="sly")], bubble=bub("Three a.m. Go.", at=0.4)),
       scene("In about an hour, they loaded the van. Five million cash, plus jewels.", "vault", chars=[C("thief", x=0.4, mood="sly", pose="hold"), C("thief", x=0.65, skin=1, mood="sly")], props=[P("money", 0.5, 0.35), P("diamond", 0.75, 0.35)]),
       scene("But the boss, Jimmy Burke, got nervous. Everyone who knew could talk.", "street_night", chars=[C("suit", x=0.5, mood="angry")], stamp="LOOSE ENDS", stamp_at=0.6),
       scene("So within months, most of the crew turned up dead, or were never seen again.", "black", props=[P("question", 0.5, 0.4)]),
       scene("The money? Almost none was ever found.", "black", title="NEVER FOUND")])

story("016_baker_street_robbery", "A Radio Fan Heard Bank Robbers in Real Time",
      "In September 1971, a gang tunneled into Lloyds Bank on Baker Street, London. An amateur radio operator overheard their walkie-talkies, but police couldn't find which bank.",
      ["baker street robbery", "london", "bank heist"],
      ["The Guardian archive", "Metropolitan Police history"],
      [scene("A man at home heard a bank robbery live on his radio. But nobody could stop it.", "desk", title="ON AIR", chars=[C("civilian", x=0.5, mood="shock", eyes="wide")]),
       scene("London, 1971. A gang rented a leather shop two doors from Lloyds Bank.", "street_night", chars=[C("thief", x=0.4, mood="sly"), C("thief", x=0.6, skin=1, mood="sly")]),
       scene("Then they dug a tunnel forty feet long, under a restaurant, into the vault.", "tunnel", props=[P("shovel", 0.5, 0.42)], chars=[C("thief", x=0.5, mood="angry", pose="hold")]),
       scene("A lookout on the roof talked to them by walkie talkie.", "roof", chars=[C("thief", x=0.5, mood="sly", pose="hold")], bubble=bub("All clear.", at=0.4)),
       scene("But a radio fan nearby heard every word. So he called the police.", "desk", chars=[C("civilian", x=0.5, mood="shock", pose="point")], stamp="LISTENING", stamp_at=0.5),
       scene("Police checked seven hundred fifty banks. When they reached the right one, the vault door was locked tight.", "vault", chars=[C("police", x=0.5, mood="worried")], title="750 BANKS"),
       scene("Inside, the gang was emptying the boxes. They escaped. Weeks later, four were caught.", "black", title="CAUGHT LATER")])

story("017_securitas_depot_2006", "Fake Cops Pulled Over the Wrong Man",
      "In February 2006, robbers posing as police kidnapped the manager of the Securitas depot in Tonbridge, Kent, and stole £53 million, the largest cash robbery in British history.",
      ["securitas robbery", "tonbridge", "uk heist"],
      ["BBC News: Securitas depot robbery", "Kent Police"],
      [scene("A police car pulled this man over. It wasn't the police. And it cost fifty three million pounds.", "street_night", title="£53,000,000", chars=[C("police", x=0.3, mood="sly"), C("civilian", x=0.7, facing="left", mood="worried")]),
       scene("He was the manager of a cash depot in Kent, England.", "office", chars=[C("suit", x=0.5, mood="neutral")]),
       scene("The fake officers handcuffed him, and kidnapped his wife and son too.", "street_night", chars=[C("police", x=0.4, mood="angry", pose="point"), C("suit", x=0.7, facing="left", mood="shock", eyes="wide")], stamp="KIDNAPPED", stamp_at=0.6),
       scene("Therefore he had no choice. He let the gang into the depot.", "vault", chars=[C("suit", x=0.4, mood="worried"), C("thief", x=0.65, mood="sly")], bubble=bub("Open it.", who=1, at=0.4)),
       scene("They filled a truck with cash. They had to leave over a hundred million behind. No space.", "vault", props=[P("money", 0.35, 0.4), P("money", 0.65, 0.4)], title="TRUCK FULL"),
       scene("The family was found unharmed. Many of the gang were caught.", "office", chars=[C("police", x=0.5, mood="sly")]),
       scene("But over thirty million pounds has never been found.", "black", title="STILL MISSING")])

story("018_db_cooper_1971", "He Jumped From a Plane With $200,000",
      "On 24 November 1971, a man known as D.B. Cooper hijacked a Northwest Orient flight, collected $200,000 ransom and parachuted into the night. He was never identified.",
      ["db cooper", "hijacking", "unsolved mystery", "fbi"],
      ["FBI: D.B. Cooper Hijacking (fbi.gov/history/famous-cases/db-cooper-hijacking)"],
      [scene("This man jumped out of a plane at night, with two hundred thousand dollars. Nobody knows who he was.", "black", title="D.B. COOPER", chars=[C("suit", x=0.5, mood="sly", enter="pop")]),
       scene("1971. A calm man in a suit hands a flight attendant a note.", "office", props=[P("letter", 0.5, 0.42)], chars=[C("suit", x=0.3, mood="sly"), C("civilian", x=0.7, facing="left", mood="shock", eyes="wide")]),
       scene("It says he has a bomb. He wants money and four parachutes.", "office", stamp="BOMB", stamp_at=0.4, chars=[C("suit", x=0.5, mood="sly", pose="hold")]),
       scene("In Seattle, the FBI hands over the cash. Then the plane takes off again.", "street_night", props=[P("money", 0.5, 0.45)], chars=[C("agent", x=0.5, mood="worried")]),
       scene("Somewhere over the woods, he opens the back stairs. And jumps into a storm.", "black", shake=True, chars=[C("suit", x=0.5, mood="shock", eyes="wide", pose="up")]),
       scene("The FBI searched for decades. Then, in 1980, a boy found five thousand eight hundred dollars of the cash by a river.", "street_night", props=[P("money", 0.5, 0.45)], title="$5,800"),
       scene("The rest? Never found. Neither was he.", "black", props=[P("question", 0.5, 0.4)], title="UNSOLVED")])

story("019_brinks_mat_gold", "Robbers Expected Cash. They Found 3 Tons of Gold.",
      "On 26 November 1983, robbers broke into the Brink's-Mat warehouse at Heathrow expecting about £3 million in cash and found £26 million in gold bullion.",
      ["brinks mat", "heathrow", "gold heist", "uk heist"],
      ["BBC News: Brink's-Mat robbery", "Metropolitan Police"],
      [scene("These robbers came for three million in cash. They left with three tons of gold.", "vault", title="3 TONS", props=[P("money", 0.5, 0.42)]),
       scene("1983. A warehouse near Heathrow airport. A security guard secretly helped the gang.", "vault", chars=[C("guard", x=0.4, mood="sly"), C("thief", x=0.65, facing="left", mood="sly")]),
       scene("They tied up the guards and opened the vault. But there wasn't much cash.", "vault", chars=[C("thief", x=0.5, mood="worried")], stamp="NO CASH?", stamp_at=0.6),
       scene("Instead, there were six thousand eight hundred bars of gold.", "vault", props=[P("diamond", 0.3, 0.42), P("diamond", 0.5, 0.38), P("diamond", 0.7, 0.42)], chars=[C("thief", x=0.5, mood="shock", eyes="wide", pose="up")]),
       scene("Worth twenty six million pounds. So they loaded all of it into a van.", "street_night", title="£26,000,000"),
       scene("Police caught the inside man fast. But most of the gold was melted down and sold.", "black", chars=[C("police", x=0.5, mood="worried")]),
       scene("Police say much of it was never recovered. Some of it might be in jewelry today.", "black", props=[P("question", 0.5, 0.4)], title="LOST GOLD")])

story("020_ronnie_biggs_escape", "He Escaped Prison and Partied for 36 Years",
      "Great Train Robber Ronnie Biggs escaped Wandsworth Prison over a wall in 1965 and lived as a fugitive for 36 years, mostly in Brazil.",
      ["ronnie biggs", "great train robbery", "prison escape"],
      ["BBC News: Ronnie Biggs obituary", "National Archives"],
      [scene("This man escaped prison over a rope ladder. And stayed free for thirty six years.", "yard", title="36 YEARS", chars=[C(x=0.5, mood="sly", enter="pop")]),
       scene("Ronnie Biggs helped rob a mail train in 1963. He got thirty years.", "cell", chars=[C(x=0.5, mood="worried")], stamp="30 YEARS", stamp_at=0.6),
       scene("But in 1965, a furniture truck parked by the wall. A ladder dropped over.", "yard", props=[P("key", 0.5, 0.35)], chars=[C(x=0.5, mood="shock", eyes="wide", pose="up")]),
       scene("He climbed over and jumped onto the truck's roof. Gone.", "street_night", shake=True, chars=[C(x=0.5, mood="sly", walk=0.3)]),
       scene("He got plastic surgery in Paris, and fled to Australia. Then Brazil.", "street_night", chars=[C("civilian", x=0.5, mood="sly", pose="hips")]),
       scene("Britain tried to bring him back. But Brazil said no.", "office", chars=[C("police", x=0.35, mood="angry"), C("civilian", x=0.7, facing="left", mood="sly")], bubble=bub("Bye bye!", who=1, at=0.5)),
       scene("Then in 2001, old and sick, he flew home by choice. And went straight back to prison.", "black", title="BACK INSIDE")])

story("021_fortaleza_bank_tunnel", "A Fake Grass Company Dug Into a Bank Vault",
      "In August 2005, thieves posing as a landscaping company dug a 78-metre tunnel into the Banco Central in Fortaleza, Brazil and stole about 165 million reais.",
      ["fortaleza bank robbery", "brazil", "tunnel heist"],
      ["BBC News, August 2005", "Banco Central do Brasil"],
      [scene("This shop sold fake grass. Really, it was digging into a bank vault.", "street_night", title="FAKE GRASS", chars=[C("civilian", x=0.5, mood="sly", enter="pop")]),
       scene("Fortaleza, Brazil, 2005. A new landscaping company opened near the central bank.", "office", chars=[C("civilian", x=0.35, mood="sly"), C("civilian", x=0.65, skin=1, facing="left", mood="sly")]),
       scene("Neighbors saw trucks hauling dirt out. But that's normal for a grass company, right?", "street_night", props=[P("shovel", 0.5, 0.42)], bubble=bub("Just landscaping.", at=0.5), chars=[C("civilian", x=0.5, mood="sly")]),
       scene("For three months, they dug a tunnel the length of a football field. With lights and air conditioning.", "tunnel", chars=[C("thief", x=0.5, mood="angry", pose="hold")], title="78 METERS"),
       scene("Then over a weekend, they cut through concrete into the vault.", "vault", shake=True, props=[P("drill", 0.5, 0.42)]),
       scene("They carried out three and a half tons of banknotes.", "vault", props=[P("money", 0.35, 0.4), P("money", 0.65, 0.4)], stamp="3.5 TONS", stamp_at=0.5),
       scene("The bank found out Monday morning. Some were caught. But most of the money was never recovered.", "black", title="MONDAY")])

story("022_escobar_la_catedral", "He Built His Own Prison. Then Walked Out.",
      "In 1991, drug lord Pablo Escobar surrendered on the condition he serve time in La Catedral, a prison he built himself. In July 1992 he walked out.",
      ["pablo escobar", "la catedral", "colombia", "prison escape"],
      ["Encyclopaedia Britannica: Pablo Escobar", "Colombian government records"],
      [scene("This man built his own prison. Then he simply walked out of it.", "yard", title="LA CATEDRAL", chars=[C("suit", x=0.5, mood="sly", pose="hips", enter="pop")]),
       scene("1991. Pablo Escobar was the most wanted man in Colombia.", "office", stamp="WANTED", stamp_at=0.5),
       scene("But he made a deal. He'd surrender, only if he got to build his own prison.", "office", chars=[C("suit", x=0.35, mood="sly"), C("agent", x=0.7, facing="left", mood="worried")], bubble=bub("My rules.", at=0.5)),
       scene("It had a bar, a football field, and a view of the city. He picked the guards himself.", "yard", chars=[C("suit", x=0.5, mood="sly", pose="hips")]),
       scene("He kept running his empire from inside. So the government decided to move him.", "office", chars=[C("agent", x=0.5, mood="angry", pose="point")]),
       scene("When soldiers came, Escobar slipped out through a gap in the fence.", "street_night", chars=[C("suit", x=0.5, mood="sly", walk=0.3)], stamp="GONE", stamp_at=0.6),
       scene("He ran for sixteen months. In 1993, he was found and killed on a rooftop.", "roof", title="1993")])

story("023_billy_hayes_imrali", "He Rowed Off a Prison Island in a Storm",
      "In October 1975, American Billy Hayes escaped the Imrali island prison in Turkey by rowing a dinghy through a storm, then reached Greece. His story became Midnight Express.",
      ["billy hayes", "midnight express", "turkey", "prison escape"],
      ["Billy Hayes, Midnight Express (1977)", "New York Times coverage, 1975"],
      [scene("This man escaped a prison island by rowing through a storm.", "bay_night", title="ISLAND", chars=[C(x=0.5, y=0.62, scale=0.9, mood="worried", pose="up")]),
       scene("1970. Billy Hayes was caught at Istanbul airport with hashish taped to his body.", "office", chars=[C("police", x=0.3, mood="angry", pose="point"), C("civilian", x=0.7, facing="left", mood="shock", eyes="wide")]),
       scene("He got four years. But just before release, his sentence was changed to life.", "cell", stamp="LIFE", stamp_at=0.6, chars=[C(x=0.5, mood="shock", eyes="wide")]),
       scene("So when he was moved to a prison on an island, he made a plan.", "island_night", searchlight=True, chars=[C(x=0.5, y=0.86, scale=0.75, mood="sly")]),
       scene("During a storm, he stole a small boat and rowed seventeen miles in the dark.", "bay_night", shake=True, props=[P("raft", 0.5, 0.55)]),
       scene("Then he walked across Turkey, and swam a river into Greece.", "street_night", chars=[C("civilian", x=0.5, mood="sly", walk=0.3)]),
       scene("He made it home. His story became the movie Midnight Express.", "black", title="FREE")])

story("024_dresden_green_vault", "They Cut the Lights and Took €113M in Jewels",
      "On 25 November 2019, thieves set fire to a power box and smashed into Dresden's Green Vault, stealing 18th-century jewels valued at over €113 million.",
      ["green vault heist", "dresden", "jewel heist", "germany"],
      ["Staatliche Kunstsammlungen Dresden", "DW News coverage, 2019-2023"],
      [scene("Thieves set a fire... and the city's lights went out. Then they stole a royal treasure.", "street_night", title="BLACKOUT"),
       scene("Dresden, Germany. The Green Vault. Jewels from the seventeen hundreds.", "vault", props=[P("diamond", 0.5, 0.42)], chars=[C("guard", x=0.5, mood="neutral")]),
       scene("At 4 a.m., they burned a power box. Street lights went dark.", "street_night", shake=True, stamp="NO POWER", stamp_at=0.5),
       scene("Then they cut through a window grill, and smashed a glass case with an axe.", "vault", shake=True, chars=[C("thief", x=0.5, mood="angry", pose="up")]),
       scene("In minutes, they grabbed diamonds worth a hundred thirteen million euros.", "vault", props=[P("diamond", 0.35, 0.4), P("diamond", 0.65, 0.4)], title="€113,000,000"),
       scene("Guards watched it on camera. But they weren't allowed to go in alone.", "office", chars=[C("guard", x=0.5, mood="shock", eyes="wide", pose="up")], bubble=bub("Wait for police!", at=0.4)),
       scene("Members of a Berlin crime family were caught. And most of the jewels came back. Some, still missing.", "black", title="CAUGHT")])

story("025_louvre_jewels_2025", "They Robbed the Louvre in 7 Minutes",
      "On 19 October 2025, thieves used a truck-mounted lift to reach a window of the Louvre's Apollo Gallery and stole French crown jewels worth an estimated €88 million.",
      ["louvre heist", "paris", "crown jewels", "heist"],
      ["Louvre Museum statement, October 2025", "Paris prosecutor statements, October 2025"],
      [scene("Thieves robbed the most famous museum on Earth... in seven minutes. In daylight.", "office", title="LOUVRE", chars=[C("thief", x=0.5, mood="sly", enter="pop")]),
       scene("Paris, October 2025. The Louvre had just opened. Visitors everywhere.", "street_night", chars=[C("civilian", x=0.3, mood="neutral"), C("civilian", x=0.7, skin=1, facing="left", mood="neutral")]),
       scene("Outside, a truck with a furniture lift raised two men to a balcony window.", "roof", chars=[C("thief", x=0.5, mood="sly", pose="up")], bubble=bub("Going up.", at=0.5)),
       scene("They cut the glass with a power tool, and walked into the room of the crown jewels.", "vault", shake=True, props=[P("drill", 0.5, 0.42)]),
       scene("They smashed two cases and grabbed necklaces, earrings, and a tiara. Worth eighty eight million euros.", "vault", props=[P("diamond", 0.35, 0.4), P("diamond", 0.65, 0.4)], title="€88,000,000"),
       scene("Then they rode back down, and escaped on scooters.", "street_night", chars=[C("thief", x=0.5, mood="sly", walk=0.4)], stamp="7 MINUTES", stamp_at=0.5),
       scene("But in the rush, they dropped one thing on the street. An empress's crown.", "street_night", props=[P("diamond", 0.5, 0.55)], title="DROPPED")])

story("026_mona_lisa_theft_1911", "The Mona Lisa Wasn't Famous Until It Was Stolen",
      "On 21 August 1911, Louvre worker Vincenzo Peruggia walked out with the Mona Lisa under his smock. It was recovered in Florence in 1913, and the theft made it world famous.",
      ["mona lisa theft", "louvre", "vincenzo peruggia", "art heist"],
      ["Louvre Museum", "Smithsonian Magazine: The theft that made the Mona Lisa a masterpiece"],
      [scene("The Mona Lisa wasn't world famous... until someone stole it.", "office", title="STOLEN", props=[P("question", 0.5, 0.4)]),
       scene("Paris, 1911. A worker named Vincenzo hid overnight in a Louvre closet.", "corridor", chars=[C("civilian", x=0.5, mood="sly")]),
       scene("In the morning, he wore a white smock, just like the staff. Nobody looked twice.", "office", chars=[C("civilian", x=0.5, mood="sly", pose="hips")], bubble=bub("Just working.", at=0.4)),
       scene("He lifted the painting off the wall, hid it under his smock, and walked out.", "street_night", chars=[C("civilian", x=0.5, mood="sly", walk=0.3)], stamp="WALKED OUT", stamp_at=0.6),
       scene("Nobody noticed for a whole day. Then the whole world went crazy. Police even questioned Picasso.", "office", chars=[C("police", x=0.5, mood="shock", eyes="wide", pose="up")]),
       scene("For two years, it sat in his apartment. Then he tried to sell it to an art dealer in Florence.", "desk", chars=[C("civilian", x=0.35, mood="sly"), C("suit", x=0.7, facing="left", mood="shock", eyes="wide")]),
       scene("The dealer called police. And the Mona Lisa came home more famous than ever.", "black", title="FOUND")])

story("027_paleokostas_helicopter_twice", "Same Prison. Same Helicopter Trick. Twice.",
      "Greek robber Vassilis Paleokostas escaped Korydallos prison in Athens by helicopter in 2006, then did it again from the same prison in 2009.",
      ["vassilis paleokostas", "greece", "helicopter escape"],
      ["BBC News: Greek prisoner escapes by helicopter again (2009)", "Kathimerini coverage"],
      [scene("This man escaped prison by helicopter. Then he did it again. From the same prison.", "yard", title="TWICE", props=[P("helicopter", 0.5, 0.3)]),
       scene("Greece, 2006. Vassilis Paleokostas was in the toughest prison in Athens.", "cell_block", chars=[C(x=0.5, mood="sly")]),
       scene("A helicopter swooped over the yard. He grabbed a ladder, and flew away.", "yard", shake=True, props=[P("helicopter", 0.5, 0.25)], chars=[C(x=0.5, mood="sly", pose="up")]),
       scene("He was caught two years later. And sent back to the same prison.", "cell", chars=[C("guard", x=0.3, mood="sly", pose="hips"), C(x=0.7, facing="left", mood="worried")], bubble=bub("Not again.", at=0.4)),
       scene("So guards added more protection. But in 2009, they heard rotors again.", "yard", props=[P("question", 0.5, 0.35)], chars=[C("guard", x=0.5, mood="shock", eyes="wide", pose="up")]),
       scene("Same prison. Same partner. Another helicopter. Another rope ladder.", "yard", shake=True, props=[P("helicopter", 0.5, 0.25)], stamp="AGAIN", stamp_at=0.5),
       scene("Greece had to rethink how prisons guard the sky.", "black", title="2 FOR 2")])

story("028_colditz_glider", "Prisoners Secretly Built a Glider in the Attic",
      "In 1944-45, British prisoners at Colditz Castle secretly built a two-man glider in the attic from bed slats and sleeping bags. The war ended before it flew.",
      ["colditz", "colditz cock", "ww2", "pow escape"],
      ["Imperial War Museums: Colditz", "Channel 4 documentary: Escape from Colditz (2012)"],
      [scene("Prisoners built an aircraft inside a castle. And the guards had no idea.", "roof", title="COLDITZ", chars=[C("striped", x=0.5, mood="sly", enter="pop")]),
       scene("World War Two. Colditz Castle, a fortress on a cliff, held escape experts.", "cell_block", chars=[C("guard", x=0.5, mood="sly", pose="hips")]),
       scene("So two prisoners had a wild idea. Fly over the walls.", "cell", chars=[C("striped", x=0.4, mood="sly"), C("striped", x=0.65, skin=1, facing="left", mood="shock", eyes="wide")], bubble=bub("We fly.", at=0.4)),
       scene("They built a hidden room in the attic, and made a glider out of bed slats.", "roof", props=[P("shovel", 0.5, 0.42)], chars=[C("striped", x=0.5, mood="angry", pose="hold")]),
       scene("The wings were covered in sleeping bags. To launch it, they'd drop a bathtub full of concrete.", "roof", stamp="BATHTUB", stamp_at=0.6),
       scene("But in April 1945, the castle was freed. The glider never flew.", "yard", chars=[C("striped", x=0.5, mood="worried")]),
       scene("Until 2012, when engineers built a copy and launched it off the same roof. It flew.", "roof", title="IT FLEW")])

story("029_yoshie_shiratori_miso", "He Escaped Prison Using Miso Soup",
      "Japanese prisoner Yoshie Shiratori escaped four prisons between 1936 and 1947, including Abashiri, where he rusted the bolts of his cell with miso soup.",
      ["yoshie shiratori", "japan", "abashiri prison", "prison escape"],
      ["Abashiri Prison Museum", "Japan Times coverage"],
      [scene("This man escaped four prisons. One time, using miso soup.", "cell", title="4 PRISONS", chars=[C("striped", x=0.5, mood="sly", enter="pop")]),
       scene("Japan, 1936. Yoshie Shiratori picked his lock with a piece of wire. Escape one.", "cell", props=[P("key", 0.5, 0.4)], stamp="ESCAPE 1", stamp_at=0.6),
       scene("Next prison, he climbed straight up the walls of his cell and out a skylight. Escape two.", "cell", chars=[C("striped", x=0.5, mood="sly", pose="up")]),
       scene("So they sent him to Abashiri, the coldest prison in Japan. Chained, with no way out.", "cell_block", chars=[C("guard", x=0.5, mood="sly", pose="hips")], bubble=bub("Not here.", at=0.4)),
       scene("But every day, he spat miso soup onto the bolts of his door. Salt made them rust.", "cell", chars=[C("striped", x=0.5, mood="sly")], title="MISO"),
       scene("Then he dislocated his shoulders, and slid out through the food hatch. Escape three.", "corridor", chars=[C("striped", x=0.5, mood="shock", eyes="wide")], stamp="ESCAPE 3", stamp_at=0.6),
       scene("After escape four, a police officer offered him a cigarette. He was so moved by the kindness, he turned himself in.", "black", title="KINDNESS")])

story("030_harry_winston_disguise", "Robbers in Dresses Stole €85M of Diamonds",
      "On 4 December 2008, robbers, several disguised as women, stole about €85 million in jewels from the Harry Winston store in Paris.",
      ["harry winston robbery", "paris", "pink panthers", "jewel heist"],
      ["BBC News: Paris jewel robbery 2008", "Le Monde coverage, 2011 arrests"],
      [scene("Robbers in wigs and dresses walked into a jewelry store... and walked out with eighty five million euros.", "office", title="€85,000,000", chars=[C("thief", x=0.5, mood="sly", enter="pop")]),
       scene("Paris, 2008. Harry Winston, one of the world's most famous diamond shops.", "vault", props=[P("diamond", 0.5, 0.42)]),
       scene("Four people walked in. Three of them were men dressed as women.", "office", chars=[C("civilian", x=0.3, mood="sly"), C("civilian", x=0.5, skin=1, mood="sly"), C("civilian", x=0.7, skin=2, mood="sly")], stamp="DISGUISED", stamp_at=0.6),
       scene("Then they pulled out guns, and called every staff member by name.", "office", chars=[C("thief", x=0.5, mood="angry", pose="point")], bubble=bub("We know you.", at=0.4)),
       scene("They knew everything. So it took them only minutes to empty the cases.", "vault", props=[P("diamond", 0.35, 0.4), P("diamond", 0.65, 0.4)]),
       scene("Police were stuck for years. But a security guard had helped them from the inside.", "office", chars=[C("guard", x=0.5, mood="worried")], stamp="INSIDE JOB", stamp_at=0.5),
       scene("In 2011, police found jewels hidden in a drain pipe in Paris. And the gang was caught.", "black", title="CAUGHT")])

for s in S:
    (Q / f"{s['id']}.json").write_text(json.dumps(s, indent=1))
print(f"wrote {len(S)} stories to {Q}")
