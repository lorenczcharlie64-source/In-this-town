"""Original scene cards. The short cuts retain a causal path to the ending."""

from typing import NamedTuple


class Beat(NamedTuple):
    line: str
    action: str
    cue: str = "observe"
    sfx: str = "silence"
    guest: str = ""
    extra: str = ""  # Optional lines following this beat, in story order.


class Tale(NamedTuple):
    place: str
    titles: tuple[str, ...]
    hooks: tuple[str, ...]
    comment: str
    beats: tuple[Beat, ...]
    short: dict[int, str]  # Keyed by zero-based beat. Also selects the visuals.


SHADOW = Tale(
    "house",
    (
        "The House Our Shadows Kept",
        "My Shadow Knew the Way",
        "Three Taps at Sunset",
        "The Yellow Door",
        "My Twin's Secret Meeting Place",
    ),
    (
        "My shadow knocked on a door I'd never seen.",
        "Only two people in the world know that knock. Neither of us was knocking.",
        "My twin was miles away. Her shadow was right here.",
    ),
    "What secret signal would give your best friend away?",
    (
        Beat(
            "In this town, every shadow has its own secret.",
            "Lea stands still, arms down. Her shadow lifts one arm and points sharply right in the first frame.",
            "point",
            "wind",
            extra="Usually it's something small. Mine sneaks off to feed the pigeons outside the bakery. I only know because I keep finding crumbs in the shape of little feet.",
        ),
        Beat(
            "Mine started pointing at a house nobody remembers.",
            "Follow the outstretched shadow arm to the mint house, far side of the street.",
            "house",
            "chime",
            extra="I knew every house on this street. Last summer I drew them all, right down to the dent in the green mailbox. This spot was a patch of grass between two maples.",
        ),
        Beat(
            "A yellow front door, and not even a path to it.",
            "Reveal the uninterrupted grass right up to the yellow doorstep. Lea leans over the verge.",
            "door",
            "wind",
            extra="I checked for footprints. Nothing. Even the dandelions stood straight up. The handle was just high enough for a kid, and there were two little brass plates down by the ground.",
        ),
        Beat(
            "I stepped left. My shadow stayed put.",
            "Lea sidesteps left along the curb. Keep the pointing silhouette absolutely fixed.",
            "step",
            "footsteps",
            extra="I tried a little jump. Then a big one. Then I did the dance that always made my sister laugh, just to see if I could get a reaction. One golden eye blinked.",
        ),
        Beat(
            "Then it knocked. Two quick taps, a pause, and one more.",
            "The shadow folds its pointing hand and raps twice on the yellow door, waits, then taps again.",
            "knock",
            "knock",
            extra="The sound was tiny. I felt it in the soles of my shoes. I crouched down so far my backpack slid up and bumped me on the back of the head.",
        ),
        Beat(
            "That was our knock. My twin and I invented it when we were five.",
            "Lea tilts an ear toward the door, eyebrows rising in recognition.",
            "listen",
            extra="We shared a bedroom back then. On stormy nights, one of us would start tapping on the wall. If the other one answered, we knew we were both awake. Thunder wasn't so bad with company.",
        ),
        Beat(
            "Nell was away at camp. But something under that door waved at me.",
            "A second small silhouette rises at the threshold and waves from the wrist.",
            "wave",
            "chime",
            extra="Tomorrow was our birthday. Our first one apart. I'd already tried to mail her a slice of cake. Mum caught me just in time to save the envelope.",
        ),
        Beat(
            "Left hand. Pinky curled in. I'd know that wave anywhere.",
            "Isolate the second shadow's crooked left-hand wave and catch Lea copying the gesture.",
            "twin",
            extra="She'd taught herself to wave that way with a mitten on, so I could always pick her out on a crowded skating rink. She still did it in the middle of summer.",
        ),
        Beat(
            "Our shadows had been meeting here every night.",
            "Two separate shadows touch hands at the doorstep. Lea watches from the left.",
            "meet",
            "reveal",
            extra="I could see the little hollows where they sat, side by side on the step. Each one was exactly the shape of a shadow's bottom. I laughed so hard I almost missed the sound behind me.",
        ),
        Beat(
            "Tonight, they brought us along. Nell grinned. We knocked together.",
            "Nell joins Lea on the right. The twins smile, raise their hands together and tap the yellow door.",
            "reunion",
            "knock",
            "nell",
            "She'd followed her shadow through a yellow door at camp. We had exactly until sunset to catch up. And apparently, our shadows had a whole summer's worth of gossip.",
        ),
    ),
    {
        0: "Here, every shadow has a secret.",
        1: "Mine pointed at a forgotten house.",
        4: "It knocked our secret knock.",
        7: "My twin's shadow waved back!",
        8: "They met here nightly.",
        9: "Tonight, they invited us.",
    },
)

