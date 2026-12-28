"""In This Town Studio command line."""

import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import audio, project, providers, render, story, validation
from .storage import read


def parser():
    ap = argparse.ArgumentParser(
        prog="itt", description="In This Town Studio • vertical short films"
    )
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Create an output folder").add_argument(
        "path", type=Path, nargs="?", default=Path("output")
    )
    sub.add_parser("doctor", help="Check installed tools without contacting a provider")
    i = sub.add_parser("ideas", help="Generate numbered premises")
    i.add_argument("--topic", default="")
    i.add_argument("--count", type=int, default=5)
    c = sub.add_parser("create", help="Write a new production package")
    c.add_argument("--topic", default="")
    c.add_argument("--duration", type=float, default=45)
    c.add_argument("--style", choices=list(story.STYLES), default="block")
    c.add_argument("--tone", default="curious")
    c.add_argument("--seed", type=int, default=0)
    c.add_argument("--wpm", type=int, default=150)
    c.add_argument("--pause", type=float, default=0.1, help="Seconds between local TTS shots")
    c.add_argument(
        "--render",
        action="store_true",
        help="Render local 3D immediately with auto speech unless overridden",
    )
    c.add_argument("--voice", help="none, auto or installed voice name")
    for name, desc in [
        ("script", "UTF-8 transcript"),
        ("audio", "Recorded narration"),
        ("alignment", "Word timestamps JSON"),
        ("music", "Licensed WAV bed"),
        ("cast", "Previous project whose lead to keep"),
        ("out", "New project directory"),
    ]:
        c.add_argument("--" + name, type=Path, help=desc)
    actions = {}
    for name, text in [
        ("storyboard", "Refresh prompts, captions and sound plan from storyboard.json"),
        ("render", "Assemble the final MP4"),
        ("captions", "Rebuild all subtitle formats"),
        ("regenerate", "Revise one shot, preserving audio and timing"),
        ("validate", "Check package files and any current movie"),
        ("export", "ZIP current deliverables"),
        ("resume", "Check project or finish an interrupted render"),
    ]:
        actions[name] = sub.add_parser(name, help=text)
        actions[name].add_argument("project", type=Path)
    actions["regenerate"].add_argument("--scene", type=int, required=True)
    actions["regenerate"].add_argument("--note", default="")
    actions["export"].add_argument("--out", type=Path)
    r = actions["render"]
    r.add_argument("--mode", choices=["town", "images", "full"], default="town")
    r.add_argument("--width", choices=[720, 1080], type=int, default=1080)
    r.add_argument(
        "--caption-style", choices=["bold", "clean", "highlight", "none"], default="bold"
    )
    for stem, value in [("voice", 1.0), ("sfx", 0.45), ("music", 0.15)]:
        r.add_argument(f"--{stem}-volume", type=float, default=value)
    g = sub.add_parser("provide", help="Send one JSON request to your configured HTTPS provider")
    g.add_argument("kind", choices=list(providers.KINDS))
    g.add_argument(
        "request", type=Path, help="Input JSON object. Only its contents leave your computer."
    )
    g.add_argument("--out", type=Path, required=True)
    g.add_argument(
        "--authorize", action="store_true", help="Permit one network call, possibly billable"
    )
    return ap


def doctor():
    print("Python", sys.version.split()[0], "• script packages available")
    for name in ("ffmpeg", "ffprobe"):
        print(name, shutil.which(name) or "missing • install FFmpeg for media")
    if shutil.which("ffmpeg"):
        enc = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True)
        for codec in ("libx264", "aac"):
            print(
                codec, "available" if codec in enc else "missing • install FFmpeg with this encoder"
            )
    for name in ("PIL", "numpy", "moderngl"):
        print(name, "found" if importlib.util.find_spec(name) else "missing • install .[render]")
    if importlib.util.find_spec("moderngl"):
        try:
            from .town import renderer

            print("OpenGL", renderer(180, 320).ctx.info["GL_RENDERER"])
        except Exception:
            print("OpenGL unavailable • try --mode images or update GPU drivers")
    print("Local speech", audio.local_engine() or "unavailable • supply --audio and --script")
    print("HTTPS gateway", "configured (untested)" if os.getenv("ITT_PROVIDER_URL") else "off")


def dispatch(a):
    cmd = a.command
    if cmd == "init":
        a.path.mkdir(exist_ok=True, parents=True)
        return a.path.resolve()
    if cmd == "doctor":
        return doctor()
    if cmd == "ideas":
        if not 1 <= a.count <= 100:
            raise ValueError("Choose 1–100 ideas")
        return "\n".join(f"{i}. {line}" for i, line in enumerate(story.ideas(a.topic, a.count), 1))
    if cmd == "provide":
        body = read(a.request)
        if not isinstance(body, dict):
            raise ValueError("Use a JSON object for the provider input")
        providers.supply(a.kind, body, a.out, providers.Gateway(a.authorize))
        return a.out
    if cmd == "create":
        if a.audio and not a.script:
            raise ValueError("Supply --script with a transcript matching the recording")
        root = project.create(
            a.out,
            topic=a.topic,
            duration=a.duration,
            style=a.style,
            wpm=a.wpm,
            seed=a.seed,
            tone=a.tone,
            voice=a.voice or ("auto" if a.render else "none"),
            pause=a.pause,
            source=a.audio,
            alignment=a.alignment,
            music=a.music,
            cast=a.cast,
            script=a.script.read_text(encoding="utf-8-sig") if a.script else None,
        )
        p = read(root / "project.json")
        print(f"{p['duration']}s • {p['provider']} • {p['timing']} captions")
        return render.produce(root) if a.render else root
    root = a.project
    if cmd == "render":
        return render.produce(
            root, a.mode, a.width, a.caption_style, a.voice_volume, a.music_volume, a.sfx_volume
        )
    if cmd == "export":
        return project.export(root, a.out)
    if cmd == "regenerate":
        data = project.refresh(root, a.scene, a.note)
    elif cmd in ("storyboard", "captions"):
        data = project.refresh(root, captions_only=cmd == "captions")
    else:
        data = validation.validate(root)
    p = data["project"]
    if cmd == "resume" and p["state"] == "rendering":
        return render.produce(root, **p["render"])
    return (
        f"{data['story']['title']} • {len(data['shots'])} shots • {p['duration']}s • "
        f"{p['state']} • {p['timing']} captions"
    )


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result = dispatch(args)
        if result is not None:
            print(result)
    except ImportError as exc:
        print(
            f"itt: {exc}. Install the render extras with python -m pip install '.[render]'",
            file=sys.stderr,
        )
        return 1
    except (
        ValueError,
        TypeError,
        OSError,
        KeyError,
        IndexError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as exc:
        print(f"itt: {exc}", file=sys.stderr)
        return 1
    return 0
