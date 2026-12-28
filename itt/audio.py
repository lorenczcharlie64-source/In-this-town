"""Local speech, recording-length timing, subtitles and the final audio pass."""

from __future__ import annotations

import array
from bisect import bisect_left
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

RATE = 48000
# Limit input formats to ordinary local media. Never resolve playlist URLs.
MEDIA = [
    "-protocol_whitelist",
    "file",
    "-format_whitelist",
    "wav,aiff,caf,flac,aac,mp3,mov,mp4,m4a,3gp,3g2,mj2,ogg,matroska,webm,asf",
]
FFMPEG = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]


def local_engine() -> str | None:
    """Return the available offline speech executable, without invoking it."""
    if sys.platform == "darwin" and shutil.which("say"):
        return "say"
    return next((name for name in ("espeak-ng", "espeak") if shutil.which(name)), None)


def _run(args, data=None) -> bytes:
    proc = subprocess.run(args, input=data, capture_output=True)
    if proc.returncode:
        message = proc.stderr.decode(errors="replace").strip()
        raise ValueError(f"{args[0]} failed. Check media, voice and permissions. {message[-800:]}")
    return proc.stdout


def _decode(path: Path, limit: float | None = None) -> bytes:
    if not path.is_file():
        raise ValueError(f"Missing audio file {path}")
    trim = ["-t", str(limit)] if limit else []
    data = _run(
        [
            *FFMPEG,
            *MEDIA,
            "-i",
            str(path.resolve()),
            *trim,
            "-map",
            "0:a:0",
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-f",
            "s16le",
            "pipe:1",
        ]
    )
    if not data:
        raise ValueError(f"No audio samples in {path}")
    return data


def _tts(temp: Path, engine: str, voice: str, text: str, wpm: int) -> bytes:
    flags = [] if voice == "auto" else ["-v", voice]
    # Avoid interpreting user-supplied Apple embedded speech commands.
    data = text.replace("[[", "[ [").replace("]]", "] ]").encode("utf-8")
    if engine == "say":
        dst = temp / "take.aiff"
        _run([engine, *flags, "-r", str(wpm), "-o", str(dst), "-f", "-"], data)
    else:
        dst = temp / "take.wav"
        _run([engine, *flags, "-s", str(wpm), "-w", str(dst), "--stdin"], data)
    return _decode(dst)


def _weight(token: str) -> float:
    return 2 + min(len(token), 12) + (3 if re.search(r"[.,?!:;]$", token) else 0)


def _recording_edges(pcm: bytes, shots: list[dict]) -> list[float]:
    """Snap proportional text estimates to nearby soft gaps in actual speech."""
    duration = len(pcm) / (2 * RATE)
    step = RATE // 50
    samples = array.array("h", pcm)
    if sys.byteorder == "big":
        samples.byteswap()
    # Sample every eighth value to keep this fast without a NumPy dependency.
    peaks = [max(map(abs, samples[i : i + step : 8])) for i in range(0, len(samples), step)]
    threshold = max(peaks) * 0.025
    quiet = [i / 50 for i in range(1, len(peaks) - 1) if max(peaks[i - 1 : i + 2]) < threshold]
    weights = [sum(map(_weight, shot["narration"].split())) for shot in shots]
    scale = duration / sum(weights)
    edges = [0.0]
    expected = 0.0
    for left, right in zip(weights, weights[1:]):
        expected += left * scale
        radius = min(0.6, 0.35 * scale * min(left, right))
        index = bisect_left(quiet, expected)
        nearby = quiet[max(index - 1, 0) : index + 1]
        near = min(nearby, key=lambda t: abs(t - expected), default=expected)
        edges.append(near if abs(near - expected) <= radius else expected)
    return edges + [duration]


def _alignment(path: Path, shots: list[dict], duration: float) -> tuple[list, list]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows.get("words")
    script = [w for shot in shots for w in shot["narration"].split()]
    if not isinstance(rows, list) or len(rows) != len(script):
        raise ValueError("Alignment must contain one timed word per narration token.")
    words = []
    previous = 0.0
    for i, (token, row) in enumerate(zip(script, rows), 1):
        try:
            text = row["text"] if "text" in row else row["word"]
            start = round(float(row["start"]), 3)
            end = round(float(row["end"]), 3)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                f"Invalid alignment at word {i}. Expected text, start and end."
            ) from exc
        if not isinstance(text, str) or _normal(text) != _normal(token):
            raise ValueError(f"Alignment word {i} does not match the script.")
        if not previous <= start < end <= round(duration, 3):
            raise ValueError(f"Alignment word {i} overlaps, reverses or exceeds the recording.")
        words.append({"text": token, "start": start, "end": end})
        previous = end
    edges = [0.0]
    offset = 0
    for shot in shots[:-1]:
        offset += len(shot["narration"].split())
        edges.append((words[offset - 1]["end"] + words[offset]["start"]) / 2)
    return words, edges + [duration]


