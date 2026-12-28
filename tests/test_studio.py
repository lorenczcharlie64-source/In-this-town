import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import jsonschema
import pytest
import yaml

from itt import cli, project, providers, render, validation
from itt.storage import read, write

BASE = Path(__file__).resolve().parents[1]


@pytest.fixture
def film(tmp_path):
    return project.create(tmp_path / "film", topic="shadow secrets", duration=15)


def test_cli(film, tmp_path, capsys):
    assert cli.main(["init", str(tmp_path / "folder")]) == 0
    assert cli.main(["ideas", "--count", "10"]) == 0
    assert "10." in capsys.readouterr().out
    assert (
        cli.main(
            ["create", "--topic", "every shadow has its own secret", "--out", str(tmp_path / "x")]
        )
        == 0
    )
    assert cli.main(["create", "--out", str(film)]) == 1
    for action in ["storyboard", "captions", "resume", "validate"]:
        assert cli.main([action, str(film)]) == 0
    original = validation.validate(film)
    jsonschema.validate(original, validation.SCHEMA)
    assert (
        cli.main(["regenerate", str(film), "--scene", "2", "--note", "Turn toward the window"]) == 0
    )
    updated = validation.validate(film)
    assert updated["shots"][1] != original["shots"][1]
    assert updated["shots"][0] == original["shots"][0]
    assert updated["captions"] == original["captions"]
    assert cli.main(["regenerate", str(film), "--scene", "0"]) == 1
    write(film / ".env", "NEVER_EXPORT")
    write(film / "assets/.secret.wav", "NEVER_EXPORT")
    assert cli.main(["export", str(film)]) == 0
    with zipfile.ZipFile(film.with_suffix(".zip")) as z:
        assert "film/project.json" in z.namelist()
        assert not any(".env" in k or "secret.wav" in k for k in z.namelist())


@pytest.mark.parametrize(
    "doc,ix,key,value",
    [
        ("story", None, "narration", ""),
        ("storyboard", 0, "start", 4),
        ("storyboard", 1, "characters", ["missing"]),
        ("storyboard", 0, "assets", ["missing.png"]),
        ("storyboard", 0, "assets", ["../escape"]),
        ("project", None, "height", 1080),
        ("project", None, "duration", 79),
        ("project", None, "version", 2),
        ("project", None, "provider", "unknown"),
        ("project", None, "state", "rendered"),
        ("captions", 1, "start", 0),
        ("captions", 0, "end", 0),
    ],
)
def test_invalid(film, doc, ix, key, value):
    path = film / f"{doc}.json"
    obj = read(path)
    item = obj["cues"] if doc == "captions" else obj
    if ix is not None:
        item = item[ix]
    item[key] = value
    write(path, obj)
    with pytest.raises(ValueError):
        validation.validate(film)


def test_missing(film):
    (film / "captions.srt").unlink()
    with pytest.raises(ValueError, match="Missing"):
        validation.validate(film)


def test_providers(tmp_path, monkeypatch):
    monkeypatch.setenv("ITT_PROVIDER_TOKEN", "private-token")
    for url, allow in [("http://example.org", True), ("https://example.org", False)]:
        monkeypatch.setenv("ITT_PROVIDER_URL", url)
        with pytest.raises(ValueError):
            providers.Gateway(allow)

    class Fixture:
        def generate(self, kind, payload):
            assert kind == "story"
            return payload["text"].encode()

    out = tmp_path / "story.txt"
    providers.supply("story", {"text": "One line."}, out, Fixture())
    assert out.read_text() == "One line."
    with pytest.raises(ValueError):
        providers.supply("story", {}, out, Fixture())


def test_platforms(tmp_path):
    for name in ("chatgpt", "claude"):
        src = BASE / "skills" / name / "in-this-town-studio" / "SKILL.md"
        header = yaml.safe_load(src.read_text(encoding="utf8").split("---")[1])
        assert header["name"] == src.parent.name and header["description"]
    folder = BASE / "skills/gemini/in-this-town-studio"
    ext = read(folder / "gemini-extension.json")
    assert ext["name"] == folder.name and (folder / ext["contextFileName"]).is_file()
    subprocess.run([sys.executable, str(BASE / "scripts/package.py"), str(tmp_path)], check=True)
    for path in tmp_path.glob("*.zip"):
        with zipfile.ZipFile(path) as archive:
            archive.extractall(tmp_path / path.stem)
        cwd = tmp_path / path.stem / folder.name / "scripts"
        subprocess.run(
            [sys.executable, "-m", "itt", "create", "--out", "testfilm"], cwd=cwd, check=True
        )


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="requires FFmpeg")
def test_media_cache(tmp_path):
    from PIL import Image

    root = project.create(tmp_path / "clip", script="My clock blinked.", duration=1)
    for shot in validation.validate(root)["shots"]:
        img = root / f"assets/{shot['id']:03}.png"
        Image.new("RGB", (90, 160), "coral").save(img)
        Image.new("RGBA", (90, 160), (1, 20, 5, 50)).save(img.with_suffix(".front.png"))
    assert cli.main(["render", str(root), "--mode", "images", "--width", "720"]) == 0
    assert validation.validate(root)["project"]["state"] == "rendered"
    clip = next((root / "render").glob("001-*.mp4"))
    t = clip.stat().st_mtime_ns
    p = read(root / "project.json")
    p["state"] = "rendering"
    write(root / "project.json", p)
    assert cli.main(["resume", str(root)]) == 0
    assert clip.stat().st_mtime_ns == t
    shutil.copyfile(clip, root / "assets/001.mp4")
    render.produce(root, "full", 720, "none")
    assert validation.validate(root)["project"]["sources"][0][0] == "assets/001.mp4"


def test_demos():
    demos = list((BASE / "examples").glob("*/project.json"))
    assert len(demos) == 3
    for path in demos:
        data = validation.validate(path.parent)
        jsonschema.validate(data, validation.SCHEMA)
        assert len(data["shots"]) >= 6
