# macOS

Install Python 3.10 or newer, Git and FFmpeg. With Homebrew use `brew install python git ffmpeg` for missing components. On Apple Silicon use native arm64 Python. Open Terminal in the repository.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[render]"
itt doctor
itt create --topic "every shadow has its own secret" --render --out output/first
open output/first/final.mp4
```

The local 3D renderer uses OpenGL. macOS say supplies local narration. Check voices with `say -v '?'`. Run `source .venv/bin/activate` again when opening another Terminal window. If Python lacks pip, install a current Python distribution or use the uv instructions in the README.
