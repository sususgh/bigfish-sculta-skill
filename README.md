# BigFish Sculta Skill

**BigFish is a DSH-installable AI skill package.** Install it into DSH and the assistant gains specialized workflows for 3D modeling, animation-ready asset production, and game-development planning—usable from the normal DSH chat dialog through the LLM provider/API already configured in DSH.

This is not just a standalone Sculta tutorial and it is not the Sculta engine itself. It is a DSH plugin package that exposes BigFish skill instructions to the model through a callable DSH tool.

## What you can ask BigFish in DSH

- “Create a low-poly fantasy village with modular houses, trees, and props.”
- “Model a detailed sci-fi prop and export it as GLB.”
- “Create a stylized character and prepare it for rigging.”
- “Plan a walk cycle and prepare the character/animation handoff.”
- “Build a 3D platformer prototype plan with levels, assets, camera, physics, and UI.”
- “Create and validate a set of game-ready environment assets.”

## How it works

1. DSH loads this package as a plugin.
2. The plugin registers `bigfish_sculta_skill_guide`.
3. For a 3D/animation/game request, the model can call that tool to load BigFish production instructions.
4. The LLM provider/model already configured in DSH reasons over the request and instructions.
5. Connected Sculta CLI/MCP and animation/game-engine tools perform the actual work.

The package does **not** replace DSH's API configuration. It uses whichever LLM provider/model is already configured in DSH. It does not contain API keys.

## Install into DSH

The repository is structured as an npm package for DSH's plugin loader.

After the package is published to npm, the intended install command is:

```bash
dsh plugin --profile web add @sususgh/bigfish-sculta-skill
```

For local development from a cloned repository:

```bash
npm install
dsh plugin --profile web add .
```

Then reload the DSH plugin profile and verify that `bigfish_sculta_skill_guide` is registered. **The npm package must be published before the registry install command works.** A GitHub repository existing by itself does not make the npm package installable.

## Execution requirements

BigFish skill instructions are available through the DSH plugin tool. Real asset generation requires execution backends:
- **Sculta** for procedural 3D geometry, inspection, and supported exports.
- **BoneDry** or another compatible tool for rigging/animation, if available.
- **Hullyeah** for mesh conditioning/collision workflows, if available.
- **Jolteon** or another renderer for lighting/rendering, if available.
- **Blender, Godot, Unity, or Unreal** for scene assembly, animation playback, game logic, and playable builds.

Sculta is primarily a modeling/geometry engine; it does not by itself replace a full animation suite or game engine. The skill checks available tools and reports missing backends instead of pretending they ran.

## Licensing

This repository's MIT license covers only original files in this repository. Sculta is a separate upstream project licensed GPL-3.0-or-later. Other companion engines and dependencies retain their own licenses.
