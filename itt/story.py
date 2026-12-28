"""Offline writing room. Supply a script to replace the finite local story decks."""

import re


from .tales import Beat, Tale, EXTENSIONS, MAYOR, MEMORY, SECRET, SHADOW, TRUST

STYLES = {
    "block": "Stylized Block Town, beveled toy blocks, satin paint, soft occlusion",
    "toy": "Cinematic Toy Town, molded resin, restrained bloom, subtle miniature focus",
    "cartoon": "Colorful Cartoon, squash and stretch, candy colors, bold silhouettes",
    "cozy": "Cozy Mystery, felt textures, amber window light, muted greens",
    "dark": "Dark Fantasy, deep indigo, jewel highlights, silver rim light",
    "retro": "Retro 3D, faceted low-poly geometry, limited sunset palette",
    "storybook": "Minimal Storybook, layered paper silhouettes, warm ink outlines",
}
PLACES = {
    "house": (
        "Maple Street",
        "mint house with a yellow door across unbroken grass, maple trees",
        "sunset",
    ),
    "lunch": ("Lunch courtyard", "cedar table over pale paving, terracotta school wall", "noon"),
    "fair": (
        "Buttercup Square",
        "paper flowers on railings, empty bandstand, striped flags",
        "festival day",
    ),
    "school": ("School yard", "long bench by a cream school wall and a tiny sapling", "recess"),
    "shops": ("Bakery row", "butter-yellow shopfront, glass cake counter, low curb", "afternoon"),
    "cinema": ("Pocket Cinema", "ticket window, red curtains, tiny screen, blue seats", "matinee"),
    "library": ("Town library", "oak shelves and a green reading desk beside tall windows", "dusk"),
}
AVOID = (
    "no lettering, logos, watermark, captions, unrelated props, stray characters, "
    "wardrobe changes, extra limbs or blurred faces"
)
PEOPLE = {
    "lea": (
        "Lea",
        "child",
        "warm brown",
        "bob",
        "dark brown",
        "coral jacket, navy pants, cream shoes",
        "teal backpack",
        "round brown eyes, curious brows",
        "observant, quick to act",
    ),
    "nell": (
        "Nell",
        "child",
        "warm brown",
        "bob",
        "dark brown",
        "yellow jacket, navy pants, cream shoes",
        "no accessories",
        "round brown eyes, curious brows",
        "playful, left-handed",
    ),
    "kit": (
        "Kit",
        "child",
        "tan",
        "short",
        "black",
        "blue jacket, navy pants, cream shoes",
        "rectangular glasses",
        "oval eyes, soft smile",
        "quiet, wry",
    ),
    "mayor": (
        "Mayor",
        "adult",
        "fair",
        "short",
        "silver",
        "navy jacket with gold buttons, navy pants, black shoes",
        "red sash",
        "arched brows, wide smile",
        "resourceful, theatrical",
    ),
}
CAMERA = (
    ("medium shot", "snap focus to the clue, then hold"),
    ("establishing shot", "ease out to reveal the geography"),
    ("over-the-shoulder", "arc right, keep the eyeline"),
    ("tracking shot", "glide left at walking speed"),
    ("close-up", "slow dolly in"),
    ("reaction shot", "lock off, hold the blink"),
    ("point of view", "tilt up from ground level"),
    ("medium shot", "slide right between subjects"),
    ("wide shot", "crane back to connect the clues"),
    ("close-up", "ease back to the starting axis"),
)
IDEAS = (
    "the school bell rings whenever somebody changes the future.",
    "your shadow tells everyone your secrets.",
    "bus tickets show the stop where you'll meet your best friend.",
    "we pay for things with memories.",
    "the library lends you one skill for a day.",
    "streetlights turn pink whenever someone forgives you.",
    "a goal on the football field swaps the teams' best players.",
    "the cinema shows tomorrow's most embarrassing moment.",
    "festival prizes hatch into tiny weather systems.",
    "every house moves closer to the person you miss most.",
    "park benches play back the last promise you made.",
    "the bakery sells the dreams you forgot when you woke up.",
    "your phone only takes pictures of things you can't see.",
    "every lie makes your front door a little smaller.",
    "the lost property box returns things you haven't lost yet.",
)
TWISTS = (
    "The school bell rang the moment I tried it.",
    "Only my little brother seems immune.",
    "The bus driver just handed me the reset button.",
    "My best friend has been faking it all year.",
    "Today the library posted a cure.",
    "It stopped working on our side of the street.",
    "The football team found a loophole.",
    "The cinema has footage of the first time it happened.",
    "I got to change the rule for one hour.",
    "My house is the only place it doesn't happen.",
    "Someone hid the instructions under a park bench.",
    "A baker offered to reverse it for one perfect memory.",
)


