"""Project lifecycle. Timelines are seconds, indexed from zero. IDs start at one."""

import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from . import audio, story
from .storage import read, safe_tree, write
from .validation import validate


def prompt(root, shot):
    text = "\n\n".join(
        f"{k.upper()}\n{shot[k]}"
        for k in (
            "prompt",
            "negative_prompt",
            "animation",
            "framing",
            "movement",
            "lighting",
            "action",
            "continuity",
            "transition",
        )
        if shot.get(k)
    )
    write(root / f"prompts/{shot['id']:03}.txt", text + "\n")


def sound_plan(root, shots):
    write(root / "sound.json", [{k: s[k] for k in ("id", "start", "end", "sfx")} for s in shots])


def subtitles(root, p, shots):
    cues = audio.captions(shots, read(root / "words.json"))
    audio.write_captions(root, cues, p["timing"])


def create(
    dest=None,
    *,
    topic="",
    script=None,
    duration=45,
    style="block",
    wpm=150,
    tone="curious",
    seed=0,
    source=None,
    alignment=None,
    voice="none",
    pause=0.1,
    music=None,
    cast=None,
):
    if not 1 <= duration <= 3600 or not 60 <= wpm <= 350 or not 0 <= pause <= 10:
        raise ValueError("Use 1–3600 seconds, 60–350 wpm and pauses of 0–10 seconds")
    if script is not None and not script.strip():
        raise ValueError("Missing narration in script")
    if source and not script:
        raise ValueError("Include the transcript using --script")
    if not topic.strip() and not script:
        topic = story.ideas("", 5)[0]
    draft = story.build(topic, duration, script, style, wpm, tone, seed)
    if cast:
        # Adopt the previous lead identity without changing this project's local ID.
        old = read(cast / "characters.json")[0]
        lead = draft["characters"][0]
        if old["name"] != lead["name"]:
            raise ValueError("The previous lead name differs. Use the same cast when drafting.")
        draft["social"] = draft["social"].replace(lead["identity"], old["identity"])
        for shot in draft["shots"]:
            shot["prompt"] = shot["prompt"].replace(lead["identity"], old["identity"])
        draft["characters"][0] = dict(old, id=lead["id"])
    if not dest:
        slug = re.sub("[^a-z0-9]+", "-", draft["story"]["title"].lower()).strip("-")[:52] or "town"
        dest = Path("output") / slug
        i = 2
        while dest.exists():
            dest = Path("output") / f"{slug}-{i}"
            i += 1
    if dest.exists():
        raise ValueError(f"Destination exists: {dest}. Use --out with a new folder or resume.")
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        root = Path(scratch) / "project"
        (root / "assets").mkdir(parents=True)
        if music:
            if music.suffix.lower() != ".wav":
                raise ValueError("Use a licensed WAV music file")
            shutil.copyfile(music, root / "assets/music.wav")
        take = audio.prepare(root, draft["shots"], source, alignment, voice, wpm, pause)
        shots = take["shots"]
        p = dict(
            version=1,
            state="ready",
            style=style,
            seed=seed,
            fps=30,
            width=1080,
            height=1920,
            target_duration=duration,
            duration=shots[-1]["end"],
            audio=take["audio"],
            timing=take["timing"],
            provider="recorded" if source else "local" if take["audio"] else "script",
        )
        for name in ("characters", "locations", "story"):
            write(root / f"{name}.json", draft[name])
        write(root / "storyboard.json", shots)
        write(root / "project.json", p)
        write(root / "narration.txt", draft["story"]["narration"])
        write(root / "social.txt", draft["social"])
        write(root / "words.json", take["words"])
        subtitles(root, p, shots)
        sound_plan(root, shots)
        for shot in shots:
            prompt(root, shot)
        validate(root)
        root.rename(dest)
    return dest


def refresh(root, scene=None, note="", captions_only=False):
    safe_tree(root)
    p = read(root / "project.json")
    shots = read(root / "storyboard.json")
    if any(not isinstance(s.get("id"), int) or s["id"] != i for i, s in enumerate(shots, 1)):
        raise ValueError("Invalid scene IDs")
    if scene is not None:
        if not 1 <= scene <= len(shots):
            raise ValueError(f"Choose a scene from 1 to {len(shots)}")
        old = shots[scene - 1]
        shot = story.revise(old, note, old.get("revision", 0) + 1)
        shots[scene - 1] = shot
        prompt(root, shot)
        write(root / "storyboard.json", shots)
    elif captions_only:
        subtitles(root, p, shots)
    else:
        for shot in shots:
            prompt(root, shot)
        subtitles(root, p, shots)
    sound_plan(root, shots)
    p["state"] = "ready"
    p.pop("sources", None)
    write(root / "project.json", p)
    return validate(root)


def export(root, dest=None):
    p = validate(root)["project"]
    dest = dest or root.with_suffix(".zip")
    if dest.exists() or dest.resolve().is_relative_to(root.resolve()):
        raise ValueError("Use a new archive path outside the project")
    files = [
        root / name
        for name in (
            "project.json",
            "story.json",
            "storyboard.json",
            "locations.json",
            "characters.json",
            "narration.txt",
            "social.txt",
            "words.json",
            "sound.json",
            "captions.srt",
            "captions.vtt",
            "captions.json",
        )
    ]
    files.extend((root / "prompts").glob("[0-9]*.txt"))
    files.extend(
        f
        for f in (root / "assets").rglob("*")
        if f.is_file()
        and not any(x.startswith(".") for x in f.relative_to(root).parts)
        and f.suffix.lower() in {".mp4", ".mov", ".wav", ".png", ".jpg", ".jpeg", ".webp"}
    )
    if p["state"] == "rendered":
        files.append(root / "final.mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, Path(root.name) / path.relative_to(root))
    return dest
