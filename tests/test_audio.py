"""Offline subtitle timing plus short real FFmpeg encoding tests."""

import json
import shutil
import subprocess
import wave

import pytest

from itt import audio

MEDIA = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="FFmpeg unavailable"
)


@pytest.fixture
def shots():
    return [
        dict(id=1, start=0.0, end=1.0, duration=1.0, narration="Look down.", sfx="knock"),
        dict(id=2, start=1.0, end=2.0, duration=1.0, narration="It's moving!", sfx="wind"),
    ]


@pytest.fixture
def recording(tmp_path):
    path = tmp_path / "raw.wav"
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, 16000, 0, "NONE", "NONE"))
        out.writeframes(b"\x01\x00" * 48000)
    return path


def test_script_is_dependency_free(tmp_path, shots, monkeypatch):
    monkeypatch.setenv("PATH", "")
    dry = audio.prepare(tmp_path, shots, voice="auto")
    assert dry["timing"] == "estimated" and not dry["audio"]
    shots[0]["narration"] = "Once, every child had a key to the same house."
    cues = audio.captions(shots)
    assert len(cues) >= 3
    assert all(a["end"] == b["start"] for a, b in zip(cues, cues[1:]))
    assert " ".join(c["text"] for c in cues) == " ".join(s["narration"] for s in shots)
    audio.write_captions(tmp_path, cues, dry["timing"])
    assert json.loads((tmp_path / "captions.json").read_text())["timing"] == "estimated"
    assert "00:00:01,000 --> 00:00:02,000" in (tmp_path / "captions.srt").read_text()
    assert "00:00:01.000 --> 00:00:02.000" in (tmp_path / "captions.vtt").read_text()


@MEDIA
def test_recording_beats_requested_duration(tmp_path, shots, recording):
    source = recording.read_bytes()
    take = audio.prepare(tmp_path, shots, source=recording)
    assert recording.read_bytes() == source
    assert take["timing"] == "estimated" and take["shots"][-1]["end"] == 3.0
    assert take["shots"][0]["end"] == take["shots"][1]["start"]
    assert shots[-1]["end"] == 2.0
    with wave.open(str(tmp_path / take["audio"]), "rb") as track:
        assert track.getnframes() == 3 * track.getframerate()


@MEDIA
def test_aligned_words_and_pauses(tmp_path, shots, recording):
    rows = [
        {"text": w, "start": t, "end": t + 0.25}
        for w, t in zip(["look", "down", "its", "moving"], [0.12, 0.44, 1.8, 2.4])
    ]
    path = tmp_path / "alignment.json"
    path.write_text(json.dumps(rows))
    take = audio.prepare(tmp_path, shots, recording, path)
    assert take["timing"] == "aligned"
    assert take["shots"][0]["start"] == 0 and take["shots"][-1]["end"] == 3
    cues = audio.captions(take["shots"], take["words"])
    assert cues[0]["start"] == 0.12 and cues[-1]["end"] == 2.65
    assert cues[-1]["text"] == "It's moving!"
    for patch in ({"start": 0.1}, {"text": "across"}, {"end": 3.1}):
        bad = [rows[0], {**rows[1], **patch}, *rows[2:]]
        path.write_text(json.dumps(bad))
        with pytest.raises(ValueError, match="Alignment word 2"):
            audio.prepare(tmp_path, shots, recording, path)


@MEDIA
def test_local_speech(tmp_path, shots):
    if not audio.local_engine():
        pytest.skip("No supported speech engine")
    take = audio.prepare(tmp_path, shots, voice="auto", pause=0.15)
    assert take["shots"][0]["duration"] > 0.15
    assert audio.captions(take["shots"])[0]["end"] == pytest.approx(
        take["shots"][0]["end"] - 0.15, abs=0.001
    )
    assert take["timing"] == "estimated"
    with wave.open(str(tmp_path / take["audio"]), "rb") as track:
        data = track.readframes(track.getnframes())
    assert any(data)
    assert abs(len(data) / (2 * audio.RATE) - take["shots"][-1]["end"]) < 0.001


@MEDIA
@pytest.mark.parametrize("style", ["bold", "clean", "highlight", "none"])
def test_real_mix(tmp_path, shots, recording, style):
    np = pytest.importorskip("numpy")
    pytest.importorskip("PIL")
    video = tmp_path / "base.mp4"
    final = tmp_path / "done.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=s=180x320:r=30:d=2",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(video),
        ],
        check=True,
    )
    has_music = style in ("clean", "highlight")
    narration = recording if style == "highlight" else None
    audio.finish(
        tmp_path,
        video,
        final,
        shots,
        audio.captions(shots),
        narration,
        recording if has_music else None,
        caption_style=style,
        width=180,
        height=320,
    )
    probe = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(final)]
        )
    )
    streams = probe["streams"]
    assert [s["codec_name"] for s in streams] == ["h264", "aac"]
    assert all(abs(float(s["duration"]) - 2) < 0.04 for s in streams)
    samples = np.frombuffer(audio._decode(final), dtype="<i2")
    assert 100 < np.max(np.abs(samples)) < 32767
    pixels = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            "0.2",
            "-i",
            str(final),
            "-frames:v",
            "1",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    assert (max(pixels) > 100) == (style != "none")


@MEDIA
def test_replacement_sfx(tmp_path, shots, recording):
    np = pytest.importorskip("numpy")
    (tmp_path / "assets").mkdir()
    shutil.copyfile(recording, tmp_path / "assets/sfx-001.wav")
    out = tmp_path / "effects.wav"
    audio._effects(tmp_path, shots, out)
    samples = np.frombuffer(audio._decode(out), dtype="<i2")
    assert np.max(abs(samples[: audio.RATE])) < 100 < np.max(abs(samples[audio.RATE :]))


def test_knocks_match_animated_hands(tmp_path, shots):
    np = pytest.importorskip("numpy")
    shots[0].update(cue="knock", end=2.0, duration=2.0)
    shots[1].update(cue="reunion", sfx="knock", start=2.0, end=6.0, duration=4.0)
    path = tmp_path / "foley.wav"
    audio._effects(tmp_path, shots, path)
    with wave.open(str(path), "rb") as track:
        samples = np.abs(np.frombuffer(track.readframes(track.getnframes()), dtype="<i2"))
    for time in (0.25, 0.45, 1.0, 2 + 0.86 * 4):
        index = round(time * audio.RATE)
        assert samples[index - 500 : index].max() < 1000 < samples[index : index + 500].max()