def _rule(topic):
    text = re.sub(r"^(?:in )?(?:this |a |the )?town[, ]+(?:where )?", "", topic.strip(), flags=re.I)
    text = text.strip(" .")
    if not text:
        return "In this town, " + IDEAS[0]
    if text.lower() in {"shadow", "shadows", "shadow secrets"}:
        return "In this town, " + IDEAS[1]
    if len(text.split()) <= 3 and not re.search(
        r"\b(?:is|are|can|must|speak|fly|walk|moves|move|lies)\b", text
    ):
        text = f"everybody gets one wish about {text} on their birthday"
    return "In this town, " + text + ("" if text.endswith(("!", "?")) else ".")


def ideas(topic="", count=5):
    if count < 1:
        raise ValueError("Choose at least one idea")
    topic = (topic or "").strip()
    if topic.lower() in {"shadow", "shadow secrets", "shadows"}:
        topic = IDEAS[1]
    choices = [_rule(topic)] if topic else [_rule(t) for t in IDEAS]
    result = []
    for i in range(count):
        turn, index = divmod(i, len(choices))
        pitch = choices[index]
        if topic or turn:
            twist_no = turn if topic else turn - 1
            pitch += " " + TWISTS[(index + twist_no) % len(TWISTS)]
            if twist_no >= len(TWISTS):
                pitch += f" I have {twist_no + 1} minutes to act."
        result.append(pitch)
    return result


def _custom(topic, seed):
    rule = _rule(topic)
    subject = " ".join(rule.split()[3:]).split(".")[0]
    key = subject if len(subject.split()) <= 9 else " ".join(subject.split()[:7]) + "…"
    key = key[:1].upper() + key[1:]
    # Two different dramatic frames let any rule act as evidence or as a choice.
    if seed % 2 or "cinema" in topic.lower():
        return Tale(
            "cinema",
            (
                key,
                "The Film That Started It",
                "My First Movie",
                "The Missing Last Frame",
                "A Different Ending",
            ),
            (
                "My first movie changed the whole town.",
                "I found our town rule on a reel of film.",
                "Imagine finding your childhood doodles on the big screen.",
            ),
            "Which scene would you draw for the ending?",
            (
                Beat(rule, f"Show the rule taking effect on Lea in frame one — {rule}"),
                Beat(
                    "I found out why at a Saturday matinee.",
                    "Lea steps between velvet curtains.",
                    "enter",
                    "door",
                ),
                Beat(
                    "The screen showed our street, drawn in green crayon.",
                    "Follow Lea's gaze to a child's drawing of the street.",
                ),
                Beat(
                    "I knew that crooked chimney. I'd drawn it when I was six.",
                    "Match Lea's thumb to the green crayon smudge.",
                ),
                Beat(
                    "Kit pulled the film out. Outside, the rule stopped working.",
                    "Kit lifts the film clear of a reel.",
                    "film",
                    "paper",
                    "kit",
                ),
                Beat(
                    "He put it back. Everything started again.",
                    "The reel spins. A stripe of green light crosses Kit's eyes.",
                    "spin",
                    "reveal",
                    "kit",
                ),
                Beat(
                    "One blank frame was left. Just enough to change the ending.",
                    "Kit holds up one clear frame.",
                    "frame",
                    "silence",
                    "kit",
                ),
                Beat(
                    "I drew a little switch on every front door.",
                    "Lea sketches tiny switches in green crayon.",
                    "draw",
                    "paper",
                ),
                Beat(
                    "Now everyone gets to choose.",
                    "Push in on a working green switch on the cinema door.",
                    "switch",
                    "chime",
                ),
                Beat(
                    "Kit switches his on. I keep mine off on Saturdays.",
                    "The friends exchange a grin in the doorway.",
                    "end",
                    "door",
                    "kit",
                ),
            ),
            {
                0: rule,
                3: "The cinema showed drawings I made at six.",
                4: "My pictures were running the town!",
                7: "I drew switches.",
                8: "Now everyone gets to choose.",
            },
        )
    return Tale(
        "library",
        (
            key,
            "The Day the Rule Expired",
            "The Library's Last Vote",
            "What Kit Found",
            "One Extra Page",
        ),
        (
            "Our town rule had a deadline.",
            "One stamp could change every life in town.",
            "I found the only book nobody wanted to return.",
        ),
        "Would you vote to keep the rule for another year?",
        (
            Beat(rule, f"Show the rule taking effect on Lea in frame one — {rule}"),
            Beat(
                "Yesterday Kit found the original rulebook in the library.",
                "Kit slides a thick book toward Lea.",
                "book",
                "paper",
                "kit",
            ),
            Beat(
                "There was a return date on the back. Today.",
                "Lea matches a sun symbol on the book to the calendar.",
                "date",
                "reveal",
                "kit",
            ),
            Beat(
                "At closing time the rule would disappear.",
                "A clock shadow inches toward the book.",
                "clock",
                "wind",
            ),
            Beat(
                "Only one person could renew it. Whoever borrowed it first.",
                "Lea unfolds the original borrowing card.",
                "card",
                "paper",
            ),
            Beat(
                "There was my thumbprint. Tiny. In purple paint.",
                "Lea fits her thumb over a tiny purple print.",
                "print",
                "chime",
            ),
            Beat(
                "I'd been choosing for everybody since kindergarten.",
                "Lea draws back from the ink pad, eyes wide.",
            ),
            Beat(
                "Kit handed me the stamp. I reached for the scissors instead.",
                "Kit offers a stamp. Lea picks up safety scissors.",
                "choose",
                "silence",
                "kit",
            ),
            Beat(
                "We cut the page into a thousand tiny ballots.",
                "The friends fan out tiny paper squares across the desk.",
                "vote",
                "paper",
                "kit",
            ),
            Beat(
                "Tonight the whole town votes. My thumb finally gets a rest.",
                "Lea wipes her thumb clean and seals the first ballot box.",
                "end",
                "bell",
            ),
        ),
        {
            0: rule,
            3: "Our rule was expiring.",
            6: "Only I could renew it.",
            9: "I put it to a vote instead.",
        },
    )


