# Choosing providers

Creation defaults to local story cards and estimated captions. Use an assistant to author a completely new script. Save its words as UTF-8 and supply `--script`. A host can also create references, stills, clips, speech and foley with its own authorized tools. The CLI never assumes access to a chat subscription.

| Service | Files exchanged | Local choice |
|---|---|---|
| Story | transcript.txt | story.build or a supplied script |
| Image | assets/001.png and optional 001.front.png | supplied photos or original artwork |
| Video | assets/001.mp4 and subsequent numbers | town.render with OpenGL |
| Speech | take.wav | say, eSpeak or recording |
| Alignment | words.json | measured duration with estimated word timing, or import aligned words |
| Sound | assets/sfx-001.wav | synthesized foley |
| Render | movie.mp4 | render.produce plus FFmpeg |

## Optional private HTTPS gateway

For custom integrations implement the Generator protocol in itt/providers.py, or point ITT_PROVIDER_URL at an HTTPS adapter you trust. This is a generic transport, **not** the URL of a vendor API. Your adapter authenticates to the vendor, translates requests and decodes the vendor-specific response. Set ITT_PROVIDER_TOKEN through a secret manager for a bearer header. ITT_PROVIDER_MODEL is optional. No secrets belong in the project. The CLI does not read .env files automatically.

For example, create request.json with `{"text":"I heard three taps.","direction":"curious"}`. Only after checking the cost and permission to share that file, run

```sh
itt provide speech request.json --out take.wav --authorize
```

One explicit command makes one POST with `{"kind":"speech","model":null,"input":{"text":"I heard three taps.","direction":"curious"}}`. The input object is entirely user-defined. No implicit project data is included. The adapter must return raw bytes of the file type in the table. Use kind `alignment` for a JSON word array, `render` for a complete movie, or `video` for one shot. Use separate output files. Review them before importing. A timeout can still incur a charge. There are no automatic retries or HTTP redirects. Responses are capped at 128 MiB. No live vendor account is needed for local use.

For full production, provide each scene prompt and character reference in the format your adapter accepts. Save the output under the matching shot number in the assets folder. Then run `itt render film --mode full`. To share a project safely check **all** media in assets before exporting, including recordings, sound replacements and unused takes. Do not put private material in public repositories.