TRUST = Tale(
    "lunch",
    (
        "Zero at Lunch",
        "The Number Over Kit",
        "Our Lunch Table Pact",
        "The Last Trust Counter",
        "The Button Under My Tray",
    ),
    (
        "I almost lost my best friend over a zero.",
        "One button could erase every score in the courtyard.",
        "My best friend stopped trusting me. Or so I thought.",
    ),
    "Would you switch off your number if you could?",
    (
        Beat(
            "In this town, everyone can see how much someone trusts you.",
            "A dial above Kit glows full as the two friends sit opposite each other with lunch trays.",
            "dial",
            "bell",
            "kit",
            "It hangs over their head when they look at you. A little blue circle for strangers. Bright gold for a hundred. Kit and I had matched for three whole years.",
        ),
        Beat(
            "My best friend's number dropped to zero during lunch.",
            "The gold trust ring above Kit drains to an empty circle. Lea freezes with her sandwich halfway up.",
            "zero",
            "chime",
            "kit",
            "I couldn't swallow my sandwich. Even the smell of chocolate brownies was making my stomach turn. Kit just kept peeling his orange.",
        ),
        Beat(
            "I thought he'd found out about the broken trophy.",
            "Lea pushes a cracked gold trophy deeper into the open backpack by her foot.",
            "hide",
            "silence",
            "kit",
            "We'd won it together at the science fair. I was supposed to take it home and polish it. I got as far as the front steps before the little gold planet snapped off.",
        ),
        Beat(
            "Then his number vanished completely.",
            "The empty circle shrinks away above Kit's head. Lea checks the space behind his hair.",
            "gone",
            "wind",
            "kit",
            "I leaned over so far that my sleeve landed in the ketchup. Kit passed me a napkin without even looking up. That somehow made me feel worse.",
        ),
        Beat(
            "Kit slid a tiny gold button across the table.",
            "Kit nudges a gold button across the slats to the edge of Lea's lunch tray.",
            "button",
            "chime",
            "kit",
            "It was the size of a pea. There was a little square of sticky stuff underneath. Something on the bottom of my tray caught the sun. Another one, exactly the same.",
        ),
        Beat(
            "He'd figured out how to turn the scores off.",
            "Kit points from the button to the clear air above him, then reaches for his orange.",
            "off",
            "reveal",
            "kit",
            "Nobody ever questioned the numbers. We just compared them. Last week two kids got into a fight over a difference of three. They couldn't even remember what the three points were for.",
        ),
        Beat(
            "I pulled out the trophy. The top rolled into his soup.",
            "Lea sets the cracked trophy on the table. The tiny gold planet rolls into Kit's soup.",
            "roll",
            "silence",
            "kit",
            "For one awful second I wished the numbers would come back. I wanted to know exactly how mad he was before I opened my mouth. Then I told him everything.",
        ),
        Beat(
            "He fished it out. Then he handed me his house key.",
            "Kit lifts the loose globe with a spoon and puts a silver key in Lea's palm.",
            "key",
            "chime",
            "kit",
            "It was on a bit of blue string, all frayed at one end. He'd been carrying it since his family got a dog. That key was the only thing he never lent anyone.",
        ),
        Beat(
            "“Can you feed my dog this weekend?”",
            "Kit grins. Lea looks down at the key and slowly closes her fist.",
            "ask",
            "silence",
            "kit",
            "He knew I remembered the special food. He knew I could get the back gate open without letting the dog out. I knew where he kept the glue for our science projects.",
        ),
        Beat(
            "I pressed my button. Best score I never saw.",
            "Lea taps the gold button and her own ring disappears. Pull back on the two friends sharing lunch.",
            "press",
            "chime",
            "kit",
            "We split the brownie after all. And on Monday we brought the trophy back to school, good as new, except for a faint smell of tomato.",
        ),
    ),
    {
        0: "Here, trust is a number.",
        1: "My best friend's hit zero.",
        3: "Then it vanished.",
        5: "He'd switched off scores!",
        7: "He handed me his key.",
        8: "“Feed my dog this weekend?”",
        9: "I switched mine off too.",
    },
)

