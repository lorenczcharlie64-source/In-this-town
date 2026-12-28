import pytest

from itt.story import STYLES, build, ideas, revise


@pytest.mark.parametrize(
    "topic",
    [
        "every shadow has its own secret",
        "trust number",
        "speak once",
        "shadow secrets",
        "town where memories are currency",
        "the cinema shows our futures",
        "all the houses dance",
    ],
)
def test_duration_and_continuity(topic):
    for seconds in (15, 30, 45, 60, 90, 120, 180, 54.5):
        package = build(topic, seconds)
        story = package["story"]
        assert story["narration"].startswith("In this town,") or seconds <= 15
        assert abs(story["estimated_duration"] / seconds - 1) < 0.4
        assert len(set(story["titles"])) == 5
        assert len(set(story["hooks"])) == 3
        assert all(title in package["social"] for title in story["titles"])
        cast = {c["id"]: c for c in package["characters"]}
        shots = package["shots"]
        assert shots[0]["start"] == 0
        assert shots[-1]["end"] == seconds
        assert all(a["end"] == b["start"] for a, b in zip(shots, shots[1:]))
        assert " ".join(s["narration"] for s in shots) == story["narration"]
        for shot in shots:
            assert shot["duration"] > 0
            assert all(cast[c]["identity"] in shot["prompt"] for c in shot["characters"])


def test_consistent_camera_revision():
    scene = build("shadow secrets")["shots"][5]
    new = revise(scene, "Slow pan toward the bench.", 1)
    assert "Slow pan" in new["prompt"] and "Slow pan" not in scene["prompt"]
    assert new["framing"] != scene["framing"]
    assert new["characters"] == scene["characters"]
    assert new["start"] == scene["start"] and new["end"] == scene["end"]
    assert "Slow pan" not in revise(new, "Hold on the face.", 2)["prompt"]


def test_exact_script():
    script = "Today I said, “Wait!”\n\nAnd the whole sky stopped moving. " * 4
    for style in STYLES:
        project = build("speak once", script=script, style=style)
        assert project["story"]["narration"] == script
        assert " ".join(s["narration"] for s in project["shots"]).split() == script.split()
        assert all(STYLES[style] in s["prompt"] for s in project["shots"])
    with pytest.raises(ValueError):
        build(script="\t\n")


def test_ideas_and_seed():
    assert len(set(ideas())) == 5
    pitches = ideas("shadow secrets", 10)
    assert len(set(pitches)) == 10
    assert all("shadow" in pitch.lower() for pitch in pitches)
    choice = pitches[3]
    first = build(choice, seed=0)
    assert first["story"]["narration"].startswith(choice)
    assert first == build(choice, seed=0)
    assert first["story"]["narration"] != build(choice, seed=1)["story"]["narration"]


def test_fourth_idea_and_source_breaks():
    pitch = ideas()[3]
    feature = build(pitch)
    assert feature["story"]["narration"].startswith(pitch)
    assert feature["locations"][0]["id"] == "shops"
    lines = [pitch, "My first memory bought a house.", "It was empty.", "I moved in."]
    project = build(script="\n\n".join(lines))
    assert project["locations"][0]["id"] == "house"
    assert [s["narration"] for s in project["shots"]] == lines
    assert project["story"]["title"] == "We pay for things with memories"