def _select(topic, seed):
    low = topic.lower()
    if any(low.endswith(twist.lower()) for twist in TWISTS):
        return _expand(topic, seed)
    if low in {"shadow", "shadows"}:
        return SECRET
    if "shadow" in low and any(
        w in low for w in ("house", "own secret", "tell", "secret", "school")
    ):
        return SHADOW if any(w in low for w in ("house", "own secret")) else SECRET
    if "trust" in low and any(w in low for w in ("number", "zero", "lunch")):
        return TRUST
    if "speak once" in low or "one sentence" in low:
        return MAYOR
    if "memor" in low and any(w in low for w in ("currency", "pay", "buy", "sell", "spend")):
        return MEMORY
    return _expand(topic, seed)


def _expand(topic, seed):
    tale = _custom(topic, seed)
    expanded = tuple(b._replace(extra=line) for b, line in zip(tale.beats, EXTENSIONS[tale.place]))
    return tale._replace(beats=expanded)


def _cast(key, style, seed):
    fields = (
        "name",
        "age_category",
        "skin_tone",
        "hair_style",
        "hair_color",
        "clothing",
        "accessories",
        "facial_features",
        "personality",
    )
    person = dict(zip(fields, PEOPLE[key]))
    body = "compact block body" if person["age_category"] == "child" else "tall block body"
    identity = (
        f"{person['name']}, {person['age_category']}, {body}, {person['skin_tone']} skin, "
        f"{person['hair_color']} {person['hair_style']} hair, {person['clothing']}, "
        f"{person['accessories']}, {person['facial_features']}."
    )
    return dict(
        person,
        id=key,
        body_shape=body,
        identity=identity,
        seed=seed + list(PEOPLE).index(key),
        reference_prompt=f"{style}. {identity} Neutral turntable, front, profile and back at equal scale.",
        negative_prompt=AVOID,
        allowed_expressions=["neutral", "surprise", "worry", "determination", "relief", "joy"],
    )


