# From idea to master

Start with `itt ideas --count 10`. Copy the line you like into `--topic` or ask your assistant to expand the numbered idea from the conversation. The CLI itself is deterministic and does not keep chat history. Try the three projects in examples on a working copy.

## Four paths

| Desired output | Command | Inputs |
|---|---|---|
| Production package | `itt create --topic "my shadow tells secrets" --out film` | Just Python |
| Local animated 3D | `itt render film` | OpenGL and render extras |
| Image animation | `itt render film --mode images` | Numbered stills |
| Full assembly | `itt render film --mode full` | Numbered generated or supplied clips and/or stills |

Add `--voice auto` at creation time for local speech. Add `--render` to create for an immediate 3D master with automatic speech if available. To make a 720p preview, run create without that switch and then `itt render film --width 720`. Both sizes are vertical, 30 fps, H.264 with AAC audio. One render at a time per project. The output is film/final.mp4. No voice is synthesized during render itself.

### Local production

The offline writing engine has five authored story families (a forgotten house, trust at lunch, a silent parade, talking shadows and a memory shop) plus two adaptable story frameworks. Try `--seed 1` for an alternate framework. Use `--duration 15`, 30, 45, 60, 90, 120, 180 or custom seconds. Duration controls the writing budget and estimated timeline. Short cards compress, longer cuts add available detail. Some decks have fewer words than requested, especially beyond a minute. Supply a longer script for precise storytelling. For recordings the measured take always sets the duration.

`--style` accepts block, toy, cartoon, cozy, dark, retro and storybook. These change prompts and 3D palette or lighting. The local renderer has a fixed block cast and stage library, including a schoolyard, a cinema, a square and a bakery. The camera and rig use the shot's cue, location, character IDs and revision, not arbitrary prose in a prompt. Use generated or supplied clips for specific new acting, wardrobe, environments or illustration styles. Keep safety space below the actors for subtitles.

### Assistant-directed or user-supplied media

Start with your own UTF-8 narration. One paragraph per beat helps the shot planner. Name characters and describe sets in the JSON bibles before creating media. Check social.txt against the final cut. Keep the exact identity text in every relevant shot prompt. With an authorized image tool, generate a clean cast sheet from each reference_prompt. Store the images as assets/reference-lea.png etc. Attach them when creating numbered keyframes or video clips. If the tool exposes a seed, record it alongside the identity. Do not bake captions into artwork.

Save media inside film/assets as 001.mp4, 002.mp4 and so on. Full mode also accepts MOV and falls back to PNG, JPG, JPEG or WebP. Images mode ignores video and animates each still with a push or pull and short fades. A matching transparent 001.front.png gives a faster moving foreground for depth. Inputs are center-cropped to cover. Long clips trim, short clips hold the final frame. The original clip audio is discarded. Render with the separate narration and sound plan. Never publish an asset you don't have permission to use.

## Editing and recovery

- `itt resume film` checks the project and finishes an interrupted render. Completed shot files under render/ are cached by input content. Do not edit cache files. Creation writes a fresh folder only after validation.
- `itt regenerate film --scene 6 --note "Hold on the surprised expression"` revises only that shot's direction and changes the local camera angle. A note guides a human or media generator. Replace the corresponding external media if using it. Existing captions and timing stay fixed.
- `itt storyboard film` rebuilds prompt text, captions and sound plan after editing storyboard.json. `itt captions film` regenerates subtitle files. Both mark the project ready for a new render. A previous final.mp4 can remain on disk but is excluded from exports until rendered again. Prior masters move to render/ when replaced.
- `itt create --script sequel.txt --cast film --out sequel` carries the earlier lead identity into a new project. To change speech, create a new project with the updated transcript and take.
- `itt validate film` checks the v1 contract and dependencies between files. `itt export film` writes film.zip alongside it. Use `--out delivery.zip` for a fresh name. Export includes project media, not the render cache. Keep private recordings out of public archives.

## Project contract

`itt/schema.json` is a JSON Schema for the aggregate returned by `itt.validation.load(path)`. Each key maps to a same-named JSON file except shots, stored in storyboard.json. The version in project.json applies to the entire folder. Seconds are measured from zero. Cuts are contiguous, captions may have gaps and IDs start at 1 for shots. See the examples for exact fields. The schema checks structure. Runtime checks additionally enforce timing, identity reuse, links, output presence, resolution, streams and duration. Validate trusted local files only.

## Creative review before delivery

Watch the first second with sound off. Can you point to the impossible detail? Say the town rule aloud in one breath. Identify what the lead could lose and which visible clue prepares the reveal. Check that each cut changes what we know and that the last image resolves the opening question. Compare clothes, handedness, props and lighting across cuts. Watch once at phone size to catch blocked faces and rushed captions, then listen without looking for clear narration and distracting sound. Revise weak shots and check the new export before sharing. No automated check certifies story quality or audience performance.
