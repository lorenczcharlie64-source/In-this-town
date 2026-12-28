# Gemini

**Web** — Open the Gem manager, create a new Gem called In This Town Studio, paste the contents of [GEMINI.md](../skills/gemini/in-this-town-studio/GEMINI.md) into Instructions, save and open it. A Gem can guide the production workflow. It does not by itself install Python or access local media. If Gems are unavailable, paste the instructions in a chat.

**Gemini CLI** — From the repository root with Gemini CLI installed, review the instructions and manifest, then link the local extension.

```sh
gemini extensions link ./skills/gemini/in-this-town-studio
gemini extensions list
```

Restart Gemini CLI and try “Make a two-minute In This Town story about memories as currency.” For local rendering, install itt in the active environment. The extension adds contextual instructions. It declares no MCP server or hooks. To move it, unpack dist/in-this-town-studio-gemini.zip and link the extracted directory. Do not delete a linked directory while it is in use.

Official references — [Custom Gems](https://support.google.com/gemini/answer/15146780?hl=en) and [Gemini CLI extension format](https://geminicli.com/docs/extensions/reference/).
