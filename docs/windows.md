# Windows

Install 64-bit Python 3.10 or newer with the Python launcher, Git and an FFmpeg build with ffprobe and libx264 on PATH. Install current GPU drivers and optionally eSpeak NG on PATH. Open PowerShell in the repository. These commands do not require changing your script execution policy.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[render]"
.\.venv\Scripts\itt.exe doctor
.\.venv\Scripts\itt.exe create --topic "every shadow has its own secret" --render --out output/first
```

Open output/first/final.mp4. Use the full path to itt.exe for the other CLI examples. If no local speech is detected, use a matching transcript with `--script story.txt --audio voice.wav`. For OpenGL errors try image animation. This path requires testing on your own hardware.
