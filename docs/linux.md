# Linux

Use Python 3.10 or newer. On a recent Debian or Ubuntu system the following packages provide a starting point. The EGL driver must match your GPU. Software rendering is slower.

```sh
sudo apt-get update
sudo apt-get install git python3-venv ffmpeg espeak-ng libegl1 libgl1-mesa-dri fonts-dejavu-core
```

Open a terminal in the repository.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[render]"
itt doctor
itt create --topic "every shadow has its own secret" --voice auto --out output/first
itt render output/first --width 720
```

Play output/first/final.mp4. If a headless server lacks an EGL context, use supplied media in images or full mode. For a script-only workstation use `python -m pip install -e .` and omit speech and rendering.
