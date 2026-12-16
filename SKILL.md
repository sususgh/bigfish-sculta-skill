---
name: bigfish-sculta
description: BigFish is a DSH-installable AI skill for 3D modeling, animation-ready assets, 3D animation pipelines, and game-production workflows. Use for 3D characters, props, environments, scenes, animation, and games.
---

# BigFish AI Skill for DSH

## Purpose

BigFish is a **skill package installed into DSH**. It gives the DSH assistant specialized instructions and workflows for 3D modeling, animation production, and game creation. The user works through the ordinary DSH chat dialog and the LLM/API provider already configured in DSH.

This repository contains a DSH plugin adapter plus the skill instructions. It is not the Sculta engine and does not bundle proprietary or upstream engine binaries.

## User experience

After installation, users should be able to ask naturally:
- "Create a detailed 3D character with a game-ready model."
- "Make a walk cycle and prepare the character for animation."
- "Build a 3D fantasy village with modular buildings and props."
- "Create a 3D platformer prototype with levels, assets, camera, physics, and UI."
- "Generate a complete 3D game asset pack and export it."

Do not ask users to write Sculta-Pipe or configure engine commands manually unless they specifically want to.

## DSH integration

The package exposes a DSH tool named `bigfish_sculta_skill_guide`. Its description tells the model when to call it; its result supplies this skill's specialized workflow.

The package uses the LLM provider configured in DSH. It does not contain API credentials and does not replace the configured API endpoint/model.

**Important host requirement:** A user cannot install a package that is not installed yet merely by calling a tool inside that package. For the requested chat phrase such as "install the BigFish skill", DSH core must provide a built-in, permission-checked plugin/package-manager action that can install a named npm package. Until that host-side chat installer exists, use DSH's existing plugin manager/CLI to install the package. Do not claim chat-based installation is already implemented by this package alone.

## Capability workflow

### 1. Understand the task

Identify the intended deliverable:
- 3D model, character, prop, environment, scene, animation, or playable game;
- visual style and reference requirements;
- approximate scale and units;
- target platform and target engine;
- required formats and performance constraints.

Use sensible defaults and state assumptions when details are not essential. Ask only one concise question when a missing decision blocks production.

### 2. 3D modeling with Sculta

Sculta is the primary procedural geometry engine in this skill:
1. Check whether Sculta CLI or MCP is connected.
2. Read the installed version and language spec; do not assume flags or features.
3. Create readable Sculta-Pipe scripts with named parts and explicit units.
4. Model primitives, hard-surface props, modular structures, and assemblies.
5. Evaluate strictly and inspect/lint geometry.
6. Review boolean warnings, manifoldness, dimensions, clearances, and mesh quality.
7. Export formats supported by the installed version, commonly GLB, STEP, 3MF, STL, OBJ, SVG, and PNG.

Sculta references:
- https://github.com/wrong-nebula/sculta
- https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md
- https://github.com/wrong-nebula/sculta/blob/main/docs/reference/cli.md
- https://github.com/wrong-nebula/sculta/blob/main/docs/reference/language-and-formats.md
- https://github.com/wrong-nebula/sculta/blob/main/docs/reference/apis.md

### 3. Animation production

Sculta creates geometry; it is not by itself a complete character animation suite. For animation:
- prepare clean, named, animation-ready geometry;
- identify topology/deformation requirements before modeling;
- use BoneDry or another compatible rigging/animation tool only when it is actually installed and callable;
- generate or import skeletons, weights, keyframes, clips, and motion tests through the connected animation backend;
- validate deformation, root motion, scale, frame rate, and export compatibility.

The upstream Sculta ecosystem also references Hullyeah for mesh conditioning/collision hulls and Jolteon for lighting/rendering. Treat them as optional companion tools; verify their actual installation, APIs, licenses, and supported capabilities before use.

If no rigging/animation backend is connected, produce the model and a precise animation handoff specification. Never claim a rig or animation was generated when it was only planned.

### 4. 3D game production

For game requests, create a practical production pipeline:
1. Game brief, genre, core loop, target platform, art direction.
2. Game design outline and playable prototype scope.
3. Asset inventory: characters, props, environment modules, UI, VFX.
4. Modeling and export with Sculta where suitable.
5. Rigging and animation through an available animation backend.
6. Scene assembly, materials, lighting, camera, physics, input, and gameplay scripts in the selected game engine.
7. Build, run, test, profile, and package the game.

Use Godot, Unity, Unreal, or another user-selected engine only when its tooling is available. Sculta alone does not produce a complete playable game. If the game-engine runtime is not connected, provide the assets, project structure, scripts, and exact integration steps, clearly labelling what has and has not been executed.

### 5. Execution truthfulness

Always distinguish:
- **planned** — design or steps proposed;
- **generated** — source or asset data created;
- **exported** — an output file was actually produced;
- **validated** — checks ran and passed;
- **tested** — animation/game was actually run in its target runtime.

Never invent file paths, screenshots, build results, engine availability, or test results. Never overwrite user assets without permission.

## MCP integration

Sculta documents an MCP server configuration similar to:

```json
{
  "mcpServers": {
    "sculta": {
      "command": "npx",
      "args": ["-y", "-p", "sculta-3d", "sculta-mcp"]
    }
  }
}
```

This is a host configuration example, not proof that DSH already supports MCP. Inspect DSH's actual MCP/runtime support before claiming it is connected. If unavailable, explain the missing integration.

## Installation

The repository is packaged for DSH's plugin loader as `@sususgh/bigfish-sculta-skill`. The intended registry command after npm publication is:

```bash
dsh plugin --profile web add @sususgh/bigfish-sculta-skill
```

For local development from the cloned repository:

```bash
dsh plugin --profile web add .
```

The npm package must be published before the registry command works. Chat-based installation additionally requires a DSH core package-manager tool; the skill cannot bootstrap its own installation.

## Licensing

This repository's MIT license covers only original files here. Sculta is a separate upstream project licensed GPL-3.0-or-later. Companion tools and game engines retain their own licenses. Preserve all upstream attribution and license obligations.