def _chunks(text, size=13):
    """Choose a nearby clause boundary without rewriting a word."""
    words = text.split()
    while len(words) > size + 3:
        stop = max(
            (
                i
                for i in range(size - 4, size + 4)
                if words[i - 1].rstrip('”"').endswith((".", "?", "!", ",", ";"))
            ),
            default=size,
        )
        yield " ".join(words[:stop])
        words = words[stop:]
    if words:
        yield " ".join(words)


def _script(text, topic):
    lines = [line for paragraph in re.split(r"\n\s*\n", text) for line in _chunks(paragraph)]
    subject = topic or re.split(r"[.!?]", lines[0])[0]
    title = (
        re.sub(r"^in this town,?\s+", "", subject.strip(), flags=re.I).strip(".,!?") or "My Town"
    )
    title = title[:1].upper() + title[1:]
    if len(title.split()) > 10:
        title = " ".join(title.split()[:8]) + "…"
    settings = {
        "house": ("house", "home", "porch", "street", "doorstep"),
        "lunch": ("lunch", "cafeteria"),
        "shops": ("bakery", "store", "shop"),
        "cinema": ("cinema", "theater"),
        "library": ("library", "bookshelf"),
        "fair": ("festival", "parade", "fair", "mayor"),
        "school": ("school", "class"),
    }
    tokens = re.findall(r"\w+", text.lower())
    place = max(settings, key=lambda key: sum(tokens.count(word) for word in settings[key]))
    first = lines[0].rstrip(".,!?")
    return Tale(
        place,
        (
            title,
            f"In This Town — {title}",
            f"Inside the Story of {title}",
            f"{title} | A Short Story",
            f"The World of {title}",
        ),
        (first + "…", f"Picture this. {first}…", f"Here's how it started. {first}…"),
        "Which detail would you keep in the next episode?",
        tuple(
            Beat(line, f"Stage this narration literally, without lettering — {line}")
            for line in lines
        ),
        {},
    )


def _cut(tale, target):
    beats = list(tale.beats)
    words = sum(len(b.line.split()) for b in beats)
    if target < 52 or target < words * 0.65:
        return [beats[i]._replace(line=line) for i, line in tale.short.items()]
    if target < words * 0.88:
        # Use coherent scene sequences, never drop an antecedent to hit a number.
        cuts = {
            "lunch": (0, 1, 3, 4, 5, 7, 8, 9),
            "fair": (0, 1, 2, 3, 5, 6, 9),
            "house": (0, 1, 4, 5, 6, 8, 9),
            "school": (0, 1, 2, 4, 6, 7, 8, 9),
            "shops": (0, 1, 2, 6, 7, 8, 9),
            "library": (0, 1, 3, 4, 5, 6, 8, 9),
            "cinema": (0, 1, 2, 3, 4, 5, 7, 8, 9),
        }
        if tale is TRUST:
            beats[7] = beats[7]._replace(line="Then Kit handed me his house key.")
        return [beats[i] for i in cuts[tale.place]]
    if target < words + 15:
        return beats
    remaining = target - words
    selected = []
    for i, beat in enumerate(beats):
        selected.append(beat)
        if not beat.extra or i == 0:
            continue
        allowance = max(10, round(remaining / (len(beats) - i)))
        extra = ""
        for sentence in re.split(r"(?<=[.!?])\s+", beat.extra):
            if len((extra + sentence).split()) > min(remaining, allowance + 4):
                break
            extra += sentence + " "
        remaining -= len(extra.split())
        for line in _chunks(extra):
            selected.append(
                Beat(
                    line,
                    f"Show a cutaway illustrating this detail — {line}",
                    "detail",
                    "silence",
                    beat.guest,
                )
            )
    return selected


def _direct(shot, identity, note=""):
    frame = f"{shot['framing']}, {shot['lighting']}. {shot['action']}"
    if note:
        frame += " Direction — " + note
    shot["prompt"] = f"{identity}\n{frame}"
    shot["animation"] = (
        f"{frame} Camera — {shot['movement']}. Play {shot['emotion']}. "
        "Anticipate, move, settle. Preserve weight, foot contact and eyelines."
    )
    return shot


