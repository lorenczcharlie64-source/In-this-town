# Claude and Claude Code

1. From the repository run `python scripts/package.py`. Review dist/in-this-town-studio-claude.zip. It contains a single named folder, SKILL.md, references and the Python engine.
2. In Claude, open the skills area, choose to add a skill and upload the ZIP. If your sidebar shows Customize, look under Customize → Skills. Enable the skill if required. Availability and execution depend on the account and workspace settings.
3. For Claude Code, unpack the same ZIP inside your project's .claude/skills/ so the file is .claude/skills/in-this-town-studio/SKILL.md. Alternatively copy skills/claude/in-this-town-studio there and install the CLI locally.
4. In that project try `/in-this-town-studio Give me ten ideas. Make number four into a 45-second film.` In a hosted chat use the request in plain language.

If uploads or execution are unavailable, paste [the instructions](../skills/claude/in-this-town-studio/SKILL.md) into a chat. Transfer the resulting script or media to your local installation for rendering. No background service is installed.

Official references — [Using Claude skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude) and [Claude Code skill locations](https://code.claude.com/docs/en/skills).