def _normal(token: str) -> str:
    return "".join(c for c in token.casefold() if c.isalnum()) or token


def _save_wav(path: Path, data: bytes) -> None:
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(data)


def prepare(
    root: Path,
    shots: list[dict],
    source: Path | None = None,
    alignment: Path | None = None,
    voice: str = "none",
    wpm: int = 150,
    pause: float = 0.1,
) -> dict:
    """Use measured PCM sample counts. Unaligned captions remain estimates."""
    if not shots or any(not shot.get("narration", "").strip() for shot in shots):
        raise ValueError("Each scene needs narration.")
    result = {"shots": shots, "audio": None, "timing": "estimated", "words": []}
    engine = local_engine()
    if not source and (
        voice == "none" or (voice == "auto" and (not engine or not shutil.which("ffmpeg")))
    ):
        if alignment:
            raise ValueError("Word alignment requires narration audio.")
        return result
    if not shutil.which("ffmpeg"):
        raise ValueError("Install FFmpeg to import or synthesize narration.")
    if not 0 <= pause <= 30 or wpm <= 0:
        raise ValueError("Choose a positive speech rate and 0–30 seconds between scenes.")
    if source:
        pcm = _decode(source)
        edges = _recording_edges(pcm, shots) if not alignment else []
    else:
        if not engine:
            raise ValueError("Install eSpeak NG or use macOS say for a local voice.")
        edges = [0.0]
        speech_ends = []
        pcm = bytearray()
        with tempfile.TemporaryDirectory() as temp:
            for index, shot in enumerate(shots):
                pcm.extend(_tts(Path(temp), engine, voice, shot["narration"], wpm))
                speech_ends.append(round(len(pcm) / (2 * RATE), 3))
                if index + 1 < len(shots):
                    pcm.extend(b"\0\0" * round(pause * RATE))
                edges.append(len(pcm) / (2 * RATE))
    if alignment:
        result["words"], edges = _alignment(alignment, shots, len(pcm) / (2 * RATE))
        result["timing"] = "aligned"
    retimed = []
    for shot, start, end in zip(shots, edges, edges[1:]):
        start, end = round(start, 3), round(end, 3)
        if end <= start:
            raise ValueError("Recording is too short for the number of shots.")
        retimed.append(dict(shot, start=start, end=end, duration=round(end - start, 3)))
    if not source and not alignment:
        for shot, stop in zip(retimed, speech_ends):
            shot["speech_end"] = stop
    target = root / "assets/narration.wav"
    target.parent.mkdir(parents=True, exist_ok=True)
    if source and source.resolve() == target.resolve():
        raise ValueError("Keep the source recording outside the destination assets folder.")
    _save_wav(target, pcm)
    result.update(shots=retimed, audio="assets/narration.wav")
    return result


def _groups(tokens: list[str]) -> list[list[str]]:
    """Find short phrases while avoiding dangling articles and split sentences."""
    weak = {
        "a",
        "an",
        "the",
        "at",
        "of",
        "to",
        "in",
        "for",
        "by",
        "as",
        "and",
        "or",
        "my",
        "your",
        "her",
        "its",
        "our",
        "their",
        "that",
        "with",
        "under",
        "every",
        "not",
        "each",
    }
    n = len(tokens)
    # Fit from the end so a good first cut cannot strand a one-word tail.
    costs = [float("inf")] * n + [0.0]
    cuts = [n] * n
    for start in reversed(range(n)):
        for end in range(start + 1, min(n, start + 6) + 1):
            length = len(" ".join(tokens[start:end]))
            if end > start + 1 and length > (26 if end - start == 6 else 31):
                break
            score = costs[end] + 4 + abs(18 - length) * 0.18
            if end == start + 1:
                score += 7
            tail = tokens[end - 1].rstrip("’”'\"")
            boundary = tail.endswith((".", "?", "!"))
            if end < n:
                if tail.casefold() in weak:
                    score += 8
                if tail.endswith((",", ":", ";")):
                    score -= 3
            if score < costs[start]:
                costs[start], cuts[start] = score, end
            if boundary:
                break
    groups, i = [], 0
    while i < n:
        groups.append(tokens[i : cuts[i]])
        i = cuts[i]
    return groups


