# BigFish Skill — DSH Usage

BigFish is a **DSH plugin/skill package**, not merely a Sculta manual. It provides domain instructions to the LLM configured in DSH so users can request 3D models, animation-ready assets, and game-production work in the ordinary chat dialog.

## Install from a local clone

```bash
git clone https://github.com/sususgh/bigfish-sculta-skill.git
cd bigfish-sculta-skill
npm install
dsh plugin --profile web add .
```

Reload the DSH plugin profile and verify that the `bigfish_sculta_skill_guide` tool is registered.

## Install from npm

After the package is published to npm:

```bash
dsh plugin --profile web add @sususgh/bigfish-sculta-skill
```

**Publication status:** A GitHub repository and package manifest do not automatically publish a package to npm. The npm install command becomes usable only after a successful npm publish.

## Chat-based installation

The desired UX is: user types “Install BigFish skill” in DSH chat, DSH resolves the package name, asks for confirmation, installs it, reloads the plugin registry, and verifies the registered tool.

This requires a **built-in DSH core package-manager action** that exists before BigFish is installed. A plugin cannot install itself before its own code is loaded. See [DSH chat installer requirements](DSH-CHAT-INSTALL.md).

## What happens after installation

The DSH plugin registers `bigfish_sculta_skill_guide`. The model should call it for 3D modeling, animation, and game requests. The configured DSH API/LLM remains the reasoning model; the skill supplies specialized workflow instructions.

## Actual execution backends

- **Sculta CLI/MCP:** procedural 3D geometry, inspection, validation, and supported exports.
- **BoneDry or another rigging backend:** character rigging and animation, when installed and callable.
- **Hullyeah:** optional mesh conditioning/collision-hull workflows, when installed and callable.
- **Jolteon or another renderer:** optional lighting/rendering workflows, when installed and callable.
- **Godot, Unity, Unreal, or another game engine:** scene assembly, gameplay, physics, runtime testing, and playable builds.

Sculta is a geometry/modeling engine, not a complete animation studio or game engine. Do not report a finished animation or playable game unless the corresponding backend actually ran and the result was tested.

## Sculta MCP example

The upstream project documents this example configuration; confirm DSH supports the required MCP transport before using it:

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

## Licensing

This repository's MIT license covers original files in this repository only. Sculta is separately licensed GPL-3.0-or-later. Other tools retain their own licenses.
