# In This Town Studio

Turn a strange town rule into an original vertical short. Start with a premise, a script or a recorded voice. The studio writes a production folder, animates a toy-block town and assembles the final MP4 on your computer. No paid API is required.

> In this town, every shadow has its own secret. Mine started pointing at a house nobody remembers.

[Read the shadow story](examples/shadow/narration.txt) · [See the ten shots](examples/shadow/storyboard.json) · [Explore the trust story](examples/trust) · [Open the mayor story](examples/mayor)

## Start in a chat

| Host | Install | Try asking |
|---|---|---|
| [ChatGPT or Codex](docs/chatgpt.md) | Upload the ChatGPT skill where available or use a local .agents/skills folder | Make an In This Town video about my shadow telling secrets. |
| [Claude or Claude Code](docs/claude.md) | Upload the Claude ZIP or use a local .claude/skills folder | Give me ten ideas. Make idea four a 45-second story. |
| [Gemini](docs/gemini.md) | Paste the instructions into a Gem or link the Gemini CLI extension | Keep the same character. Redo scene six as a close-up. |

Download **studio-skills** from a successful [Actions run](https://github.com/lorenczcharlie64-source/In-this-town/actions/workflows/test.yml) and unzip the outer artifact. Or run `python scripts/package.py` in this checkout to create the three ZIPs under dist. Each contains instructions, references and the same Python engine. Check the code and requested permissions before enabling it. Each host controls file, tool and execution access. A chat with no renderer can still deliver the script, timed plan, captions and prompts.

## Make a first film

Install Python 3.10 or newer, Git and FFmpeg with ffprobe, libx264 and AAC. For local 3D you also need OpenGL 3.3 with 4× MSAA. See [Mac](docs/macos.md), [Windows](docs/windows.md) or [Linux](docs/linux.md) for platform instructions. From a Mac or Linux terminal, skip the first two lines if already inside the checkout.

```sh
git clone https://github.com/lorenczcharlie64-source/In-this-town.git
cd In-this-town
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[render]"
itt doctor
itt create --topic "every shadow has its own secret" --render --out output/shadow
```

Play **output/shadow/final.mp4**. The one-command render tries an installed voice. The master is vertical 1080 × 1920, 30 fps, H.264 and AAC. For a lighter preview create with `--voice auto` instead of `--render`, then use `itt render output/shadow --width 720`. The output folder must be new.

Using uv? Replace the environment and pip steps with `uv venv --python 3.13`, `source .venv/bin/activate` and `uv pip install -e ".[render]"`. For a dependency-free production package, run `python3 -m itt create --topic "shadow secrets"` directly from the checkout.

## Direct a project

```sh
itt init
itt ideas --topic "shadow secrets" --count 10
itt create --topic "town where memories are currency" --duration 45 --voice auto --out output/market
itt storyboard output/market
itt regenerate output/market --scene 4 --note "Hold on the coin"
itt captions output/market
itt render output/market --width 720 --caption-style clean
itt validate output/market
itt export output/market
```

This writes output/market.zip. To recover an interrupted render, use `itt resume output/market`. Change one shot, then rerun render to reuse unchanged footage. For a recorded voice, start a new project with `itt create --script script.txt --audio narration.mp3 --out output/take`. Use `itt --help` or `itt create --help` for switches.

| Mode | What it makes |
|---|---|
| create | Script, timed shots, character and location bibles, generation prompts, captions, sound cues and social copy |
| render | Original OpenGL characters, sets, camera moves and animation with local audio mixing |
| render --mode images | Controlled motion on numbered images, with optional transparent foreground layers |
| render --mode full | Assembly of generated or supplied video clips and stills with a separate soundtrack |

[Production workflow, styles and file conventions](docs/production.md) · [Voice, captions and sound](docs/audio.md) · [Optional providers](docs/providers.md)

## What to expect

- The offline story engine uses five authored story families and two flexible frameworks. Use a host assistant or your own script for a new plot. Custom scripts preserve narration. Review inferred cast, setting, prompts, titles and hooks.
- The local stage has stock block characters and designed actions for the included stories. Seven visual presets change lighting, palette and prompt direction. Detailed new acting or arbitrary props require your own or generated shot media. This is an independent project with no game-brand affiliation.
- Plain create defaults to a 45-second writing target without narration audio. Actual voice length determines the final cuts. Without word timestamps, captions are estimates. Local computer voices may sound synthetic. Music is off unless you supply a cleared WAV bed.
- The CLI works locally by default. No external model, telemetry or posting is enabled. Optional `itt provide` requires a configured HTTPS adapter and explicit authorization for each request, which may incur costs. Hosts have their own data policies. Keep credentials out of scripts and archives. Review all media in assets before sharing.
- Only use media you can share and voices you have permission to use. The repository includes a rights notice in [LICENSE](LICENSE).

## Troubleshooting

| Symptom | What to do |
|---|---|
| itt is missing | Reactivate the virtual environment or run python -m itt from this folder. |
| No voice | Check itt doctor, install eSpeak NG or use macOS say, then create with --voice auto or a recording. |
| FFmpeg or OpenGL failed | Install the listed tools and GPU drivers. For a machine without OpenGL use images, full or the script package. |
| No compatible media | Put 001.png, 002.png and subsequent shots inside your project's assets folder. Follow the shot IDs. |
| Captions drift | Supply the exact transcript and word timestamps using --alignment. |
| An older master remains after changes | Rerun render before export. Only a validated current master is archived. |

## Inside the repository

- **itt/** holds the CLI, project lifecycle, schema, writing engine, renderer, audio, subtitles and validation.
- **skills/** contains host entry points. **scripts/** builds bundles and examples.
- **examples/** contains three editable projects. Large videos and local caches are excluded from Git.
- **docs/** covers installation, workflows and provider contracts. **tests/** contains unit and media integration tests.

For development, run `python -m pip install -e ".[test,render]"` and `python -m pytest -q`. Tests requiring installed media tools or a working GPU context can skip when unavailable. Example generation refuses existing folders. Use a scratch working directory when rebuilding with the installed package.