MAYOR = Tale(
    "fair",
    (
        "My One Sentence",
        "The Mayor Believed Me",
        "A Parade Without a Sound",
        "How I Lied Before Breakfast",
        "One Nod Too Many",
    ),
    (
        "I had one sentence to save our parade. I'd already used it.",
        "I lied to the mayor. The whole town started clapping.",
        "How do you take back a lie when you can't say another word?",
    ),
    "What would you save your one sentence for?",
    (
        Beat(
            "In this town, you can only speak once a day.",
            "Lea cups a single glowing speech bead in front of her lips as parade flags unfurl.",
            "voice",
            "wind",
            extra="Most people save their sentence for dinner. Dad saves his for the football. I was saving mine for the biggest job I'd ever had.",
        ),
        Beat(
            "I accidentally used my one sentence to tell the mayor a lie.",
            "The mayor bends to listen. The bead pops as Lea opens her mouth and instantly regrets it.",
            "lie",
            "chime",
            "mayor",
            "It happened before breakfast. I was still trying to work out which way round the parade map went when she put a hand on my shoulder.",
        ),
        Beat(
            "She asked if the band was ready. I blurted out, “Absolutely!”",
            "The mayor smiles at Lea's hasty thumbs-up, lifting a ribbon to start the parade.",
            "yes",
            "silence",
            "mayor",
            "I'd practised that answer in the mirror so many times it came out all by itself. I hadn't even checked the bandstand. I turned around very slowly.",
        ),
        Beat(
            "Their bus was still two towns away.",
            "Pan across the empty bandstand to a tiny bus icon far from the finish pin on Lea's map.",
            "late",
            "paper",
            "mayor",
            "I could see their bus moving away on my map. Apparently there were two places called Buttercup Square. Our square was the one without a single musician.",
        ),
        Beat(
            "She cut the ribbon. My little parade marched into total silence.",
            "A cut ribbon falls onto the cobbles. Lea takes a hesitant marching step down the empty route.",
            "cut",
            "silence",
            "mayor",
            "I'd spent six Saturdays tying paper flowers to the railings. Now all I could hear was the wind blowing through them. Even the pigeons had picked today to be polite.",
        ),
        Beat(
            "I couldn't explain. So I stamped my foot. Twice.",
            "Lea tries to speak, shakes her head, then stamps twice on the cobbles.",
            "stamp",
            "footsteps",
            "mayor",
            "The first one was pure frustration. The second was because the first one had made a surprisingly good sound. The paving stones were hollow underneath.",
        ),
        Beat(
            "The mayor clapped back. Two stamps, one clap.",
            "The mayor mirrors the rhythm with gloved hands. Lea looks up and stamps again.",
            "clap",
            "footsteps",
            "mayor",
            "I gave her a little nod. She gave me a very serious nod back, the kind she normally saved for opening bridges. Then she rolled up her sleeves.",
        ),
        Beat(
            "By the corner, the whole street had joined in.",
            "Lea conducts with both hands as the mayor keeps time beside her and the flags pulse down the street.",
            "march",
            "footsteps",
            "mayor",
            "A baker brought out two wooden spoons. Somebody found a bucket. An upstairs window squeaked open and shut right on the beat. I think that was my dad.",
        ),
        Beat(
            "At sunset the mayor handed me her medal.",
            "The mayor pins a small gold medal to Lea's jacket. Lea glances down, then at the empty bandstand.",
            "medal",
            "reveal",
            "mayor",
            "I almost gave it back. I'd been trying to work out how to apologise all afternoon. Then she pulled a folded piece of paper from her pocket and showed me the parade plan.",
        ),
        Beat(
            "Turns out she'd cancelled the band yesterday. She was counting on us.",
            "The mayor unfolds a plan showing crossed-out instruments and two footprints. Lea laughs and stamps twice.",
            "plan",
            "paper",
            "mayor",
            "That bus was on its way to the right Buttercup Square after all. Next year I'm saving my one sentence for a very specific question.",
        ),
    ),
    {
        0: "Here, we speak once daily.",
        1: "I lied to the mayor.",
        3: "Our parade band was missing.",
        6: "I stamped. She clapped.",
        7: "Everyone joined in.",
        9: "Turns out she'd cancelled the band. We were it.",
    },
)

