# ChatGPT and Codex

Download the **chatgpt** ZIP from the latest successful GitHub Actions run (unzip the outer artifact once), or run `python scripts/package.py` from the repository and use dist/in-this-town-studio-chatgpt.zip. Inspect the contents before installing.

- **ChatGPT** — If your workspace enables uploads, open Skills → Add → Upload from your computer and select the skill package. Check the scan result. Availability depends on your workspace. If uploads are unavailable, paste the body of [SKILL.md](../skills/chatgpt/in-this-town-studio/SKILL.md) into a chat and attach your script or recording.
- **Local Codex** — Copy the folder skills/chatgpt/in-this-town-studio into .agents/skills/ in your project, or unpack the ZIP there. Start a fresh chat in that project. For repository source folders install the CLI first. The ZIP also contains standalone Python files under scripts.
- **Try it** — “Use $in-this-town-studio to make a short about a shadow pointing to a forgotten house. Use local 3D and a local voice if available.”

Hosted sessions may lack access to Python, FFmpeg, a GPU or your local folders. Ask for the export package or use the CLI locally. The platform skill and the local command are separate installations.

Official references — [ChatGPT skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) and [OpenAI skill structure and discovery](https://developers.openai.com/codex/skills).
