# BigFish Sculta Skill — Usage Guide

This repository provides an AI-agent skill for working with the upstream Sculta 3D modeling engine.

## Install the engine

Follow the official, version-current instructions:
https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md

For Windows, the upstream project currently documents a PowerShell installer. For Linux and macOS, it documents a shell installer. Review remote scripts before execution in security-sensitive environments.

## Connect MCP

The upstream project documents this MCP configuration:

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

## Use the skill

Give your AI agent the task, dimensions, units, and target output. Ask it to:
- check the installed Sculta version and `sculta spec`;
- create a readable named-part Sculta-Pipe script;
- evaluate in strict mode;
- inspect/lint the geometry;
- export and report validation results.

See [SKILL.md](../SKILL.md) for the full agent instructions.

## Important licensing note

The upstream Sculta engine is GPL-3.0-or-later. This repository's MIT license covers only original material in this skill repository and does not change upstream licensing.