MEMORY = Tale(
    "shops",
    (
        "The Price of a Birthday",
        "A Jar of Saturday",
        "What I Spent on a Cake",
        "My Last Memory Coin",
        "The Bakery That Gave Change",
    ),
    (
        "I paid for a cake and forgot who it was for.",
        "One birthday cake cost exactly one perfect Saturday.",
        "The baker handed me my change. It was someone else's childhood.",
    ),
    "Which memory would you never spend?",
    (
        Beat(
            "In this town, we pay for things with memories.",
            "Lea draws a tiny luminous Saturday from her temple. A gold coin forms in her palm.",
            "coin",
            "chime",
            extra="The small ones buy small things. A spelling test will get you a stick of gum. For a decent pair of shoes you need at least a school trip.",
        ),
        Beat(
            "A birthday cake cost me one perfect Saturday.",
            "Slide the coin over a bakery counter toward a tiny iced cake.",
            "pay",
            "chime",
            extra="I picked a lemon cake with an uneven row of daisies round the edge. I remember thinking someone was going to eat those flowers first. I even asked for an extra one.",
        ),
        Beat(
            "Outside the bakery, I realised I'd forgotten whose birthday it was.",
            "Lea steps out and stops. Push in on a puzzled face reflected in the cake box lid.",
            "blank",
            "door",
            extra="I put the cake down on the step. I checked the pockets of my jacket, my bag and even the insides of my shoes. No card. Just a paper receipt.",
        ),
        Beat(
            "My receipt said I was entitled to change.",
            "Lea unfolds the receipt to find the corner punched into a coin shape.",
            "change",
            "paper",
            extra="At the very bottom was a picture of a little hand. I pressed my thumb against it. Something tickled. A dot of light worked its way up my sleeve.",
        ),
        Beat(
            "Three seconds of somebody else's Saturday.",
            "Tilt from the scrap of paper to a glowing window opening in Lea's palm.",
            "glimpse",
            "wind",
            extra="I'd heard about this. Change came from the last customer. Most people got three seconds of waiting in line, or watching the lights change at a crossing.",
        ),
        Beat(
            "I saw myself, covered in flour, laughing in a kitchen.",
            "A flour-dusted reflection of Lea laughs in the golden window.",
            "flour",
            "reveal",
            extra="There was a mixing bowl on my head. A tea towel round my shoulders. I was trying to look solemn, like a queen at a coronation. I obviously wasn't pulling it off.",
        ),
        Beat(
            "Kit came round the corner carrying an identical cake.",
            "Kit enters frame right holding a second box with the same yellow flowers.",
            "cakes",
            "footsteps",
            "kit",
            "He had the same little receipt sticking out of his pocket. He looked at me. I looked at him. Then he put his box right down next to mine.",
        ),
        Beat(
            "We'd both spent the day we became friends.",
            "The two gold coins briefly align in reflection on the cake boxes.",
            "friends",
            "chime",
            "kit",
            "We'd promised to celebrate every year on the same day, with the same cake. Even without the memory, we'd both made it to the right shop at the right time.",
        ),
        Beat(
            "“Want to start again?” I asked.",
            "Lea offers the biggest icing daisy. Kit holds out the matching flower.",
            "offer",
            "silence",
            "kit",
            "He handed me a fork. There was a little smudge of yellow icing on his nose. I pointed to it, and he dabbed some on mine for good measure.",
        ),
        Beat(
            "We ate both cakes on the curb. That Saturday's staying in my pocket.",
            "Sit the friends on the curb, laughing. Lea carefully pockets a fresh gold coin.",
            "save",
            "chime",
            "kit",
            "On the way home I passed a window full of brand new shoes. For once I didn't even stop to look.",
        ),
    ),
    {
        0: "Here, memories buy things.",
        2: "I bought a cake and forgot who for.",
        6: "Kit brought one too.",
        7: "We'd spent the day we met.",
        9: "We ate both cakes. I'm keeping this Saturday.",
    },
)