def captions(shots: list[dict], words: list[dict] | None = None) -> list[dict]:
    result, offset = [], 0
    for shot in shots:
        tokens = shot["narration"].split()
        if not tokens:
            raise ValueError("Cannot time an empty caption.")
        end = min(shot["end"], shot.get("speech_end", shot["end"]))
        scale = (end - shot["start"]) / sum(map(_weight, tokens))
        t = shot["start"]
        for group in _groups(tokens):
            next_t = t + scale * sum(map(_weight, group))
            cue = {"text": " ".join(group), "start": round(t, 3), "end": round(next_t, 3)}
            if words:
                segment = words[offset : offset + len(group)]
                if len(segment) != len(group):
                    raise ValueError("Word count differs from caption text.")
                cue.update(start=segment[0]["start"], end=segment[-1]["end"], words=segment)
            if cue["end"] <= cue["start"]:
                raise ValueError("Recording is too short for the caption text.")
            result.append(cue)
            offset += len(group)
            t = next_t
        if not words:
            # Round the shared boundary once, avoiding cumulative float drift.
            result[-1]["end"] = round(end, 3)
    if words and len(words) != offset:
        raise ValueError("Word count differs from caption text.")
    return result


def _stamp(t: float, sep: str) -> str:
    seconds, ms = divmod(round(t * 1000), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}{sep}{ms:03}"


