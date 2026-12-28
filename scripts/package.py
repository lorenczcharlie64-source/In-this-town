"""Bundle the same tested local engine with each host's entry point."""

import sys
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def package(out):
    out.mkdir(exist_ok=True, parents=True)
    for host in ("chatgpt", "claude", "gemini"):
        folder = BASE / "skills" / host / "in-this-town-studio"
        name = out / f"in-this-town-studio-{host}.zip"
        with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED) as z:
            for file in sorted(folder.rglob("*")):
                if file.is_file() and file.suffix in {".md", ".json", ".yaml"}:
                    z.write(file, file.relative_to(folder.parent))
            for file in sorted((BASE / "itt").iterdir()):
                if file.suffix in {".py", ".json", ".glsl"}:
                    z.write(file, folder.name + "/scripts/itt/" + file.name)
            for file in ["audio.md", "providers.md", "production.md"]:
                z.write(BASE / "docs" / file, folder.name + "/references/" + file)
            z.write(BASE / "LICENSE", folder.name + "/LICENSE")
        print(name)


if __name__ == "__main__":
    package(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "dist")
