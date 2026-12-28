"""Inspect animation geometry on any machine; exercise the GPU when present."""

import json
import shutil
import subprocess

import pytest

from itt import tales

np = pytest.importorskip("numpy")
pytest.importorskip("moderngl")
from itt import town


def shot(tale, index):
    beat = tale.beats[index]
    cast = ["lea"]
    if beat.guest:
        cast.append(beat.guest)
    return {
        "id": index + 1,
        "cue": beat.cue,
        "location": tale.place,
        "characters": cast,
    }


@pytest.mark.parametrize(
    "tale",
    [tales.SHADOW, tales.TRUST, tales.MAYOR, tales.MEMORY, tales.SECRET],
    ids=lambda tale: tale.place,
)
def test_animation_geometry(tale):
    for i in range(len(tale.beats)):
        scene = shot(tale, i)
        frames = []
        for u in (0, 0.5, 1):
            objects, eye, aim = town.stage(scene, u, u * 4)
            assert objects.shape[1] == 24  # mat4, dimensions, paint
            assert len(objects) + len(town.landscape()) < 4096
            assert np.isfinite(objects).all()
            assert (objects[:, 16:20] > 0).all()
            camera = town.view(eye, aim)
            assert np.allclose(camera @ [*eye, 1], [0, 0, 0, 1])
            assert (camera @ [*aim, 1])[2] < 0
            frames.append(objects)
        assert not np.array_equal(frames[0], frames[-1])


def test_revision_changes_camera():
    scene = shot(tales.SHADOW, 0)
    props, eye, _ = town.stage(scene, 0.35, 1.5)
    revised, angle, _ = town.stage(dict(scene, revision=1), 0.35, 1.5)
    assert np.array_equal(revised, props)
    assert eye != angle


def test_silent_clip(tmp_path):
    if not all(shutil.which(name) for name in ["ffmpeg", "ffprobe"]):
        pytest.skip("requires ffmpeg and ffprobe")
    try:
        town.renderer(180, 320)
    except (OSError, RuntimeError) as exc:
        pytest.skip(f"OpenGL unavailable: {exc}")
    output = tmp_path / "demo.mp4"
    shots = [dict(shot(tales.SHADOW, i), end=stop) for i, stop in enumerate([0.11, 0.25])]
    town.render(shots, [], [], "block", 180, 320, 24, output)
    raw = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,width,height,nb_frames",
            "-of",
            "json",
            output,
        ]
    )
    assert json.loads(raw)["streams"] == [
        {"width": 180, "height": 320, "codec_name": "h264", "nb_frames": "6"}
    ]


@pytest.mark.parametrize(
    "topic",
    [
        "shadow secrets",
        "pay with memories",
        "trust number",
        "speak once",
        "cinema",
        "school bell",
    ],
)
def test_extended_sequences(topic):
    from itt.story import build

    for item in build(topic, duration=120)["shots"]:
        objects, eye, aim = town.stage(item, 0.6, 2.0)
        assert np.isfinite(objects).all()
        assert np.isfinite(town.view(eye, aim)).all()


def test_caption_clearance_in_wide_shot():
    # Keep feet clear of the top of the normal lower-third caption.
    scene = shot(tales.SHADOW, 1)
    for u in (0, 0.5, 1):
        _, eye, aim = town.stage(scene, u, u * 4)
        for x, z in [(-0.84, 1.67), (0.65, 1.46)]:
            _, y, d, _ = town.view(eye, aim) @ [x, 0, z, 1]
            assert 0.5 + 1.05 * y / d < 0.69
