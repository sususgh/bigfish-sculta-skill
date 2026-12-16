# BigFish Sculta Skill

An open-source AI agent skill for creating, editing, inspecting, validating, previewing, and exporting 3D models with the [Sculta](https://github.com/wrong-nebula/sculta) engine.

> This repository is an integration skill and original documentation. It is not the Sculta engine, not a fork, and does not bundle upstream engine source code.

## What it helps an AI agent do

- Turn natural-language requirements into named-part Sculta-Pipe modeling scripts.
- Work with primitives, booleans, bevels, shells, lofts, sweeps, patterns, and assemblies where supported by the installed engine version.
- Inspect and lint geometry; check dimensions, clearances, manifoldness, and boolean warnings.
- Render previews and create technical blueprints.
- Export supported formats such as GLB, STEP, 3MF, STL, OBJ, SVG, and PNG, subject to upstream version capabilities.
- Connect through Sculta's documented MCP server.

## Repository contents

- [SKILL.md](SKILL.md) — the agent skill entrypoint and operating instructions.
- [docs/USAGE.md](docs/USAGE.md) — setup, MCP configuration, and usage workflow.

## Quick start

1. Install Sculta by following the [official agent setup guide](https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md).
2. Add this repository's `SKILL.md` to an AI agent that supports Agent Skills.
3. Ask the agent to check `sculta --version` and `sculta spec` before generating a model.
4. Provide dimensions, units, intended use, and desired output format.
5. Require strict evaluation and geometry inspection before delivery.

### MCP

The upstream project documents this stdio MCP configuration:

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

See the upstream [MCP/API reference](https://github.com/wrong-nebula/sculta/blob/main/docs/reference/apis.md) and adapt the configuration to your MCP host.

## Compatibility and safety

- Designed for AI-agent workflows on Windows, Linux, and macOS where the upstream Sculta CLI or MCP server is available.
- Exact commands, flags, and file-format support depend on the installed Sculta version. The skill instructs agents to inspect local help and documentation rather than invent flags.
- Remote installation scripts execute downloaded code. Review them before running in security-sensitive environments.
- A successful export is not proof of manufacturing readiness. Verify dimensions, tolerances, wall thicknesses, clearances, mesh integrity, and downstream CAD/slicer compatibility.

## Licensing and attribution

This repository's MIT license applies only to original files in this repository. The upstream [Sculta engine](https://github.com/wrong-nebula/sculta) is licensed under GPL-3.0-or-later; its license and notices remain in force for the engine and its derivatives. This project does not relicense Sculta or claim ownership of upstream code.

## Links

- [Sculta upstream repository](https://github.com/wrong-nebula/sculta)
- [Official setup guide](https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md)
- [Sculta language and formats](https://github.com/wrong-nebula/sculta/blob/main/docs/reference/language-and-formats.md)
- [Sculta CLI reference](https://github.com/wrong-nebula/sculta/blob/main/docs/reference/cli.md)
- [Usage guide](docs/USAGE.md)
