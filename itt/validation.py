"""Validate the on-disk contract, then invariants spanning multiple documents."""

import math
from pathlib import Path

from .storage import local, probe, read, safe_tree, verify_movie

SCHEMA = read(Path(__file__).with_name("schema.json"))
DOCUMENTS = {
    "project": "project",
    "story": "story",
    "characters": "characters",
    "locations": "locations",
    "shots": "storyboard",
    "captions": "captions",
}


def check(value, schema, key="bundle"):
    # Tiny dependency-free checker for the keywords used in the bundled schema.
    types = {
        "string": str,
        "number": (float, int),
        "integer": int,
        "array": list,
        "object": dict,
        "null": type(None),
    }
    kind = schema.get("type")
    kinds = kind if isinstance(kind, list) else [kind]
    if kind and (isinstance(value, bool) or not any(isinstance(value, types[k]) for k in kinds)):
        raise ValueError(f"Invalid type at {key}")
    if (
        "const" in schema
        and (value != schema["const"] or type(value) is not type(schema["const"]))
        or "enum" in schema
        and value not in schema["enum"]
    ):
        raise ValueError(f"Unsupported {key}")
    if isinstance(value, (int, float)):
        if (
            not math.isfinite(value)
            or value < schema.get("minimum", -math.inf)
            or value <= schema.get("exclusiveMinimum", -math.inf)
        ):
            raise ValueError(f"Invalid number at {key}")
    if isinstance(value, str) and len(value.strip()) < schema.get("minLength", 0):
        raise ValueError(f"Missing text at {key}")
    if isinstance(value, dict):
        for name in schema.get("required", []):
            if name not in value:
                raise ValueError(f"Missing {key}.{name}")
            check(value[name], schema["properties"][name], key + "." + name)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise ValueError(f"Too few entries at {key}")
        for i, item in enumerate(value):
            check(item, schema["items"], f"{key}[{i}]")


def load(root):
    safe_tree(root)
    return {name: read(root / f"{file}.json") for name, file in DOCUMENTS.items()}


def validate(root, *, movie=True):
    from .story import STYLES

    data = load(root)
    check(data, SCHEMA)
    p = data["project"]
    length = p["duration"]
    if p["width"] * 16 != p["height"] * 9 or p["style"] not in STYLES:
        raise ValueError("Invalid style or aspect ratio")
    if p["timing"] != data["captions"]["timing"] or p["timing"] not in ("aligned", "estimated"):
        raise ValueError("Caption timing source mismatch")
    if "render" in p:
        opts = p["render"]
        if not isinstance(opts, dict) or opts.get("mode") not in ("town", "full", "images"):
            raise ValueError("Unsupported render mode")
    if p["state"] == "rendering" and "render" not in p:
        raise ValueError("Missing render settings")
    if bool(p["audio"]) != (p["provider"] != "script"):
        raise ValueError("Unsupported audio provider setting")
    cast = {c["id"]: c for c in data["characters"]}
    places = {x["id"] for x in data["locations"]}
    if len(cast) != len(data["characters"]) or len(places) != len(data["locations"]):
        raise ValueError("Duplicate ID")
    required = [
        "social.txt",
        "captions.srt",
        "captions.vtt",
        "narration.txt",
        "sound.json",
        "words.json",
    ]
    if p["audio"]:
        required.append(p["audio"])
    end = 0
    for i, shot in enumerate(data["shots"], 1):
        if (
            shot["id"] != i
            or abs(shot["start"] - end) > 0.005
            or shot["end"] <= shot["start"]
            or abs(shot["end"] - shot["start"] - shot["duration"]) > 0.005
        ):
            raise ValueError(f"Invalid scene timing or ID at shot {i}")
        end = shot["end"]
        if shot["location"] not in places or any(c not in cast for c in shot["characters"]):
            raise ValueError(f"Missing character or location ID at shot {i}")
        if any(cast[c]["identity"] not in shot["prompt"] for c in shot["characters"]):
            raise ValueError(f"Character description changed at shot {i}")
        required.extend(shot["assets"])
        required.append(f"prompts/{i:03}.txt")
    if abs(end - length) > 0.005:
        raise ValueError("Scene duration mismatch")
    end = 0
    for cue in data["captions"]["cues"]:
        if cue["start"] < end or cue["start"] >= cue["end"] or cue["end"] > length + 0.005:
            raise ValueError("Overlapping, reversed or out-of-range captions")
        end = cue["end"]
    for file in required:
        path = local(root, file)
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing output or asset: {file}")
    narration = (root / "narration.txt").read_text(encoding="utf8")
    if narration.strip() != data["story"]["narration"].strip():
        raise ValueError("Narration differs from story")
    expected = narration.split()
    if expected != [w for s in data["shots"] for w in s["narration"].split()]:
        raise ValueError("Storyboard does not match the narration")
    if expected != [w for cue in data["captions"]["cues"] for w in cue["text"].split()]:
        raise ValueError("Captions do not match the narration")
    if p["audio"] and abs(float(probe(root / p["audio"])["format"]["duration"]) - length) > 0.09:
        raise ValueError("Audio duration mismatch")
    if movie and p["state"] == "rendered":
        for sources in p.get("sources", []):
            for filename in sources:
                if not local(root, filename).is_file():
                    raise ValueError(f"Missing rendered asset: {filename}")
        verify_movie(root / "final.mp4", length, p["width"])
    return data
