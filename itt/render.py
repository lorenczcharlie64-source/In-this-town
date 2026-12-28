"""Content-addressed, resumable shot rendering and final assembly."""

import hashlib
import json
import subprocess
from pathlib import Path

from .storage import verify_movie, write
from .validation import validate


def ffmpeg(*args, cwd=None):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, args)], cwd=cwd, check=True
    )


def assets_for(root, shot, mode):
    if mode == "town":
        return []
    base = root / "assets" / f"{shot['id']:03}"
    choices = [".png", ".jpg", ".jpeg", ".webp"]
    if mode == "full":
        choices = [".mp4", ".mov"] + choices
    for suffix in choices:
        path = base.with_suffix(suffix)
        if path.is_file():
            layers = [path]
            front = base.with_suffix(".front.png")
            if front.exists() and suffix not in (".mov", ".mp4"):
                layers.append(front)
            return layers
    raise ValueError(f"Missing {mode} asset {base}. Use one of {', '.join(choices)}")


def media(paths, n, width, height, fps, output, reverse):
    size = f"{width}:{height}"
    crop = f"scale={size}:force_original_aspect_ratio=increase,crop={size},setsar=1"
    inputs = []
    for path in paths:
        inputs.extend(
            [
                "-protocol_whitelist",
                "file",
                "-format_whitelist",
                "mov,mp4,m4a,3gp,3g2,mj2,png_pipe,jpeg_pipe,webp_pipe,image2",
                "-i",
                path.resolve(),
            ]
        )
    if paths[0].suffix in {".mp4", ".mov"}:
        # Preserve action speed. A short clip holds its final pose.
        graph = f"[0:v]{crop},setpts=PTS-STARTPTS,fps={fps},tpad=stop_mode=clone:stop={n}"
    else:

        def motion(layer, delta):
            t = f"on/{max(n - 1, 1)}"
            if reverse:
                t = f"(1-{t})"
            return (
                f"[{layer}:v]{crop},scale=iw*2:ih*2,format=yuva444p,"
                f"zoompan=z='1.04+{delta}*{t}':x='(iw-iw/zoom)*({t}*.5+.25)':"
                f"y='(ih-ih/zoom)*.4':d={n}:s={width}x{height}:fps={fps}"
            )

        graph = motion(0, 0.09)
        if len(paths) == 2:
            graph += "[bg];" + motion(1, 0.18) + "[fg];[bg][fg]overlay=shortest=1"
    fade = min(0.1, n / fps / 4)
    graph += f",fade=t=in:d={fade},fade=t=out:st={n / fps - fade}:d={fade},format=yuv420p[out]"
    ffmpeg(
        *inputs,
        "-filter_complex",
        graph,
        "-map",
        "[out]",
        "-frames:v",
        n,
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        17,
        "-preset",
        "veryfast",
        output,
    )


def fingerprint(config, paths):
    h = hashlib.sha256(json.dumps(config, sort_keys=True).encode())
    for path in paths:
        h.update(path.name.encode())
        with path.open("rb") as src:
            for chunk in iter(lambda: src.read(1024**2), b""):
                h.update(chunk)
    return h.hexdigest()[:24]


def produce(
    root: Path,
    mode="town",
    width=1080,
    caption_style="bold",
    voice_volume=1.0,
    music_volume=0.15,
    sfx_volume=0.45,
):
    import shutil
    from . import audio

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise ValueError("Install FFmpeg including ffprobe and libx264, then run itt doctor")
    data = validate(root, movie=False)
    p, shots = data["project"], data["shots"]
    cast, locations = data["characters"], data["locations"]
    if mode not in ("town", "images", "full") or width not in (720, 1080):
        raise ValueError("Invalid rendering preset")
    if caption_style not in ("none", "clean", "bold", "highlight"):
        raise ValueError("Invalid caption preset")
    if not all(0 <= v <= 3 for v in (voice_volume, music_volume, sfx_volume)):
        raise ValueError("Volume must be in [0, 3]")
    fps, height = 30, width * 16 // 9
    sources = [assets_for(root, shot, mode) for shot in shots]
    cache = root / "render"
    cache.mkdir(exist_ok=True)
    p.update(
        width=width,
        height=height,
        state="rendering",
        render=dict(
            mode=mode,
            width=width,
            caption_style=caption_style,
            voice_volume=voice_volume,
            music_volume=music_volume,
            sfx_volume=sfx_volume,
        ),
    )
    write(root / "project.json", p)
    clips = []
    for shot, paths in zip(shots, sources):
        frames = round(shot["end"] * fps) - round(shot["start"] * fps)
        if frames < 1:
            raise ValueError(f"Scene {shot['id']} is shorter than one frame")
        key = fingerprint([1, mode, shot, width, p["style"], cast, locations, frames], paths)
        clip = cache / f"{shot['id']:03}-{key}.mp4"
        clips.append(f"file '{clip.name}'")
        if clip.is_file():
            try:
                verify_movie(clip, frames / fps, width, audio=False)
                continue
            except (KeyError, ValueError, subprocess.CalledProcessError):
                pass
        print(f"Rendering shot {shot['id']}/{len(shots)}", flush=True)
        part = cache / "shot.part.mp4"
        if mode == "town":
            from . import town

            local_shot = dict(shot, start=0.0, end=frames / fps, duration=frames / fps)
            town.render([local_shot], cast, locations, p["style"], width, height, fps, part)
        else:
            media(
                paths, frames, width, height, fps, part, (shot["id"] + shot.get("revision", 0)) % 2
            )
        verify_movie(part, frames / fps, width, audio=False)
        part.replace(clip)
    write(cache / "cuts.txt", "\n".join(clips) + "\n")
    ffmpeg("-f", "concat", "-safe", "1", "-i", "cuts.txt", "-c", "copy", "picture.mp4", cwd=cache)
    music = root / "assets/music.wav"
    part = cache / "mix.part.mp4"
    audio.finish(
        root,
        cache / "picture.mp4",
        part,
        shots,
        data["captions"]["cues"],
        root / p["audio"] if p["audio"] else None,
        music if music.is_file() else None,
        voice_volume,
        music_volume,
        sfx_volume,
        caption_style,
        width,
        height,
        fps,
    )
    verify_movie(part, p["duration"], width)
    current = root / "final.mp4"
    if current.exists():
        import uuid

        current.replace(cache / f"previous-{uuid.uuid4().hex}.mp4")
    part.replace(current)
    p["state"] = "rendered"
    p["sources"] = [[str(x.relative_to(root)) for x in paths] for paths in sources]
    write(root / "project.json", p)
    return root / "final.mp4"