def write_captions(root: Path, cues: list[dict], timing: str) -> None:
    from html import escape

    payload = {"timing": timing, "cues": cues}
    (root / "captions.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for suffix, sep, header in [("srt", ",", ""), ("vtt", ".", "WEBVTT\n\n")]:
        blocks = []
        for i, cue in enumerate(cues, 1):
            times = f"{_stamp(cue['start'], sep)} --> {_stamp(cue['end'], sep)}"
            text = escape(cue["text"], quote=False)
            blocks.append(f"{i}\n{times}\n{text}\n\n")
        (root / f"captions.{suffix}").write_text(
            header + "".join(blocks).rstrip() + "\n", encoding="utf-8"
        )


def _effect(name, duration, rng, cue=""):
    """Short original foley cues. Timing and timbre follow the shot's sound plan."""
    import numpy as np

    # Match the moving hand in the town renderer. Reunion is a single shared tap.
    reunion = name == "knock" and cue == "reunion"
    t = np.arange(round(min(duration, 0.32 if reunion else 2.5) * RATE)) / RATE
    noise = rng.standard_normal(len(t))
    angle = 2 * np.pi
    wave = np.zeros_like(t)
    if name in ("footsteps", "knock"):
        knocks = name == "knock"
        length = 0.13 if knocks else 0.18
        times = (0.25, 0.45, 1.0) if knocks else (0, 0.39, 0.78)
        if reunion:
            times = (0.0,)
        for i, onset in enumerate(times):
            u = np.maximum(0, t - onset)
            f = (248 if knocks else 108) * (1 - 0.04 * i)
            body = np.sin(angle * f * u) + 0.3 * np.sin(angle * f * 1.63 * u)
            grit = noise * (0.43 if knocks else 0.75) * np.exp(-u * 100)
            wave += (body + grit) * np.minimum(u * 800, 1) * np.exp(-u * 4 / length)
    elif name in ("bell", "chime"):
        hz = 845 if name == "bell" else 618
        for partial, level in [(1, 1), (2.03, 0.36), (3.15, 0.18), (4.67, 0.1)]:
            wave += level * np.sin(angle * hz * partial * t) * np.exp(-t * (3 + partial))
    elif name == "reveal":
        wave = np.sin(angle * (72 * t + 4 * (1 - np.exp(-t * 31)))) * np.exp(-t * 4)
        wave += np.sin(angle * 153 * t) * np.exp(-t * 7) * 0.3
    elif name == "door":
        wave = np.sin(angle * (269 * t + 72 * t**2) + np.sin(85 * t)) * np.exp(-t * 6)
        wave += noise * np.exp(-t * 105) + 0.8 * np.sin(angle * 90 * t) * np.exp(-t * 15)
    elif name == "paper":
        wave = noise * (0.5 + 0.5 * np.cos(53 * t)) * np.exp(-t * 5)
    elif name == "wind" and len(noise) > 256:
        wave = np.convolve(noise, np.hanning(155), mode="same")
        wave *= np.sin(np.linspace(0, np.pi, len(t))) ** 2
    else:
        return wave
    wave *= np.minimum(1, t * 1000)
    peak = np.max(np.abs(wave), initial=1e-6)
    return wave / peak * {"wind": 0.12, "knock": 0.56}.get(name, 0.28)


def _effects(root, shots, path):
    import numpy as np

    track = np.zeros(round(shots[-1]["end"] * RATE), dtype=np.float32)
    for shot in shots:
        replacement = root / f"assets/sfx-{shot['id']:03}.wav"
        begin = round(shot["start"] * RATE)
        stop = round(shot["end"] * RATE)
        duration = (stop - begin) / RATE
        if replacement.is_file():
            if not replacement.resolve().is_relative_to(root.resolve()):
                raise ValueError("Sound replacement must be inside the project.")
            effect = np.frombuffer(_decode(replacement, duration), dtype="<i2") / 32768
        else:
            cue = shot.get("cue")
            if shot["sfx"] == "knock" and cue == "reunion":
                begin += round((stop - begin) * 0.86)
            effect = _effect(shot["sfx"], duration, np.random.default_rng(shot["id"]), cue)
        effect = effect[: stop - begin]
        fade = min(len(effect), RATE // 50)
        if fade:
            effect[-fade:] *= np.linspace(1, 0, fade)
            track[begin : begin + len(effect)] = effect
    _save_wav(path, (track * 32767).astype("<i2").tobytes())


def finish(
    root: Path,
    video: Path,
    output: Path,
    shots: list[dict],
    cues: list[dict],
    narration: Path | None,
    music: Path | None,
    voice_volume: float = 1.0,
    music_volume: float = 0.15,
    sfx_volume: float = 0.45,
    caption_style: str = "bold",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
) -> None:
    """Composite lower thirds and mix a narration-keyed stereo soundtrack."""
    if caption_style not in {"bold", "clean", "highlight", "none"}:
        raise ValueError(f"Unsupported caption style {caption_style}")
    if any(
        not math.isfinite(gain) or gain < 0 for gain in (voice_volume, music_volume, sfx_volume)
    ):
        raise ValueError("Volume must be a nonnegative finite multiplier.")
    duration = float(shots[-1]["end"])
    frames = round(duration * fps)
    band = round(width * 0.22 / 2) * 2
    burn = caption_style != "none" and bool(cues)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        fx = folder / "foley.wav"
        _effects(root, shots, fx)
        cmd = [*FFMPEG, *MEDIA, "-i", str(video.resolve()), *MEDIA, "-i", str(fx)]
        if narration:
            cmd += [*MEDIA, "-i", str(narration.resolve())]
        else:
            cmd += ["-f", "lavfi", "-i", f"anullsrc=r={RATE}:cl=mono:d={duration}"]
        stereo = f"aformat=sample_fmts=fltp:sample_rates={RATE}:channel_layouts=stereo"
        graph = [
            f"[1:a]{stereo},volume={sfx_volume}[fx]",
            f"[2:a]{stereo},highpass=f=62,volume={voice_volume},apad,atrim=end={duration},"
            "asplit=2[voice][key]",
        ]
        if music and music_volume:
            cmd += ["-stream_loop", "-1", *MEDIA, "-i", str(music.resolve())]
            graph.extend(
                [
                    f"[3:a]{stereo},atrim=end={duration},volume={music_volume},"
                    f"afade=t=in:d=0.35,afade=t=out:st={max(0, duration - 0.6)}:d=0.6[music]",
                    "[fx][music]amix=inputs=2:duration=first:normalize=0[bed]",
                ]
            )
            subtitle_input = 4
        else:
            graph.append("[fx]anull[bed]")
            subtitle_input = 3
        graph.extend(
            [
                "[bed][key]sidechaincompress=threshold=0.023:ratio=5:attack=12:release=280[ducked]",
                "[voice][ducked]amix=inputs=2:normalize=0:duration=first,"
                f"alimiter=limit=0.88:level=false:latency=1,afade=t=out:st={max(0, duration - 0.04)}:d=0.04[a]",
            ]
        )
        if burn:
            from .lettering import strips

            cmd += [
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-video_size",
                f"{width}x{band}",
                "-framerate",
                str(fps),
                "-i",
                "pipe:0",
            ]
            graph.append(
                f"[0:v][{subtitle_input}:v]overlay=x=0:y={round(0.74 * height - band / 2)}:eof_action=pass[v]"
            )
            video_out = [
                "-map",
                "[v]",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
            ]
        else:
            video_out = ["-map", "0:v:0", "-c:v", "copy"]
        cmd += [
            "-filter_complex",
            ";".join(graph),
            *video_out,
            "-map",
            "[a]",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-map_metadata",
            "-1",
            str(output.resolve()),
        ]
        with (
            tempfile.TemporaryFile() as errors,
            subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=errors) as proc,
        ):
            try:
                with proc.stdin as stream:
                    if burn:
                        for rgba in strips(cues, width, band, fps, frames, caption_style):
                            stream.write(rgba)
            except BrokenPipeError:
                pass
            if proc.wait():
                errors.seek(0)
                raise ValueError(
                    "FFmpeg mixing failed. " + errors.read().decode(errors="replace")[-1400:]
                )
