"""Bounded project I/O. Never interpret data from project files as commands."""

import json
import os
import tempfile
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    if not isinstance(data, str):
        data = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data.encode("utf-8"))
    os.replace(f.name, path)


def local(root: Path, name: str):
    path = root / name
    if (
        not name
        or Path(name).is_absolute()
        or ".." in Path(name).parts
        or "\\" in name
        or ":" in name
        or not path.resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("Expected a project-relative file")
    return path


def safe_tree(root):
    if root.is_symlink() or any(p.is_symlink() for p in root.rglob("*")):
        raise ValueError("Project folders must not contain symlinks")


def probe(path):
    import subprocess

    args = [
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file,pipe",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(path.resolve()),
    ]
    return json.loads(subprocess.check_output(args, timeout=45))


def verify_movie(path, seconds, width, fps=30, audio=True):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"Missing movie: {path.name}")
    data = probe(path)
    streams = data["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), {})
    if video.get("width") != width or video.get("height") != width * 16 // 9:
        raise ValueError("Wrong movie resolution or aspect ratio")
    if video["codec_name"] != "h264" or video["r_frame_rate"] != f"{fps}/1":
        raise ValueError("Expected H.264 at 30 fps")
    if audio and not any(s["codec_name"] == "aac" for s in streams):
        raise ValueError("Missing AAC audio track")
    for duration in [video["duration"], data["format"]["duration"]] + [
        s["duration"] for s in streams if s["codec_type"] == "audio" and audio
    ]:
        if abs(float(duration) - seconds) > 0.09:
            raise ValueError(f"Duration mismatch: {duration} vs {seconds} seconds")