SECRET = Tale(
    "school",
    (
        "My Shadow Told the Whole School",
        "A Secret on the Wall",
        "The World's Worst Secret Keeper",
        "The Bench at Recess",
        "My Shadow Found Me a Friend",
    ),
    (
        "I brought an umbrella to school on a perfect sunny day.",
        "My shadow was about to tell the whole school my secret.",
        "I hid from the sun for three weeks. Then we had a fire drill.",
    ),
    "What would your shadow tell people first?",
    (
        Beat(
            "In this town, your shadow tells everyone your secrets.",
            "Lea clamps her mouth shut while her purple shadow talks and gestures on the school wall.",
            "point",
            "wind",
            extra="You can hear them best around noon. The schoolyard sounds like a hundred little radios all tuned to different stations. Most days it's just gossip about who likes who.",
        ),
        Beat(
            "I kept mine under an umbrella for three weeks.",
            "Lea opens a wide umbrella and the talking silhouette dissolves into shade.",
            "hide",
            "silence",
            extra="Rain or shine, I carried it everywhere. I could even open it one-handed while balancing a lunch tray. I got pretty good at guessing which hallways would catch the afternoon sun.",
        ),
        Beat(
            "Then we had a fire drill. Umbrellas stayed inside.",
            "A bell shakes. Lea joins the exit line, looking back at the umbrella by the door.",
            "drill",
            "bell",
            extra="Our teacher counted us twice. I tried to stand behind a tree, but it was the little one we'd planted on Monday. It had exactly two leaves.",
        ),
        Beat(
            "Out on the playground, mine cleared its throat.",
            "The little silhouette swells beside Lea's sneakers and taps its own throat.",
            "speak",
            "silence",
            extra="I stared at my shoes and waited for the worst. Somewhere across the playground a ball stopped bouncing. You could have heard a pencil drop.",
        ),
        Beat(
            "“She spends every recess pretending to wait for a friend.”",
            "The shadow points to a bare bench. Lea tucks her hands under her backpack straps.",
            "bench",
            "wind",
            extra="I even practised checking my watch, which was ridiculous because the battery had been flat since Christmas. Suddenly I was very interested in the gravel under my shoes.",
        ),
        Beat(
            "My face went hot. Then another voice piped up.",
            "Lea looks away as a second shadow appears at the other end of the bench.",
            "hear",
            "silence",
            extra="It was squeaky at first. Then it took a big breath, squared its tiny shoulders and spoke up so the whole playground could hear.",
        ),
        Beat(
            "“He does that too.” It was Kit's shadow.",
            "Kit blushes on the right as his shadow points at his own empty seat.",
            "kit",
            "reveal",
            "kit",
            "Kit was the kid who sat at the other end of the bench. Every single day. I always thought he was waiting for somebody from the class next door.",
        ),
        Beat(
            "We'd been sitting at opposite ends of the same bench since September.",
            "Frame the entire bench, one child at either end, with a huge empty gap.",
            "apart",
            "silence",
            "kit",
            "He asked me who I was waiting for. I looked down at our shadows. They were already in the middle, comparing notes, completely ignoring us.",
        ),
        Beat(
            "I scooted over. So did he.",
            "Both kids shuffle into the middle in two small mirrored hops.",
            "meet",
            "footsteps",
            "kit",
            "We started with the easy stuff. Favourite crisps. Favourite teacher. Then he told me the funniest thing that had ever happened to him on the bus.",
        ),
        Beat(
            "Today I waited for Kit. For real.",
            "Lea waves from the bench. Kit runs in from the right under the open umbrella.",
            "wait",
            "chime",
            "kit",
            "It was pouring, and there wasn't a single shadow in sight. I saved him the dry half of the bench anyway.",
        ),
    ),
    {
        0: "Here, shadows tell secrets.",
        4: "Mine said I only pretend to wait for a friend.",
        7: "Kit's said the same. Same bench. Opposite ends.",
        8: "We scooted over.",
        9: "Now I wait for Kit.",
    },
)

