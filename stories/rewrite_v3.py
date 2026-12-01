"""Rewrite the queued prison/heist scripts with Jonas's rules (2026-12-01).

- The first ~5 seconds say who, what (and how much), how, and the twist.
- Conversational, cause and effect, clear to a 13-year-old on one listen.
- No invented dialogue: speech bubbles are removed (they were made up).
- Same scenes and visuals; only the narration and titles change.
Run: python stories/rewrite_v3.py
"""
import json
from pathlib import Path

Q = Path(__file__).resolve().parent / "queue"

R = {
"005_great_escape_1944.json": ("76 Men Escaped a Nazi Camp. Only 3 Made It Home.", [
 "This is how seventy-six prisoners escaped a Nazi prison camp through a secret tunnel, and why only three of them made it home.",
 "It was 1944. The camp was built on soft, yellow sand, so tunnels would collapse, and the guards could spot the sand on anyone who'd been digging.",
 "So the prisoners hid the sand in little bags inside their trousers. While walking around the yard, they quietly let it trickle out and kicked it into the ground.",
 "Over a year, about six hundred men worked on the tunnel. But when they finally broke through, it came up short. Instead of reaching the trees, it ended near a guard tower.",
 "They went anyway. One by one, seventy-six men crawled out. Then a guard spotted the seventy-seventh, and the alarm went off.",
 "A huge manhunt followed, and seventy-three of them were caught. Fifty were executed on Hitler's orders.",
 "Only three made it to freedom. The tunnel was almost perfect. It was just a few meters too short.",
]),
"006_hatton_garden_2015.json": ("A Gang of Grandpas Stole £14 Million. Bragging Got Them Caught.", [
 "This is how a gang of grandpas broke into a London vault, stole about fourteen million pounds, and got caught because they couldn't stop bragging.",
 "Over Easter weekend in 2015, they snuck into a building in London's jewelry district and climbed down an elevator shaft to the vault.",
 "They drilled a hole straight through the concrete wall. But on the other side, a heavy metal cabinet was bolted to the floor, and they couldn't push it out of the way.",
 "So they gave up, went home, bought new equipment, and came back two nights later.",
 "This time the cabinet moved. They broke open seventy-three safety deposit boxes full of gold, jewels and cash.",
 "But one of them had driven his own car, and cameras caught it. Police secretly bugged the gang's cars and heard them bragging about the job.",
 "They all went to prison. But a lot of the loot has never been found.",
]),
"007_dillinger_wooden_gun.json": ("He Escaped Jail With a Fake Gun. Then Took the Sheriff's Car.", [
 "This is how America's most wanted bank robber broke out of an escape-proof jail with a fake gun, and drove away in the sheriff's own car.",
 "In 1934, John Dillinger was locked up in a small-town jail in Indiana that people said was impossible to escape.",
 "Dillinger said he carved a pistol out of wood and blackened it with shoe polish, so it would look real.",
 "He pointed it at a guard, and the guard believed it was real. So he did what Dillinger said.",
 "Dillinger locked the guards in cells, grabbed two real machine guns, and walked out.",
 "His getaway car belonged to the sheriff in charge of the jail.",
 "But his freedom didn't last. Four months later, FBI agents shot him outside a movie theater in Chicago.",
]),
"008_gardner_museum_heist.json": ("Two Fake Cops Stole $500 Million of Art. It's Still Missing.", [
 "This is how two men dressed as police officers stole half a billion dollars of art from a museum in Boston, and why nobody has found it since.",
 "It was one in the morning in 1990. Two men in police uniforms knocked on the museum's side door and said they were answering a call.",
 "The young guard on duty broke the rules and let them in. But they weren't police.",
 "They handcuffed both guards and tied them up in the basement, where nobody could see them.",
 "Then they spent over an hour in the galleries, cutting famous paintings right out of their frames.",
 "They took thirteen works of art. None have ever been found, and the empty frames still hang on the museum walls today.",
]),
"009_maze_prison_1983.json": ("38 Prisoners Broke Out by Hijacking a Food Truck", [
 "This is how thirty-eight prisoners broke out of the most secure prison in Europe by hijacking a food truck.",
 "The Maze prison in Northern Ireland held prisoners from the Irish Republican Army, and it was built so nobody could get out.",
 "But in 1983, prisoners managed to get six pistols smuggled inside.",
 "So one afternoon, they used them to take over their entire cell block and the guards inside it.",
 "Then they waited for the food delivery truck, took it over, and drove it toward the main gate.",
 "At the gate, guards realized what was happening. So the prisoners jumped out and ran for the fences.",
 "About half were caught within days, but the rest got away. It became the biggest prison escape in British history.",
]),
"010_libby_prison_tunnel.json": ("109 Prisoners Escaped Through a Cellar Full of Rats", [
 "This is how a hundred and nine prisoners escaped through a cellar so full of rats that the guards never went inside.",
 "It was 1864, during the American Civil War. Over a thousand Union officers were locked inside Libby Prison, an old warehouse in Virginia.",
 "Under the building was a dark cellar crawling with rats. The prisoners called it Rat Hell, and the guards stayed out of it.",
 "So that's where they started digging, in total darkness, using a chisel and old spittoons to carry the dirt.",
 "After seventeen days, their tunnel came up outside the prison walls.",
 "A hundred and nine men crawled out. Forty-eight were caught, but fifty-nine made it all the way back home.",
]),
"011_dannemora_2015.json": ("Two Killers Escaped With Tools Hidden in Hamburger Meat", [
 "This is how two killers cut their way out of a New York prison with tools hidden in hamburger meat, and left a note that said: have a nice day.",
 "A prison worker had grown close to the two inmates. So she agreed to help them escape.",
 "She hid hacksaw blades and drill bits inside frozen hamburger meat, and it got passed into the prison.",
 "At night they cut holes in the backs of their cells, crawled through the walls, and cut into a steam pipe that led outside.",
 "To fool the night checks, they stuffed their beds with clothes so it looked like they were sleeping.",
 "But outside, the worker who'd promised to drive them never showed up. So they were stuck on foot in the woods.",
 "Three weeks later, police shot and killed one of them. Two days after that, they shot and caught the other.",
]),
"012_steven_russell_fake_death.json": ("He Escaped Prison by Faking His Own Death", [
 "This is how a con man escaped prison by convincing everyone that he was dead.",
 "Steven Russell was a Texas con man who kept escaping. Once, he walked out of jail wearing scrubs he'd dyed to look like a doctor's.",
 "When he was caught again, he faked his medical records to make it look like he was dying of a serious illness.",
 "Because he seemed close to death, the prison moved him to a nursing home.",
 "Then he called the prison, pretended to be a doctor, and told them that Steven Russell had died.",
 "But it fell apart. He was caught soon after and sentenced to a hundred and forty-four years.",
]),
"013_choi_gap_bok_food_slot.json": ("He Escaped a Jail Cell Through the Food Slot", [
 "This is how a prisoner escaped a police cell by squeezing through a food slot smaller than a shoebox.",
 "It was 2012, in South Korea. A man named Choi was locked in a police station cell while waiting for trial.",
 "The only opening was the slot used to pass in food. It was just fifteen centimeters tall.",
 "But Choi practiced yoga and was very flexible. So he covered his body in skin ointment to make himself slippery.",
 "While the officers on duty were dozing, he squeezed through the slot head first and walked out of the station.",
 "It took police six days to find him and lock him up again.",
]),
"014_jack_sheppard_newgate.json": ("They Chained Him to the Floor. He Still Escaped.", [
 "This is how a thief who was chained to the floor of London's worst prison still managed to escape.",
 "In 1724, a young thief named Jack Sheppard had already broken out of jail three times.",
 "So when Newgate Prison caught him, they didn't just lock him up. They chained him to the floor.",
 "But he picked the locks on his handcuffs with a small nail, then climbed up the chimney.",
 "From there he broke through six locked doors and climbed down from the roof using a blanket.",
 "Two weeks later he was caught drunk. When he was hanged, around two hundred thousand people came to watch.",
]),
"015_lufthansa_heist_1978.json": ("They Stole $5 Million. Then the Robbers Started Disappearing.", [
 "This is how a gang pulled off the biggest cash robbery in American history at the time, and then started disappearing one by one.",
 "In 1978, at JFK Airport in New York, a cargo vault held millions in cash that couldn't be traced.",
 "In about an hour, a gang broke in and took around five million dollars in cash, plus jewelry.",
 "But the boss got nervous. Anyone who knew about the job could talk to the police.",
 "Over the next months, many of the people connected to the robbery were found dead or simply vanished.",
 "Almost none of the money was ever found.",
]),
"016_baker_street_robbery.json": ("A Man Heard a Bank Robbery Live on His Radio", [
 "This is how a man heard a bank robbery happening live on his radio, and the police still couldn't stop it.",
 "In London in 1971, a gang rented a shop just two doors away from a bank.",
 "From the shop, they dug a tunnel under the restaurant next door and up into the bank's vault.",
 "A lookout on a rooftop talked to them with a walkie-talkie.",
 "But a man listening on his home radio picked up their conversation by accident, and called the police.",
 "Police checked hundreds of banks across London that night, but they didn't find the right one in time.",
 "The gang got away with the loot. Four of them were caught weeks later.",
]),
"017_securitas_depot_2006.json": ("Fake Cops Pulled Him Over. It Cost £53 Million.", [
 "This is how a gang dressed as police pulled over one man, and walked away with fifty-three million pounds.",
 "He was the manager of a cash depot in Kent, England, where huge amounts of banknotes were stored.",
 "Driving home one night, he was pulled over by men he thought were police. They kidnapped him, and then took his wife and young son too.",
 "With his family held hostage, he had no choice. He helped the gang get inside the depot.",
 "They filled a truck with fifty-three million pounds. They left behind over a hundred million more because the truck was full.",
 "The family came home safe, and many of the gang were caught. But over thirty million pounds was never found.",
]),
"018_db_cooper_1971.json": ("He Hijacked a Plane, Jumped Out With $200,000, and Vanished", [
 "This is how a man hijacked a plane, jumped out with two hundred thousand dollars, and was never seen again.",
 "In 1971, a calm man in a suit handed a flight attendant a note.",
 "The note said he had a bomb. He wanted two hundred thousand dollars and four parachutes.",
 "When the plane landed, the FBI gave him what he wanted, and the plane took off again with him on board.",
 "Somewhere over the forests, he opened the back stairs of the plane and jumped out into the dark.",
 "Nine years later, a boy found some of the cash buried by a river.",
 "But the rest of the money was never found, and neither was he.",
]),
"019_brinks_mat_gold.json": ("They Came for Cash. They Found 3 Tons of Gold.", [
 "This is how a gang broke into a warehouse expecting a few million in cash, and drove away with three tons of gold.",
 "In 1983, near London's Heathrow Airport, a security guard at the warehouse was secretly helping the robbers.",
 "They got into the vault. But there was barely any cash inside.",
 "Instead there were six thousand eight hundred bars of gold.",
 "It was worth twenty-six million pounds. So they loaded all of it into a van.",
 "Much of it was never recovered. Some of it was probably melted down and sold, and may be in people's jewelry today.",
]),
"020_ronnie_biggs_escape.json": ("He Escaped Prison on a Rope Ladder and Stayed Free 36 Years", [
 "This is how a train robber climbed out of prison on a rope ladder, and stayed free for thirty-six years.",
 "Ronnie Biggs helped rob a mail train in England in 1963, and was sentenced to thirty years.",
 "But just over a year later, during exercise time, his friends threw a rope ladder over the prison wall, and he climbed out.",
 "He had plastic surgery to change his face, and eventually moved to Brazil.",
 "Britain wanted him back. But Brazil wouldn't send him, partly because he had a Brazilian son.",
 "In 2001, old and sick, he flew back to England by choice. Police arrested him the moment he landed.",
]),
"021_fortaleza_bank_tunnel.json": ("A Fake Lawn Company Tunneled Into a Bank Vault", [
 "This is how a gang pretended to run a fake grass company, and secretly tunneled into a bank vault.",
 "In 2005, in Brazil, a company that sold artificial lawns opened in a house near the central bank.",
 "Trucks kept carrying dirt away from the house. But for a lawn company, that didn't look strange.",
 "For three months, they dug a tunnel under the street, with lights and even air conditioning.",
 "One weekend, they broke into the vault and carried out three and a half tons of cash.",
 "Some of the gang were caught later, but most of the money was never recovered.",
]),
"022_escobar_la_catedral.json": ("He Built His Own Prison. Then Walked Right Out.", [
 "This is how the world's most powerful drug lord built his own prison, and then simply walked out of it.",
 "In 1991, Pablo Escobar was Colombia's most wanted man.",
 "He agreed to surrender, but only if he could build his own prison.",
 "It had a bar, a soccer field, and guards he picked himself.",
 "He kept running his drug business from inside. So the government decided to move him to a real prison.",
 "When soldiers came, Escobar slipped out through the fence and disappeared.",
 "About a year and a half later, police found him and he was shot dead on a rooftop.",
]),
"023_billy_hayes_imrali.json": ("He Escaped a Prison Island by Rowing Through a Storm", [
 "This is how an American prisoner escaped a Turkish prison island by stealing a boat and rowing through a storm.",
 "In 1970, Billy Hayes was caught at Istanbul airport trying to smuggle hashish.",
 "He was sentenced to four years. But near the end of it, a court changed his sentence to life.",
 "So when he was moved to a prison on an island, he started planning his escape.",
 "During a storm, he stole a small boat and rowed about seventeen miles to the mainland.",
 "Then he crossed Turkey and swam across a river into Greece.",
 "His story became the famous movie Midnight Express.",
]),
"024_dresden_green_vault.json": ("Thieves Cut the Power and Stole €113 Million in Jewels", [
 "This is how thieves cut the power to a German museum, and stole royal jewels worth a hundred and thirteen million euros in minutes.",
 "The Green Vault in Dresden holds treasures from the seventeen hundreds, covered in diamonds.",
 "Before dawn in 2019, the thieves set fire to a power box nearby, and the street lights went dark.",
 "Then they climbed through a window and smashed a glass display case with an axe.",
 "In just a few minutes, they grabbed priceless diamond jewelry and escaped.",
 "Members of a crime family were caught, and most of the jewels came back. Some are still missing.",
]),
"025_louvre_jewels_2025.json": ("They Robbed the Louvre in 7 Minutes", [
 "This is how thieves robbed the most famous museum on Earth in seven minutes, and dropped a crown on the way out.",
 "In 2025, in Paris, the Louvre had just opened for the morning.",
 "Outside, a truck with a furniture lift raised two men up to a window.",
 "They cut through the glass and went straight for the French crown jewels.",
 "They grabbed necklaces, earrings and a tiara worth eighty-eight million euros.",
 "Then they rode away on scooters.",
 "But in their rush, they dropped an empress's crown on the ground outside.",
]),
"026_mona_lisa_theft_1911.json": ("The Mona Lisa Wasn't Famous Until It Was Stolen", [
 "This is how a museum worker walked out with the Mona Lisa, and accidentally made it the most famous painting in the world.",
 "In 1911, a worker named Vincenzo Peruggia hid overnight in a closet at the Louvre in Paris.",
 "In the morning, he wore the same white smock as the museum staff, so nobody looked twice.",
 "He took the painting off the wall, hid it under his smock, and walked out.",
 "Nobody noticed it was gone for a whole day. Police even questioned the painter Pablo Picasso.",
 "Two years later, Peruggia tried to sell the painting to an art dealer in Italy.",
 "The dealer called the police. The Mona Lisa went home, more famous than ever.",
]),
"027_paleokostas_helicopter_twice.json": ("He Escaped by Helicopter. Then Did It Again.", [
 "This is how a prisoner escaped by helicopter, got caught, and then escaped the same prison by helicopter again.",
 "In 2006, Vassilis Paleokostas was locked in the toughest prison in Greece.",
 "A helicopter swooped down over the yard, he grabbed a rope ladder, and it flew him away.",
 "Two years later he was caught, and sent back to the very same prison.",
 "Guards tightened security. But in 2009, they heard helicopter blades over the yard again.",
 "Same prison, same partner, same trick. And once again, it worked.",
]),
"028_colditz_glider.json": ("Prisoners Secretly Built a Plane in a Castle Attic", [
 "This is how prisoners of war secretly built a plane inside a castle, right under the guards' noses.",
 "During World War Two, Colditz Castle in Germany held prisoners who were famous for escaping.",
 "Since the castle was surrounded by walls and guards, two prisoners decided the only way out was to fly.",
 "In a hidden attic room, they built a glider out of bed boards and sleeping bags.",
 "To launch it off the roof, they planned to drop a bathtub full of concrete as a weight.",
 "But the war ended before they could try. The glider never flew.",
 "Then in 2012, a copy was launched from the same roof, and it flew.",
]),
"029_yoshie_shiratori_miso.json": ("He Escaped 4 Prisons, Once Using Miso Soup", [
 "This is how one man escaped four Japanese prisons, once by using miso soup to rust his door.",
 "In 1936, Yoshie Shiratori picked the lock of his cell with a piece of wire, and escaped.",
 "At his next prison, he climbed the walls and got out through a skylight.",
 "So they sent him to the coldest prison in Japan, with special handcuffs.",
 "Every day, he spat miso soup onto the bolts of his door until the salt made them rust.",
 "Then he dislocated his shoulders and slid out through the small food hatch.",
 "After his fourth escape, a police officer offered him a cigarette. He was so touched, he turned himself in.",
]),
"030_harry_winston_disguise.json": ("Robbers Dressed as Women Stole €85 Million in Diamonds", [
 "This is how robbers wearing wigs and dresses walked into a famous jewelry store, and walked out with eighty-five million euros in diamonds.",
 "In 2008, the Harry Winston store in Paris was full of priceless jewelry.",
 "Four people walked in. Three of them were men disguised as women.",
 "They pulled out guns, and they called the workers by their names.",
 "That's because a security guard had been secretly helping them from the inside.",
 "Years later, police found some of the jewels hidden in a drain pipe, and the gang was arrested.",
]),
}

if __name__ == "__main__":
    for name, (title, says) in R.items():
        p = Q / name
        st = json.loads(p.read_text())
        assert len(st["scenes"]) == len(says), (name, len(st["scenes"]), len(says))
        st["title"] = title
        for sc, say in zip(st["scenes"], says):
            sc["say"] = say
            sc.pop("bubble", None)  # bubbles were invented dialogue
        p.write_text(json.dumps(st, indent=1))
        print(name, sum(len(s.split()) for s in says), "words")