def revise(shot, note="", revision=1):
    index = (shot["id"] - 1 + revision * 3) % len(CAMERA)
    framing, movement = CAMERA[index]
    return _direct(
        dict(shot, revision=revision, framing=framing, movement=movement),
        shot["prompt"].rsplit("\n", 1)[0],
        " ".join(note.split()),
    )


def build(topic="", duration=45, script=None, style="block", wpm=150, tone="curious", seed=0):
    if style not in STYLES or duration <= 0 or wpm <= 0:
        raise ValueError("Choose a supported style, positive duration and speaking rate")
    visual = STYLES[style]
    if script is not None:
        if not script.strip():
            raise ValueError("Missing narration")
        tale = _script(script, topic)
        beats = tale.beats
    else:
        tale = _select(topic or ideas()[0], seed)
        beats = _cut(tale, round(duration * wpm / 60))
    narration = script or " ".join(b.line for b in beats)
    count = len(narration.split())
    cast = {
        key: _cast(key, visual, seed)
        for key in ["lea", *sorted({b.guest for b in beats if b.guest})]
    }
    name, environment, time = PLACES[tale.place]
    location = f"{name}, {environment}, {time}."
    if tale in (SHADOW, SECRET):
        location += " Living shadows are dark purple silhouettes with glowing gold eyes."
    place = dict(
        id=tale.place,
        name=name,
        identity=location,
        time_of_day=time,
        seed=seed,
        reference_prompt=f"{visual}. {location} Empty set, full geography, vertical 9:16.",
    )
    lighting = f"Soft ambient bounce at {time}, natural shadows, {tone} mood"
    shots, progress, start = [], 0, 0
    parent_cue = "observe"
    for index, beat in enumerate(beats):
        progress += len(beat.line.split())
        end = round(duration * progress / count, 4)
        who = ["lea"] + ([beat.guest] if beat.guest else [])
        people = " ".join(cast[key]["identity"] for key in who)
        framing, movement = CAMERA[index % len(CAMERA)]
        emotion = ("curiosity", "worry", "resolve", "recognition", "relief")[
            index * 5 // len(beats)
        ]
        continuity = "Lea screen left, guest right when present. Keep wardrobe, light direction and prop scale."
        identity = (
            f"Vertical 9:16, {visual}. {location} {people} {continuity} "
            "Keep the lower quarter clear for captions."
        )
        shot = dict(
            id=index + 1,
            start=start,
            end=end,
            duration=round(end - start, 4),
            narration=beat.line,
            characters=who,
            location=tale.place,
            action=beat.action,
            framing=framing,
            movement=movement,
            lighting=lighting,
            negative_prompt=AVOID,
            sfx=beat.sfx,
            caption=beat.line,
            transition="cut" if index + 1 < len(beats) else "fade out",
            assets=[],
            cue=beat.cue if tale is SHADOW else "scene_" + beat.cue,
            emotion=emotion,
            revision=0,
            continuity=continuity,
        )
        if beat.cue == "detail":
            shot["detail_of"] = parent_cue
        else:
            parent_cue = beat.cue
        shots.append(_direct(shot, identity))
        start = end
    story = dict(
        title=tale.titles[0],
        titles=list(tale.titles),
        topic=topic or beats[0].line,
        narration=narration,
        tone=tone,
        style=style,
        hooks=list(tale.hooks),
        word_count=count,
        estimated_duration=round(count * 60 / wpm, 2),
        wpm=wpm,
        pronunciation="Lea rhymes with Mia.",
        voice_direction=f"{tone.capitalize()} storyteller. Punch the first image. Give the reveal room.",
    )
    tag = "#" + "".join(re.findall(r"\w+", name.title()))
    social = "\n".join(
        [
            "TITLES",
            *tale.titles,
            "",
            "ALTERNATE OPENINGS",
            *tale.hooks,
            "",
            "DESCRIPTION",
            " ".join(b.line for b in beats[:2]),
            "#InThisTown #AnimatedStory #ShortFilm " + tag,
            "",
            "THUMBNAIL TEXT",
            tale.titles[0].upper(),
            "THUMBNAIL ART",
            shots[0]["prompt"] + " Leave headline space at top. No typography.",
            "",
            "PINNED COMMENT",
            tale.comment,
            "",
        ]
    )
    return dict(
        story=story, characters=list(cast.values()), locations=[place], shots=shots, social=social
    )