# The two flexible decks take an arbitrary town rule. Each extra follows a
# single scene, so a short cut can omit it without losing the main action.
EXTENSIONS = {
    "library": (
        "That's how things have always worked. I never even wondered whether it could be different. Until yesterday, when Kit came skidding down the street in socks and waved for me to follow him.",
        "It was wedged between a recipe book and a map of the moon. Very small. Very dusty. The cover was made from the kind of purple paper they used to hand out at nursery.",
        "I held the page up to the window. Maybe the ink had faded. Maybe there was another number at the end. Kit counted the days on his fingers, just to be sure.",
        "We had twenty minutes. Kit wanted to let the clock run down and see what happened. I thought about all the people who'd be out in the street wondering what had gone wrong.",
        "Kit hauled the little wooden drawer marked with a star out of the cabinet. It was full of cards. We tipped them onto the carpet and sorted them by colour, oldest ones first.",
        "I'd know that print anywhere. There was a little white crescent right in the middle where I'd got glue on my hand making a paper crown. Mum still had the crown somewhere.",
        "I could almost remember sitting on the carpet and picking a book because I liked the colour. Just one purple book from a whole row of red ones. Such a small thing to do.",
        "We had a big sheet of paper on the back cover. We had a pair of scissors that barely worked. And we had exactly eleven minutes to get the whole town involved.",
        "Kit ran to the front desk and rang the brass bell. I opened the doors. In less than a minute the queue stretched all the way across the square and into the bakery.",
        "Kit wanted to know which way I'd voted. I held up my clean thumb and smiled. Tomorrow morning we'll find out what everybody else thinks. Tonight I'm just a kid again.",
    ),
    "cinema": (
        "Nobody remembers when it started. My dad says it must have been a Tuesday, because on Tuesdays he works late, and he's absolutely positive he would have noticed something like that.",
        "Kit and I were the only ones there. We'd pooled our pocket money for two tickets and a tiny bag of popcorn. We sat in the front row where the seats tipped back.",
        "There was the bakery. There was the little dent in our front gate. There was even the old bus stop with the roof that leaked down the back of your neck whenever it rained.",
        "I'd filled a whole notebook with those pictures and entered it in the town's first ever film competition. My prize had been a year's supply of crayons. Green ones, naturally.",
        "We watched from the ticket window. People stopped in the middle of the pavement and looked around at each other. A man carrying a newspaper sat down on the curb and laughed.",
        "We tried twice more, just to make sure. By the third time people were starting to look up at our window. I ducked behind the red curtain and pulled Kit down beside me.",
        "The square was hardly bigger than my thumbnail. I had to borrow the little magnifying glass the ticket collector used to check coins. Kit held it steady while I thought about what to draw.",
        "Kit said the switches needed to be low enough for little kids to reach. I added a tiny step to the drawing. Then we joined the ends of the film with a little piece of tape.",
        "From our seats we could see the first switch appear on the cinema door. Then another across the road. One after another, all the way down the block, like a row of little green leaves.",
        "We've still got nine hundred green crayons in a box under my bed. Every now and then Kit asks me what I'd draw next. So far I've stuck to drawing pictures of fruit.",
    ),
}
