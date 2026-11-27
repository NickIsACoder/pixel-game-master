# Pixel Game Master V8.6

[繁體中文](README.md)

An interactive game producer Agent Skill for pixel-art games with Cocos Creator and TapTap Maker workflows. The user supplies external art and audio; Maker creative-generation calls are disabled by default.

## Install

Replace `OWNER` with the actual GitHub account or organization.

```sh
npx skills add OWNER/pixel-game-master --skill pixel-game-master -a codex -g
```

Use `claude-code` or `cursor` instead of `codex` for other supported agents. Node.js and repository access are required. For Codex manual installation, copy the entire `skills/pixel-game-master` directory into `~/.agents/skills/` or the target project's `.agents/skills/`.

For WorkBuddy, request installation of the full skill from its GitHub directory URL or use its local skill import feature. A common manual location is `~/.workbuddy/skills/`; verify the actual location and skill list in your client. WorkBuddy integration has not been tested end to end.

Install dependencies from the installed skill directory:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
cd runtime
npm install
npm test
node check-cocos-syntax.cjs
```

## Use

In Codex: `$pixel-game-master I want to make a pixel-art football management game with externally generated assets.`

The host agent interviews the user, confirms the design and plan, requests asset batches with prompts, validates delivered assets and resumes development. Project progress is stored in `.pgm/workflow.json` in the game project.

Install the target game engine and official Maker Dev Kit/MCP separately. This skill does not provide an image generation model or guarantee full game engine compatibility. Cocos and Maker engine tests and WorkBuddy end-to-end execution remain unverified.

See [SKILL.md](skills/pixel-game-master/SKILL.md), [interactive workflow](skills/pixel-game-master/references/interactive-producer.md), and [external asset rules](skills/pixel-game-master/references/maker-external-assets.md).

## License

No open-source license has been selected for this preparation package. The repository owner must review the code and asset rights and choose a license before public distribution.
