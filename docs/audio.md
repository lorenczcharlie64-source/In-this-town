# Recording, captions and sound

## Pick a voice

Run `itt doctor` first. Plain text packages need no audio software. For audio, install current FFmpeg with FFprobe. For video, also install the project's render dependencies.

```sh
itt create --topic "The street that borrows names" --voice auto --wpm 150 --pause 0.15 --out output/names
itt render output/names --caption-style bold
```

- `--voice none` is the default. Record `narration.txt` yourself, or use an authorized platform voice. Import the result with its transcript into a fresh project.
- `--voice auto` uses macOS `say`, otherwise `espeak-ng` or `espeak` on PATH. Without an engine or FFmpeg it keeps the script and reports estimated timing. Check the printed provider for `local` before rendering if you expect speech.
- To select an installed voice, run `say -v '?'` on macOS or `espeak-ng --voices` with eSpeak NG. Pass the name or voice code with `--voice`, for example `--voice Samantha` or `--voice en-us`. Use only voices you may lawfully use and share.
- Local speech is synthesized one shot at a time. Its sample counts determine shot lengths. `--pause` adds seconds between shots on top of the voice's natural pauses. The actual runtime can differ from the writing target. Use `--wpm` to adjust speaking speed. A recording takes precedence over speech synthesis and retains its original pace.

For a human or platform narrator, pick one direction as a starting point. The installed offline engines support pace and pauses here. They do not interpret acting instructions.

| Direction | Suggested words/min | Performance note |
|---|---:|---|
| Energetic storyteller | 165 | Stress the strange word in the rule. Take a breath before the consequence. |
| Curious | 150 | Tilt the last word of each clue upward. |
| Suspenseful | 135 | Keep the voice close and clear. Pause before opening the door. |
| Emotional | 130 | Make the admission quieter, then let the final sentence land. |
| Calm | 125 | Leave space between discoveries and use small pitch changes. |
| Comedic | 160 | Read the impossible rule seriously. Pause before the last word. |

## Use a recording and word alignment

```sh
itt create --script script.txt --audio take.mp3 --alignment words.json --out output/take
itt render output/take --caption-style highlight
```

Use a UTF-8 verbatim transcript. The original recording stays untouched. The project stores a 48 kHz mono PCM copy at `assets/narration.wav`, including any leading and trailing silence. WAV, MP3, AIFF, M4A, FLAC and Ogg are examples of accepted local media when FFmpeg can decode them. Trim long stretches of silence before importing. Creating and rendering use memory proportional to recording length.

If your speech or alignment tool provides timestamps, save them as a JSON array in spoken order. Use seconds from the start of the actual recording. Here is a complete file for “Look down.”

```json
[
  {"text": "Look", "start": 0.09, "end": 0.36},
  {"text": "down.", "start": 0.40, "end": 0.85}
]
```

Use one entry per whitespace-separated script token. Case and punctuation may differ. If a provider expands numbers or splits contractions, merge the affected entries to cover the spoken interval and match the written token. Times are rounded to milliseconds. Overlaps, reversed intervals, word mismatches and times beyond the recording are rejected. The first scene starts at zero, the last ends with the recording and each internal cut falls halfway between the surrounding words.

Without `--alignment`, the actual recording length still controls the timeline. The studio distributes scene time by text length and seeks nearby quiet gaps. It marks captions as `estimated` in `captions.json` and `project.json`. It cannot tell whether the speech matches your transcript. Check the result by ear. For accurate highlighting, request word timestamps from the provider that produced the take or an authorized forced alignment tool.

## Choose subtitles

`captions.srt`, `captions.vtt` and `captions.json` are independent of the burn-in choice. Run `itt captions output/take` to rebuild them and then rerender. The `--caption-style` options are:

- `bold` for large white lettering with a navy outline.
- `clean` for smaller lettering over a dark plate.
- `highlight` for a gold active word. With estimated timings the highlight advances evenly within each group.
- `none` to skip the overlay and use the sidecar subtitles in an editor.

Keep important details clear of the caption area around 74% of the frame height. Preview the result at phone size. If the default font lacks glyphs, set the environment variable `ITT_FONT` to a local TrueType or OpenType font path. Test your target script and text direction visually.

## Mix and replace effects

The default mix uses recorded or local speech when available, with original synthesized spot effects and no music. `sound.json` lists each shot and its cue. Replace an effect by putting a WAV file in the project's assets folder, for example `output/take/assets/sfx-002.wav` for scene 2. The replacement starts at the cut and is trimmed to the shot. Rerender to hear it. Remove the replacement to restore the generated cue.

```sh
itt create --script script.txt --audio take.mp3 --music cleared-bed.wav --out output/mix
itt render output/mix --voice-volume 1 --sfx-volume 0.45 --music-volume 0.15
```

Gain values are linear multipliers from 0 to 3. Use zero to mute a track. Set all three to zero for silence. A supplied WAV bed loops if short and fades at the ends. Speech ducks the effects and music together. The final stereo mix uses a peak limiter before AAC encoding. Listen for overly quiet voices, clipped source recordings and distracting loop seams. Keep permission records for all media. Project archives include audio assets, so check privacy and redistribution rights before sharing.
