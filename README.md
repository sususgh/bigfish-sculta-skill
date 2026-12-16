# BigFish — 3D Creation Skill

**BigFish is a portable AI skill package, not a DSH plugin or npm package.** Its core is the standard `SKILL.md` instruction file. Download this repository from GitHub and install the skill folder into an AI host's supported skills directory.

## What BigFish helps with

- Procedural 3D modeling with Sculta
- Characters, props, environments, modular assets, and export workflows
- Animation-ready mesh preparation and rigging/animation handoff
- 3D scenes and game-production workflows
- Integration planning for Blender, Godot, Unity, or Unreal

## Install from GitHub

1. Open the repository: https://github.com/sususgh/bigfish-sculta-skill
2. Choose **Code → Download ZIP**.
3. Extract the archive.
4. Copy the skill folder containing `SKILL.md` into the skills directory supported by your AI application.
5. Reload or refresh the application's skills list and confirm **bigfish-sculta** appears.

If your AI host supports Git-based skill installation, use this repository URL:
`https://github.com/sususgh/bigfish-sculta-skill.git`

**Important:** Skill directory locations and install commands are host-specific. Do not use `dsh plugin add` for this repository. Confirm DSH's actual skill-loader path/command before claiming it is installed.

## How it works

The skill supplies specialist instructions and production workflows to the LLM already configured in the host application. It does not contain an LLM API key and does not replace the configured model.

Actual 3D execution requires connected tools:
- **Sculta** for procedural geometry, inspection, validation, and supported exports.
- **Blender** or a compatible rigging tool for skeletons, weights, and animation where needed.
- **Godot, Unity, or Unreal** for scene assembly, physics, gameplay, runtime testing, and playable builds.

Sculta is primarily a geometry/modeling engine; it is not by itself a complete animation studio or game engine. BigFish must report missing execution tools honestly and must not pretend that a planned task was executed.

## Licensing

This repository's MIT license covers only original files in this repository. Sculta and other external tools retain their own licenses and attribution requirements.
