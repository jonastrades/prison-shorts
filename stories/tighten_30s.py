#!/usr/bin/env python3
"""Tightens every queued story to about 30 seconds (Jonas, 2026-11-30): at most ~75 spoken words.
Each entry keeps the listed scenes (by original index), in order, with new narration.
Visuals, bubbles and stamps of kept scenes are unchanged. Run once after bank2.py."""
import json
from pathlib import Path

Q = Path(__file__).resolve().parent / "queue"

CUT = {
 "002_el_chapo_tunnel_2015": [
  (0, "This man walked into his prison shower... and never came out."),
  (1, "El Chapo's cell was watched by cameras, day and night."),
  (2, "But the camera had one blind spot. The shower."),
  (3, "So his men dug a tunnel almost a mile long, right to that spot."),
  (4, "It had lights, air... and a motorbike on rails."),
  (6, "By the time guards checked, he was gone."),
  (10, "He was caught months later. Today he's serving life. No showers with tunnels."),
 ],
 "003_pascal_payet_helicopters": [
  (0, "This prisoner's ride out of jail... was a helicopter."),
  (2, "In 2001, Pascal Payet's friends landed a helicopter inside his French prison."),
  (3, "He was caught. But then another helicopter freed three more prisoners. His plan."),
  (5, "So France moved him. Then, on Bastille Day 2007, a helicopter landed on the roof."),
  (6, "Gone in minutes. Again."),
  (7, "Police found him in Spain, with a new face from plastic surgery."),
  (8, "Now France keeps moving him, so nobody can plan the next ride."),
 ],
 "004_antwerp_diamond_heist": [
  (0, "This heist was perfect... until a sandwich ruined it."),
  (1, "Antwerp, 2003. A diamond vault with ten layers of security."),
  (3, "Heat sensor? Hairspray. Light sensor? Tape."),
  (4, "They emptied over a hundred boxes. A hundred million dollars."),
  (5, "But on the way home, they dumped the evidence in a forest."),
  (6, "A farmer found it. Including a half eaten salami sandwich."),
  (7, "Police traced it straight to the leader. But most of the diamonds? Still missing."),
 ],
 "005_great_escape_1944": [
  (0, "Six hundred prisoners dug this tunnel. Only three made it home."),
  (1, "1944. A Nazi camp built on sand, so tunnels would collapse."),
  (3, "So they hid the sand in their trousers, and shook it out in the yard."),
  (5, "But the tunnel came up short. Right next to a guard tower."),
  (6, "Seventy six men crawled out. Then a guard spotted number seventy seven."),
  (7, "Seventy three were caught."),
  (8, "Only three reached freedom."),
 ],
 "006_hatton_garden_2015": [
  (0, "These grandpas pulled off one of Britain's biggest burglaries."),
  (1, "Easter 2015. London. They climbed down an elevator shaft to a vault."),
  (3, "They drilled through the wall. But a metal cabinet blocked the way."),
  (4, "So they went home, bought new tools, and came back."),
  (5, "This time, they emptied seventy three boxes of gold, gems and cash."),
  (6, "But police secretly recorded them bragging in a pub."),
  (7, "They all went to prison. Some of the loot? Never found."),
 ],
 "007_dillinger_wooden_gun": [
  (0, "This man broke out of jail... with a gun made of wood."),
  (1, "1934. John Dillinger is locked in a jail called escape proof."),
  (2, "So he carves a pistol from wood, and blackens it with shoe polish."),
  (3, "He points it at a guard. And the guard believes it."),
  (4, "He locks the guards up, grabs real guns, and walks out."),
  (5, "His getaway car? The sheriff's own."),
  (7, "Four months later, the FBI caught up with him. It was his last escape."),
 ],
 "008_gardner_museum_heist": [
  (0, "Two cops walked into a museum... and stole five hundred million dollars of art."),
  (1, "Boston, 1990. 1 a.m. Two officers knock on the museum door."),
  (2, "The guard lets them in. But they're not police."),
  (3, "So they tie up the guards in the basement."),
  (4, "Then they cut masterpieces right out of their frames."),
  (7, "Thirteen artworks. Never found. The empty frames still hang there... waiting."),
 ],
 "009_maze_prison_1983": [
  (0, "Thirty eight prisoners escaped... in a food truck."),
  (1, "The Maze was called the most secure prison in Europe."),
  (2, "But in 1983, prisoners smuggled in pistols."),
  (3, "So one afternoon, they took over their whole block."),
  (4, "Then they hijacked a food truck."),
  (6, "At the gate, guards realized. But the prisoners ran for the fences."),
  (7, "Half were caught within days. The rest got away. Britain's biggest jailbreak."),
 ],
 "010_libby_prison_tunnel": [
  (0, "A hundred and nine prisoners escaped... through a cellar called Rat Hell."),
  (1, "1864. Libby Prison, Virginia. Over a thousand officers in one warehouse."),
  (2, "But guards never entered the rat filled cellar."),
  (3, "So they dug. With a chisel and spittoons. In total darkness."),
  (4, "Seventeen days later, the tunnel came up outside the walls."),
  (6, "Forty eight were caught. But fifty nine made it home."),
 ],
 "011_dannemora_2015": [
  (0, "Two killers escaped prison... and left a note saying, have a nice day."),
  (2, "A prison worker fell for one inmate. So she smuggled in power tools."),
  (3, "Hidden in frozen hamburger meat."),
  (4, "They cut through their walls, and crawled through a steam pipe."),
  (5, "Their beds were stuffed to look like sleeping bodies."),
  (6, "But outside, their getaway driver never showed up."),
  (7, "Three weeks later, one was shot. One was caught."),
 ],
 "012_steven_russell_fake_death": [
  (0, "This man escaped prison four times. Once, by faking his own death."),
  (1, "Steven Russell was a Texas con man. He once walked out dressed as a doctor."),
  (3, "Caught again, he faked his medical records to look like he was dying."),
  (4, "So the prison released him to a nursing home."),
  (5, "Then he called the prison as a doctor, and reported his own death."),
  (6, "He was caught days later. His sentence? A hundred forty four years."),
 ],
 "013_choi_gap_bok_food_slot": [
  (0, "This man escaped a jail cell... through the food slot."),
  (1, "South Korea, 2012. Choi was locked in a police cell."),
  (2, "The slot was fifteen centimeters tall. Smaller than a shoebox."),
  (3, "But he did yoga. And he covered himself in skin ointment."),
  (4, "While officers dozed, he squeezed out head first."),
  (6, "It took police six days to catch him."),
 ],
 "014_jack_sheppard_newgate": [
  (0, "This thief was chained to the floor of London's worst prison. He still escaped."),
  (1, "1724. Jack Sheppard had already escaped jail three times."),
  (2, "So Newgate chained him to the floor."),
  (3, "But he picked the cuffs with a nail, and climbed up the chimney."),
  (4, "Then he broke through six locked doors."),
  (6, "Two weeks later, he was caught drunk. Two hundred thousand people watched his hanging."),
 ],
 "015_lufthansa_heist_1978": [
  (0, "A gang pulled off America's biggest cash robbery. Then they started disappearing."),
  (1, "1978. JFK Airport. A cargo vault full of untraceable cash."),
  (3, "In about an hour, they took five million dollars, plus jewels."),
  (4, "But the boss got nervous. Anyone who knew could talk."),
  (5, "So within months, most of the crew were dead, or gone."),
  (6, "The money? Almost none was ever found."),
 ],
 "016_baker_street_robbery": [
  (0, "A man heard a bank robbery live on his radio. Nobody could stop it."),
  (1, "London, 1971. A gang rented a shop two doors from a bank."),
  (2, "They tunneled under a restaurant, into the vault."),
  (3, "A lookout on the roof used a walkie talkie."),
  (4, "But a radio fan heard every word, and called the police."),
  (5, "Police checked seven hundred fifty banks. But they missed it."),
  (6, "The gang escaped. Four were caught weeks later."),
 ],
 "017_securitas_depot_2006": [
  (0, "This man got pulled over by fake cops. It cost fifty three million pounds."),
  (1, "He managed a cash depot in England."),
  (2, "The fake officers kidnapped him, his wife, and his son."),
  (3, "So he had no choice. He let the gang in."),
  (4, "They filled a truck with cash. They left a hundred million behind. No room."),
  (6, "The family was safe. But over thirty million pounds was never found."),
 ],
 "018_db_cooper_1971": [
  (0, "This man jumped from a plane with two hundred thousand dollars. Nobody knows who he was."),
  (1, "1971. A calm man hands a flight attendant a note."),
  (2, "He has a bomb. He wants cash and parachutes."),
  (3, "The FBI pays. The plane takes off again."),
  (4, "Over the woods, he opens the back stairs, and jumps."),
  (5, "Years later, a boy found some of the cash by a river."),
  (6, "The rest? Never found. Neither was he."),
 ],
 "019_brinks_mat_gold": [
  (0, "These robbers came for three million in cash. They found three tons of gold."),
  (1, "1983. A warehouse near Heathrow. A guard was secretly helping."),
  (2, "They opened the vault. But there was barely any cash."),
  (3, "Instead, six thousand eight hundred gold bars."),
  (4, "Twenty six million pounds. So they took all of it."),
  (6, "Much of it was never recovered. Some might be in jewelry today."),
 ],
 "020_ronnie_biggs_escape": [
  (0, "This man climbed out of prison on a rope ladder. And stayed free for thirty six years."),
  (1, "Ronnie Biggs robbed a train in 1963. He got thirty years."),
  (2, "But in 1965, a ladder dropped over the wall."),
  (4, "He got plastic surgery, and fled to Brazil."),
  (5, "Britain wanted him back. Brazil said no."),
  (6, "In 2001, old and sick, he flew home. Straight back to prison."),
 ],
 "021_fortaleza_bank_tunnel": [
  (0, "This shop sold fake grass. Really, it was digging into a bank."),
  (1, "Brazil, 2005. A landscaping company opened near the central bank."),
  (2, "Trucks hauled out dirt. But that's normal for a grass company, right?"),
  (3, "For three months, they dug a tunnel with lights and air conditioning."),
  (5, "One weekend, they carried out three and a half tons of cash."),
  (6, "Most of it was never recovered."),
 ],
 "022_escobar_la_catedral": [
  (0, "This man built his own prison. Then he walked out."),
  (1, "1991. Pablo Escobar was Colombia's most wanted man."),
  (2, "He'd surrender, but only if he built his own prison."),
  (3, "It had a bar, a football field, and guards he picked himself."),
  (4, "He kept running his empire. So the government moved in."),
  (5, "Escobar slipped out through the fence."),
  (6, "Sixteen months later, he was found and killed on a rooftop."),
 ],
 "023_billy_hayes_imrali": [
  (0, "This man escaped a prison island by rowing through a storm."),
  (1, "1970. Billy Hayes was caught at Istanbul airport with hashish."),
  (2, "He got four years. Then it was changed to life."),
  (3, "So when he was moved to an island prison, he made a plan."),
  (4, "In a storm, he stole a boat and rowed seventeen miles."),
  (5, "Then he crossed Turkey, and swam into Greece."),
  (6, "His story became the movie Midnight Express."),
 ],
 "024_dresden_green_vault": [
  (0, "Thieves set a fire... and the lights went out. Then they stole a royal treasure."),
  (1, "Dresden, Germany. Jewels from the seventeen hundreds."),
  (2, "Before dawn, they burned a power box."),
  (3, "Then they smashed a glass case with an axe."),
  (4, "Diamonds worth a hundred thirteen million euros. Gone in minutes."),
  (6, "A crime family was caught. Most jewels came back. Some, still missing."),
 ],
 "025_louvre_jewels_2025": [
  (0, "Thieves robbed the most famous museum on Earth... in seven minutes."),
  (1, "Paris, 2025. The Louvre had just opened."),
  (2, "A truck with a furniture lift raised two men to a window."),
  (3, "They cut the glass, and walked in to the crown jewels."),
  (4, "Necklaces, earrings, a tiara. Eighty eight million euros."),
  (5, "Then they escaped on scooters."),
  (6, "But in the rush, they dropped an empress's crown."),
 ],
 "026_mona_lisa_theft_1911": [
  (0, "The Mona Lisa wasn't world famous... until someone stole it."),
  (1, "1911. A worker hid overnight in a Louvre closet."),
  (2, "In the morning, he wore a white smock like the staff."),
  (3, "He hid the painting under it, and walked out."),
  (4, "Nobody noticed for a day. Police even questioned Picasso."),
  (5, "Two years later, he tried to sell it."),
  (6, "The dealer called police. And the Mona Lisa came home, more famous than ever."),
 ],
 "027_paleokostas_helicopter_twice": [
  (0, "This man escaped prison by helicopter. Then he did it again."),
  (1, "Greece, 2006. Vassilis Paleokostas was in Athens' toughest prison."),
  (2, "A helicopter swooped in. He grabbed a ladder, and flew away."),
  (3, "He was caught weeks later. Sent back to the same prison."),
  (4, "Guards added security. But in 2009, they heard rotors again."),
  (5, "Same prison. Same partner. Same trick."),
 ],
 "028_colditz_glider": [
  (0, "Prisoners built an aircraft inside a castle. The guards had no idea."),
  (1, "World War Two. Colditz Castle held the best escape artists."),
  (2, "So two prisoners decided to fly over the walls."),
  (3, "In a hidden attic, they built a glider out of bed slats."),
  (4, "To launch it, they'd drop a bathtub full of concrete."),
  (5, "But the war ended first. It never flew."),
  (6, "Until 2012, when a copy launched from the same roof. It flew."),
 ],
 "029_yoshie_shiratori_miso": [
  (0, "This man escaped four prisons. One time, using miso soup."),
  (1, "Japan, 1936. He picked his lock with wire."),
  (2, "Next prison, he climbed the walls and out a skylight."),
  (3, "So they sent him to Japan's coldest prison."),
  (4, "Every day, he spat miso soup on his door bolts until they rusted."),
  (5, "Then he dislocated his shoulders, and slid out the food hatch."),
  (6, "After escape four, a cop offered him a cigarette. Touched, he turned himself in."),
 ],
 "030_harry_winston_disguise": [
  (0, "Robbers in wigs and dresses walked out with eighty five million euros of diamonds."),
  (1, "Paris, 2008. Harry Winston, a famous jewelry store."),
  (2, "Four people walked in. Three were men dressed as women."),
  (3, "They pulled guns, and called every worker by name."),
  (5, "A guard had helped them from the inside."),
  (6, "Years later, police found jewels in a drain pipe. And the gang was caught."),
 ],
}

if __name__ == "__main__":
    for sid, keep in CUT.items():
        p = Q / f"{sid}.json"
        st = json.loads(p.read_text())
        orig = st["scenes"]
        scenes = []
        for i, say in keep:
            sc = dict(orig[i])
            sc["say"] = say
            scenes.append(sc)
        st["scenes"] = scenes
        p.write_text(json.dumps(st, indent=1))
        words = sum(len(s["say"].split()) for s in scenes)
        print(f"{words:3d} words  {len(scenes)} scenes  {sid}")
