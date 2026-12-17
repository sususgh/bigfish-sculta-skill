# BigFish Sculta Adapter

Copyright (c) 2026 sususgh — BigFish adapter code. Sculta remains a separate
third-party project by wrong-nebula and Sculta contributors, licensed under
GNU GPL version 3. See https://github.com/wrong-nebula/sculta and
docs/THIRD_PARTY_NOTICES.md.

## What this adapter does

- Calls the real upstream sculta CLI using documented subcommands.
- Sends Sculta-Pipe over stdin; no shell interpolation or arbitrary shell commands.
- Restricts input and output paths to the configured BigFish workspace.
- Supports strict evaluation/export, lint, mesh inspection, PNG preview and SVG drawing.
- Provides an MCP stdio server configuration using upstream sculta-mcp; file access
  is constrained with Sculta's --root option.
- Reports upstream backend identity and BigFish-generated artifact manifests separately.

It does not reimplement geometry operations, Sculta's kernel, or MCP tools.

## Install options

1. Native upstream binary: install Sculta from its official releases and set
   ScultaConfig(executable=".../sculta", workspace=...).
2. npm/WASM CLI fallback: install Node.js 18+; if sculta is not on PATH, the
   adapter uses npx and pins package version 0.4.7.
3. MCP: use mcp_server_config() in the AI host's MCP configuration. The npm
   command is npx -y -p sculta-3d@0.4.7 sculta-mcp --root <workspace>.
   Native mode uses the sculta-mcp executable with --root <workspace>.

The adapter does not silently install software or alter a user's AI-host config.

## Minimal use

    from pathlib import Path
    from runtime.sculta_adapter import ScultaAdapter, ScultaConfig

    adapter = ScultaAdapter(ScultaConfig(workspace=Path("./bigfish-workspace")))
    print(adapter.health_check())
    result = adapter.evaluate(
        "block = box(2, 2, 1) | bevel(0.08)",
        output="artifacts/block.glb",
        strict=True,
        render="artifacts/block.png",
    )
    print(result["artifacts"])
    print(adapter.mcp_server_config())

## MCP host entry

    {
      "mcpServers": {
        "sculta": {
          "command": "npx",
          "args": ["-y", "-p", "sculta-3d@0.4.7", "sculta-mcp", "--root", "/absolute/path/to/workspace"]
        }
      }
    }

The host starts Sculta MCP over stdio. BigFish does not wrap or replace its
four upstream tools (eval, inspect, tx, export).

## Safety and status

- Sculta-Pipe is evaluated only by Sculta.
- shell=False, bounded execution time, and workspace path confinement are enforced.
- Strict mode is on by default. A strict invariant failure is surfaced as an error;
  the adapter never silently retries with --no-strict.
- Successful process exit is not enough: requested files must exist before an
  artifact is reported as produced.
- Native CLI, npm CLI, MCP, Windows and Linux must each be smoke-tested in CI
  and on target machines before being called production-ready.
