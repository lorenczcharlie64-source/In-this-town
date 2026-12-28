# In This Town Studio

Turn one strange town rule into a short animated story. The skill writes a script, plans the scenes and helps you add captions.

**No installation needed to start writing.**

## 1. Start a chat

If you already installed the skill, skip to step 2. Otherwise, open the instructions for your app.

| Your app | Instructions to copy |
| --- | --- |
| [ChatGPT](https://chatgpt.com/) | [ChatGPT instructions](skills/chatgpt/in-this-town-studio/SKILL.md) |
| [Claude](https://claude.ai/) | [Claude instructions](skills/claude/in-this-town-studio/SKILL.md) |
| [Gemini](https://gemini.google.com/) | [Gemini instructions](skills/gemini/in-this-town-studio/GEMINI.md) |

Copy everything from the **In This Town Studio** heading to the bottom of the page. Paste it into a new chat. Add the request below and send both together.

## 2. Ask for a story

Try this prompt. You can change the rule to anything you like.

```text
Make a 45-second In This Town video where your shadow tells everyone
your secrets. Give me the narration script first so I can choose a voice.
```

Stuck? Try **“Give me five ideas.”** Then say **“Make idea 3 into a story.”**

## 3. Choose a voice

Already have a recording? Skip to step 4.

1. Copy **only the words the narrator will say**. Leave out the title, timestamps and scene descriptions.
2. Open [ElevenLabs](https://elevenlabs.io/) or [Fish Audio](https://fish.audio/) and choose **Text to Speech**.
3. Paste the script, pick a voice you like and generate the audio.
4. Listen through the last line. Download the recording as an **MP3 or WAV**.

## 4. Add the voice to your video

Upload your MP3 or WAV to **the same chat**. Include any changes to the script and send this message.

```text
Use this recording for my story. Match the scenes and captions to my voiceover.
Make a vertical video for TikTok or YouTube Shorts. If you can’t make an MP4
here, give me the scene plan, image prompts and captions instead.
```

Want a change? Try **“Redo scene 4 as a close-up. Keep the same character and voice.”**

**No MP4?** Some chats can only plan the video. To make it yourself, open the optional setup section below and follow the steps for using your own recording.

## Examples and setup

- **Read a sample script** — [The forgotten house](examples/shadow/narration.txt) · [The trust score](examples/trust/narration.txt) · [One sentence a day](examples/mayor/narration.txt)
- **Save the skill for future chats** — [ChatGPT](docs/chatgpt.md) · [Claude](docs/claude.md) · [Gemini](docs/gemini.md)

<details>
<summary>Optional computer setup, commands and troubleshooting</summary>

To get the skill ZIP files, open the latest successful [Studio checks run](https://github.com/lorenczcharlie64-source/In-this-town/actions/workflows/test.yml), download **studio-skills** and unzip it once. Inside are separate ZIPs for the three apps. You can also run `python scripts/package.py` from the repository to create them in `dist/`.

### Set up the video tools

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

To use your chosen voice, save the exact words as `script.txt` and the matching audio as `voice.mp3` in the project folder. Then run

```sh
itt create --script script.txt --audio voice.mp3 --out output/my-story
itt render output/my-story
```

Open `output/my-story/final.mp4`. For a WAV recording, substitute its actual filename for `voice.mp3`.

Using uv? Replace the environment and pip steps with `uv venv --python 3.13`, `source .venv/bin/activate` and `uv pip install -e ".[render]"`. For a dependency-free production package, run `python3 -m itt create --topic "shadow secrets"` directly from the checkout.

### Edit and export a project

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

### What to expect

- The offline story engine uses five authored story families and two flexible frameworks. Use a host assistant or your own script for a new plot. Custom scripts preserve narration. Review inferred cast, setting, prompts, titles and hooks.
- The local stage has stock block characters and designed actions for the included stories. Seven visual presets change lighting, palette and prompt direction. Detailed new acting or arbitrary props require your own or generated shot media. This is an independent project with no game-brand affiliation.
- Plain create defaults to a 45-second writing target without narration audio. Actual voice length determines the final cuts. Without word timestamps, captions are estimates. Local computer voices may sound synthetic. Music is off unless you supply a cleared WAV bed.
- The CLI works locally by default. No external model, telemetry or posting is enabled. Optional `itt provide` requires a configured HTTPS adapter and explicit authorization for each request, which may incur costs. Hosts have their own data policies. Keep credentials out of scripts and archives. Review all media in assets before sharing.
- Only use media you can share and voices you have permission to use. The repository includes a rights notice in [LICENSE](LICENSE).

### Troubleshooting

| Symptom | What to do |
|---|---|
| itt is missing | Reactivate the virtual environment or run python -m itt from this folder. |
| No voice | Check itt doctor, install eSpeak NG or use macOS say, then create with --voice auto or a recording. |
| FFmpeg or OpenGL failed | Install the listed tools and GPU drivers. For a machine without OpenGL use images, full or the script package. |
| No compatible media | Put 001.png, 002.png and subsequent shots inside your project's assets folder. Follow the shot IDs. |
| Captions drift | Supply the exact transcript and word timestamps using --alignment. |
| An older master remains after changes | Rerun render before export. Only a validated current master is archived. |

### Inside the repository

- **itt/** holds the CLI, project lifecycle, schema, writing engine, renderer, audio, subtitles and validation.
- **skills/** contains host entry points. **scripts/** builds bundles and examples.
- **examples/** contains three editable projects. Large videos and local caches are excluded from Git.
- **docs/** covers installation, workflows and provider contracts. **tests/** contains unit and media integration tests.

For development, run `python -m pip install -e ".[test,render]"` and `python -m pytest -q`. Tests requiring installed media tools or a working GPU context can skip when unavailable. Example generation refuses existing folders. Use a scratch working directory when rebuilding with the installed package.

</details>
